"""Offline checks for the bench configuration. Run with PyYAML and Jinja2 installed."""
import base64
import math
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
import unittest

import jinja2
import yaml

ROOT = Path(__file__).resolve().parents[1]


class ConfigLoader(yaml.SafeLoader):
    """Keep references opaque. No access to the live secrets file."""


for tag in ("!include", "!secret"):
    ConfigLoader.add_constructor(tag, lambda loader, node: node.value)


def read(name):
    return yaml.load((ROOT / name).read_text(encoding="utf-8"), Loader=ConfigLoader)


def is_number(value):
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


class Bench(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.automation, = read("home-assistant/automations.example.yaml")
        cls.env = jinja2.Environment(undefined=jinja2.StrictUndefined)
        cls.rule = cls.env.from_string(cls.automation["conditions"][1]["value_template"])
        cls.wait = cls.env.from_string(cls.automation["actions"][1]["wait_template"])

    def trip(self, value, unit="°F", lock="off"):
        return self.rule.render(
            states=lambda entity: value, state_attr=lambda entity, attr: unit,
            is_number=is_number, is_state=lambda entity, state: state == lock,
        ).strip() == "True"

    def test_temperature_boundary(self):
        for temp, unit, expected in [(89.9, "°F", False), (90, "°F", True),
                                     (32.2, "°C", False), (32.3, "°C", True),
                                     ("75", "°F", False)]:
            with self.subTest(temp=temp, unit=unit):
                self.assertEqual(self.trip(temp, unit), expected)

    def test_missing_and_invalid(self):
        for reading in ("unavailable", "unknown", "NaN", "inf", None, ""):
            self.assertTrue(self.trip(reading))
        for unit in ("K", None, "F"):
            self.assertTrue(self.trip(70, unit))
        for flag in ("on", "unknown", "unavailable"):
            self.assertTrue(self.trip(70, lock=flag))

    def test_reset_requires_both_off(self):
        for climate in ("off", "heat", "unavailable"):
            for switch in ("off", "on", "unavailable"):
                def check_state(entity, expected):
                    value = climate if entity.startswith("climate.") else switch
                    return value == expected
                answer = self.wait.render(is_state=check_state).strip() == "True"
                self.assertEqual(answer, climate == switch == "off")
        self.assertIs(self.automation["actions"][1]["continue_on_timeout"], False)

    def test_controller(self):
        fw = read("esphome/xiao-led-demo.yaml")
        sw = {s["id"]: s for s in fw["switch"]}
        relay = sw["demo_led_gpio"]
        self.assertEqual(relay["pin"], {"number": "GPIO1", "inverted": False})
        self.assertEqual(relay["restore_mode"], "ALWAYS_OFF")
        self.assertTrue(sw["onboard_status_led"]["pin"]["inverted"])
        self.assertEqual(sw["onboard_status_led"]["pin"]["number"], "GPIO15")
        self.assertIn({"script.stop": "demo_continuous_timer"}, relay["on_turn_off"])
        self.assertEqual(fw["script"][0]["then"][0]["delay"], "90min")
        off = {"switch.turn_off": "demo_led_gpio"}
        self.assertIn(off, fw["wifi"]["on_disconnect"])
        self.assertIn(off, fw["ota"][0]["on_begin"])
        self.assertIn(off, fw["api"]["on_client_disconnected"][0]["if"]["then"])

    def test_room_and_cloud(self):
        dht, = read("esphome/xiao-room-demo.yaml")["sensor"]
        self.assertEqual((dht["model"], dht["pin"], dht["update_interval"]),
                         ("DHT22", "GPIO2", "10s"))
        for reading in ("temperature", "humidity"):
            self.assertIn({"timeout": "35s"}, dht[reading]["filters"])
        google = read("home-assistant/google-assistant.example.yaml")["google_assistant"]
        self.assertIs(google["expose_by_default"], False)
        self.assertEqual(sorted(k.split(".")[0] for k in google["entity_config"]),
                         ["climate", "sensor", "sensor"])
        thermostat = read("home-assistant/thermostat.example.yaml")["climate"][0]
        self.assertEqual(thermostat["initial_hvac_mode"], "off")
        self.assertIn(thermostat["target_sensor"], google["entity_config"])

    def test_setup_preserves_keys(self):
        create = run_path(str(ROOT / "scripts/init-secrets.py"))["make_secrets"]
        with TemporaryDirectory() as directory:
            target = Path(directory) / "secrets.yaml"
            create(target, "Test #1", "example only")
            original = target.read_bytes()
            values = yaml.safe_load(original)
            self.assertNotEqual(values["led_api"], values["room_api"])
            for key in ("led_api", "room_api"):
                self.assertEqual(len(base64.b64decode(values[key], validate=True)), 32)
            with self.assertRaises(FileExistsError):
                create(target, "Replacement", "do not replace")
            self.assertEqual(original, target.read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
