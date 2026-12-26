# What the controller checks

The wall node measures the room. Home Assistant decides when to request heat. The controller limits how long the output stays on. These are separate layers. None can prove that a physical contact moved, that combustion stopped or that the appliance is cool.

| Event | Expected software behavior |
| --- | --- |
| Continuous ON reaches 90 minutes | The controller latches its timeout flag and commands GPIO1 off. The flag is configured for persistence. |
| An OFF transition before 90 minutes | The controller cancels that timer. A new ON transition starts a fresh 90 minutes. Thermostat cycling counts as separate runs. |
| Wi-Fi disconnect, last subscribed API client disconnect, or OTA begins | The controller commands the output off. Another subscribed API client can keep the API condition true. |
| No new DHT reading for 35 seconds | The room node's timeout filter invalidates the reading. The Home Assistant watchdog responds when it sees an invalid temperature. |
| At least 90 °F (about 32.22 °C), missing temperature, invalid units or a timeout state other than off | While the thermostat is in heat mode the watchdog requests Off. It checks on relevant state changes, Home Assistant startup and every 15 seconds. |
| Both climate and switch report off within 10 seconds of a watchdog trip | The example clears an active timeout flag. It leaves the thermostat off. If confirmation times out, the reset action is skipped. |

**Limits.** If the entire room board loses power, its local 35-second filter stops running too. Detection then depends on Home Assistant reporting the node as unavailable. The watchdog runs in Home Assistant. A stale but plausible number, a direct switch command outside heat mode or an unavailable automation can bypass it. The room threshold cannot protect the electronics from local heat. The local timer tracks continuous runtime only. Even an always-off restore setting cannot control the pin before firmware takes over at boot. See [ESPHome's GPIO warning](https://esphome.io/components/switch/gpio/#interlocking).

## Offline checks

From the project root on Linux or macOS, create a virtual environment with PyYAML and Jinja2. An existing ESPHome Python environment can also run the final command with its own Python interpreter.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install PyYAML Jinja2
.venv/bin/python tests/check.py
```

These checks render the watchdog templates using simulated states and verify key settings in both YAML files. Validate each node separately with ESPHome using your own local secrets. The project source was checked with ESPHome 2026.12.2. The tests do not run a live Home Assistant instance.

## Unloaded bench checklist

- [ ] Physically isolate all relay switching terminals from the appliance and other circuits. Use the board LED to observe commands and a continuity meter on the isolated dry contacts to check the actual relay. Never measure continuity on a live circuit.
- [ ] Check COM–NO is open with the relay unpowered and when commanded off. Verify it closes only on demand. Check boot and reset for unexpected pulses. A handheld meter can miss a short pulse.
- [ ] Confirm the room readings update. Request Heat above the room temperature, then lower the target and confirm the output drops. Leave the thermostat off afterwards.
- [ ] Verify simulated missing and high-temperature readings trip the example watchdog. Never heat the appliance to test a sensor threshold.
- [ ] Verify the output drops when Wi-Fi is lost. Check the timeout, OFF confirmation and restart behavior separately.
- [ ] If a contact remains closed, changes state unexpectedly or the watchdog fails, stop and keep the hardware isolated.

These checks describe a prototype. They do not qualify a DIY relay or a printed case for gas-appliance service. Keep the manufacturer's controls and safety devices intact.
