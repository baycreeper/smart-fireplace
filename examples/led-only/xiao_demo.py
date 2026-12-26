#!/usr/bin/env python3
"""Prepare two XIAO ESP32C6 nodes in ~/xiao-lab/esphome for a desk demo.

Run as your normal SSH user, with Python 3. This script only writes local
configuration files. It does not flash boards, contact Google, change Home
Assistant, or send credentials to any other computer. See --guide for setup.
"""
import argparse
import base64
import getpass
import json
import os
from pathlib import Path
import secrets
import sys

ROOT = Path.home() / "xiao-lab" / "esphome"
LED = """# Desk demonstration only. Do not attach any external output or appliance.
esphome:
  name: xiao-led-demo
  friendly_name: XIAO Demo

api:
  encryption:
    key: !secret led_api
  on_client_disconnected:
    - if:
        condition:
          not:
            api.connected:
              state_subscription_only: true
        then:
          - switch.turn_off: demo_led

esp32:
  board: seeed_xiao_esp32c6
  framework:
    type: esp-idf

logger:

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
  power_save_mode: none

ota:
  - platform: esphome
    encryption:

# Select and enable the XIAO's on-board ceramic antenna before Wi-Fi starts.
switch:
  - platform: gpio
    id: antenna_select
    internal: true
    pin: GPIO14
    restore_mode: ALWAYS_OFF
  - platform: gpio
    id: antenna_power
    internal: true
    pin:
      number: GPIO3
      inverted: true
    restore_mode: ALWAYS_ON
  - platform: gpio
    id: demo_led
    name: "Test LED"
    icon: mdi:led-on
    pin:
      number: GPIO15
      inverted: true
      # The board already has its user LED on this strapping pin.
      ignore_strapping_warning: true
    restore_mode: ALWAYS_OFF
"""
ROOM = """# 3.3 V DHT22 DATA to D2 (GPIO2), with pull-up to 3.3 V.
esphome:
  name: xiao-room-demo
  friendly_name: XIAO Room

api:
  encryption:
    key: !secret room_api

esp32:
  board: seeed_xiao_esp32c6
  framework:
    type: esp-idf

logger:

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
  power_save_mode: none

ota:
  - platform: esphome
    encryption:

# Select and enable the XIAO's on-board ceramic antenna before Wi-Fi starts.
switch:
  - platform: gpio
    id: antenna_select
    internal: true
    pin: GPIO14
    restore_mode: ALWAYS_OFF
  - platform: gpio
    id: antenna_power
    internal: true
    pin:
      number: GPIO3
      inverted: true
    restore_mode: ALWAYS_ON

sensor:
  - platform: dht
    model: DHT22
    pin: GPIO2
    update_interval: 10s
    temperature:
      name: "Temperature"
      accuracy_decimals: 1
      filters:
        - timeout: 35s
    humidity:
      name: "Humidity"
      accuracy_decimals: 1
      filters:
        - timeout: 35s
"""

GUIDE = """
XIAO LED THERMOSTAT  |  Desk test only

Keep the fireplace disconnected. Use the first XIAO's built-in light as the
only indicator. No relay, appliance, external output or mains wiring is used.
Use USB data cables and flash one board at a time. Installing replaces the
firmware on the selected board.

1. On the Ubuntu server
   Run python3 ~/xiao_demo.py as the same account that created ~/xiao-lab.
   Enter your exact home Wi-Fi name (2.4 GHz) and password privately.
   If the containers are already up, continue to step 2. Otherwise run
      cd ~/xiao-lab
      sudo docker compose up -d
      sudo docker compose ps
   Keep the server on a trusted LAN. Do not forward these ports on the router.

2. On your PC
   In a new PowerShell window run the following command, replacing LOGIN
   with the same username@host or SSH alias you normally use.
      ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:6052:127.0.0.1:6052 -L 127.0.0.1:8123:127.0.0.1:8123 LOGIN
   The quiet window is normal. Leave it open. Use Edge or Chrome.
   Home Assistant    http://127.0.0.1:8123
   ESPHome Builder   http://127.0.0.1:6052
   Create your Home Assistant account, choose your location and set the
   temperature unit to Fahrenheit if desired. Refresh Builder to see both
   nodes. Keep secrets, keys and compiled binaries private.

3. Flash the LED board
   Connect one XIAO to your PC. In Builder, select xiao-led-demo, then Install
   and the option to use this computer's USB port. Select the matching serial
   device. The first build may need several minutes and internet access.
   If USB is unavailable, use the manual download option for the factory
   image, then use https://web.esphome.io in Edge or Chrome to install it.
   Use the factory image for first flash, never an OTA-only file.
   If needed, hold BOOT as you reconnect USB and release after it connects.
   Disconnect and reconnect normally after installing.

4. Pair in Home Assistant
   Under Settings > Devices & services, open the discovered ESPHome node
   and choose Add or Configure. If missing, choose Add integration > ESPHome
   and use the board's LAN IP from your router or USB logs, port 6053.
   To privately display just the key for this board in SSH, run
      python3 ~/xiao_demo.py --key led
   Test the Test LED switch manually in Home Assistant, then turn it off.
   The ESPHome editor may show Offline because the local Docker bridge
   limits discovery. The integration in Home Assistant is the actual test.

5. Add the room board
   Remove USB power before wiring. On a bare four-pin DHT22, facing the
   vented front with pins pointing down, left to right use 3V3, DATA (D2),
   unused, GND. Fit a 4.7k pull-up from DATA to 3V3. With a three-pin module
   follow its labels and check for an existing pull-up. Use 3.3 V logic.
   Keep the sensor in room air away from the board's heat and sunlight.
   Repeat steps 3 and 4 with xiao-room-demo and the second XIAO. Its key is
      python3 ~/xiao_demo.py --key room
   Verify changing temperature and humidity readings before continuing.

6. Make one thermostat
   Settings > Devices & services > Helpers > Create helper > Generic Thermostat.
   Name it Fireplace Demo. Select XIAO Room Temperature as the temperature
   sensor and XIAO Demo Test LED as the actuator switch. Choose heating,
   leave cooling disabled, and start in Off. Leave other settings at defaults.
   Select Heat and set a target 3 F above the room reading. The LED should
   light. Set the target 3 F below the reading. It should go dark. Raise
   the target again, then choose Off. Confirm the LED goes dark again.
   Mode Heat allows temperature-driven cycling. It is not a force-on command.
   If a reading disappears or goes stale, choose Off and check the sensor.
   This demo has no appliance safety or flame detection functions.

7. Optional Google Home step
   Once local tests work, use Home Assistant's Google Home integration.
   The hosted route uses a paid subscription after its trial. The manual
   alternative requires external HTTPS and a Google developer project.
   https://www.home-assistant.io/integrations/google_assistant/
   In voice assistant exposure settings, select the Fireplace Demo climate
   entity, not the Test LED switch. Optionally expose Room Humidity.
   After linking the account in Google Home, test Heat, a new target, and Off.
   The DHT22 supplies room temperature. Nothing here senses or controls gas.

For more information
   https://esphome.io/install/getting-started/
   https://wiki.seeedstudio.com/xiao_esp32c6_getting_started/
   https://esphome.io/components/sensor/dht/
   https://www.home-assistant.io/integrations/generic_thermostat/
"""

def create_config(root, ssid, password):
    if not 1 <= len(ssid.encode("utf-8")) <= 32:
        raise ValueError("Enter a Wi-Fi name that fits in 1 to 32 UTF-8 bytes.")
    if not 8 <= len(password.encode("utf-8")) <= 63:
        raise ValueError("Use a home WPA passphrase of 8 to 63 bytes.")
    if any(c in ssid + password for c in ("\0", "\n", "\r")):
        raise ValueError("Use a single line for each Wi-Fi field.")
    credentials = {"wifi_ssid": ssid, "wifi_password": password}
    for node in ("led", "room"):
        credentials[node + "_api"] = base64.b64encode(secrets.token_bytes(32)).decode()
    # Quote strings for YAML, including special characters in Wi-Fi names.
    private = "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n"
                      for k, v in credentials.items())
    outputs = {"secrets.yaml": private,
               "xiao-led-demo.yaml": LED,
               "xiao-room-demo.yaml": ROOM}
    for name in outputs:
        path = root / name
        if path.exists() or path.is_symlink():
            raise FileExistsError(f"{name} already exists. No files changed.")
    created = []
    try:
        for name, data in outputs.items():
            path = root / name
            with path.open("x", encoding="utf-8") as f:
                created.append(path)
                f.write(data)
    except BaseException:
        for path in created:
            path.unlink(missing_ok=True)
        raise

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--key", choices=["led", "room"],
                         help="Show just one API pairing key in your terminal.")
    options.add_argument("--guide", action="store_true", help="Show the setup guide.")
    args = parser.parse_args()
    if args.guide:
        print(GUIDE)
        return
    if not ROOT.is_dir() or ROOT.is_symlink():
        sys.exit("Run this on Ubuntu after creating ~/xiao-lab/esphome.")
    if args.key:
        prefix = args.key + "_api:"
        for line in (ROOT / "secrets.yaml").read_text(encoding="utf-8").splitlines():
            if line.startswith(prefix):
                print(json.loads(line[len(prefix):].strip()))
                return
        sys.exit("Pairing key not found. Check your local secrets file.")
    if not sys.stdin.isatty():
        sys.exit("Use an interactive SSH terminal for hidden password entry.")
    os.umask(0o077)
    if (ROOT / "secrets.yaml").exists():
        sys.exit("secrets.yaml exists. Nothing changed. Use --guide or --key.")
    print("Two-board LED demo. Keep both boards disconnected from the fireplace.")
    ssid = input("2.4 GHz Wi-Fi name (SSID): ")
    password = getpass.getpass("Wi-Fi password (hidden): ")
    if getpass.getpass("Repeat password (hidden): ") != password:
        sys.exit("Passwords differ. Nothing was written. Please run again.")
    create_config(ROOT, ssid, password)
    print("Created both ESPHome configs and a private secrets file.")
    print("Refresh ESPHome Builder. Run python3 ~/xiao_demo.py --guide for steps.")

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as err:
        sys.exit(str(err))
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nCancelled.")
