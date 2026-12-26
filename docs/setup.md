# Build a Smart Fireplace bench prototype

[Overview](../README.md) · [Parts and wiring](wiring.md) · [Bench checklist](checks.md) · [Print guide](../hardware/README.md)

The goal is to see a real room reading drive the controller LED and an unloaded relay. You can follow the entire software guide with the relay unplugged. Leave the relay's COM, NO and NC terminals disconnected throughout.

**Already running Home Assistant or ESPHome?** Keep your current installation. Copy the two [device YAML files](../esphome/) into your ESPHome configuration directory and supply the four [secret names](../examples/secrets.example.yaml) locally. Preserve your existing devices' API keys and names during an update. Skip the Docker setup if you already have Device Builder. Use only one thermostat per output.

## 1. Identify the two boards

Label the boards before flashing. The two USB connectors look identical.

| Node | File | Connection |
| --- | --- | --- |
| XIAO Room | [xiao-room-demo.yaml](../esphome/xiao-room-demo.yaml) | D2 / GPIO2 reads the DHT22. |
| XIAO Demo | [xiao-led-demo.yaml](../esphome/xiao-led-demo.yaml) | D1 / GPIO1 commands the active-high module. GPIO15 drives the onboard LED. |

Follow the [parts list and circuit diagrams](wiring.md) with USB unplugged. Use low-profile wiring on the sensor if you plan to print the [wall enclosure](../hardware/README.md#wall-sensor). Check the relay module's supply requirements and polarity before connecting it. GPIO3 and GPIO14 handle antenna selection and power on both XIAOs.

## 2. Start a fresh Linux host

Use a Linux machine with Git, Docker Engine, the Compose plugin and Python 3. Run these commands **in the server's Linux shell**. Choose an unused directory. If you downloaded the project ZIP, extract it, enter the extracted folder and start at the copy command.

```sh
git clone https://github.com/baycreeper/smart-fireplace.git ~/xiao-lab
cd ~/xiao-lab
cp -n compose.example.yaml compose.yaml
python3 scripts/init-secrets.py
docker compose config --quiet
docker compose up -d
docker compose ps
```

The [script](../scripts/init-secrets.py) asks for your Wi-Fi details and creates `esphome/secrets.yaml` with distinct random API keys. It refuses to overwrite an existing file. Keep a private backup. The [Compose example](../compose.example.yaml) starts Home Assistant on the host network and Device Builder on the host's loopback address. For a host already running Home Assistant, use `docker compose up -d esphome` to start only the builder.

**On your laptop**, open a separate terminal. Replace `user@server` with your SSH login and leave this terminal open while using the dashboards.

```sh
ssh -N -L 6052:127.0.0.1:6052 -L 8123:127.0.0.1:8123 user@server
```

Open [Device Builder](http://127.0.0.1:6052) and [Home Assistant](http://127.0.0.1:8123) on the laptop. Complete Home Assistant onboarding on a fresh install. Both containers should stay running if the SSH connection closes. Reopen the tunnel to reach them again. Keep the server on a trusted network and keep Device Builder private.

## 3. Install and pair

1. In Device Builder, find **XIAO Room**. Use the three-dot menu to **Validate** the YAML. Repeat for **XIAO Demo**.
2. Plug only the room XIAO into the laptop using a USB data cable. Open Device Builder in a desktop browser with Web Serial, such as Chrome or Edge. Choose **Install** on the room card, select the option for USB on this computer and pick the XIAO serial port. Wait for the upload to finish.
3. If the direct USB option is unavailable, select **Manual download** and choose the factory image for the first install. Open [ESPHome Web](https://web.esphome.io/) on the computer with the USB cable, connect to the board and install that image. Keep firmware images private because they contain your configuration.
4. Check the logs or router's device list for the board's LAN address. Repeat the install for the controller with its own file. Power both boards.
5. In Home Assistant, open **Settings → Devices & services → Add integration → ESPHome**. Pair each board at its own LAN address using its encryption key from `esphome/secrets.yaml`. Use `room_api` for XIAO Room and `led_api` for XIAO Demo.
6. Open **Developer Tools → States**. Confirm temperature and humidity are numeric and **Demo Timeout** is Off. Copy the exact entity IDs for the next step. The two boards can have different name prefixes.

### Later wireless updates

For an already paired controller, leave the relay contacts isolated. In the project directory on the server, supply the controller's own LAN IP. This avoids relying on multicast discovery through Docker.

```bash
read -r -p "Controller LAN IP > " RELAY_IP
docker compose exec -T esphome esphome run /config/xiao-led-demo.yaml --device "$RELAY_IP" --no-logs
```

**Successfully compiled** means the image exists on the server. Look for **Successfully uploaded** and confirm the board reconnects. To send an already compiled image from the same unchanged configuration, run the following in the same shell.

```bash
docker compose exec -T esphome esphome upload /config/xiao-led-demo.yaml --device "$RELAY_IP"
```

For a room update, change both the file and target address to the room node's. The [original relay migration script](../scripts/upload-relay.sh) is only for an older, matching active-low installation under `~/xiao-lab` with sudo. It backs up and edits that controller file, then starts an update. **Skip it on a fresh build.** This repository already sets D1 active high.

## 4. Connect the thermostat and watchdog

The examples use the following IDs. Replace all occurrences with your actual values, including the names inside templates and quoted strings.

| Example ID | Choose this entity |
| --- | --- |
| `sensor.xiao_room_temperature` | DHT22 temperature in °F or °C |
| `switch.xiao_demo_test_led` | Relay and LED command |
| `binary_sensor.xiao_demo_demo_timeout` | Controller lockout state |
| `button.xiao_demo_reset_demo_timeout` | Controller timeout reset |
| `climate.fireplace_demo` | Thermostat created below |

**Thermostat.** In **Settings → Devices & services → Helpers → Create helper**, choose **Generic Thermostat**. Name it Fireplace Demo. Select the room temperature sensor and the Test LED switch. Use heating, start in Off and keep the switch off during setup. Copy the new climate entity ID from Developer Tools. If you prefer YAML, merge the [thermostat fragment](../home-assistant/thermostat.example.yaml) into `configuration.yaml` instead of creating a helper. It uses 1 °F tolerances and setpoint steps on a Fahrenheit installation. Adjust for your units.

**Watchdog.** Open **Settings → Automations & scenes → Create automation** and start an empty automation. Choose **Edit in YAML**. Copy the [watchdog](../home-assistant/automations.example.yaml) from `alias:` onward, removing two leading spaces from each line so the alias, triggers, conditions, actions and mode start at the left margin. Apply the ID substitutions and save. Confirm the automation is enabled.

Alternatively, append the complete single list entry to `automations.yaml` if your installation includes that file. Replace an initial empty list (`[]`) only when the file has no automations. Preserve all existing entries. The fresh Compose installation stores Home Assistant files under `homeassistant/`. The tracked `home-assistant/` directory contains examples only.

If you edited files, run the configuration check under **Developer Tools → YAML** before restarting Home Assistant for the thermostat or reloading automations for the watchdog. Use one installation method for each component.

## 5. Try one heat cycle

With the relay **unloaded**, set a target a few degrees above the current valid room reading, well below 90 °F. Select Heat. The onboard LED should turn on. Lower the target below the room reading. The LED should turn off while the thermostat may still show Heat. Return the thermostat to Off.

| Symptom | First check |
| --- | --- |
| Heat immediately returns to Off | Open the watchdog's latest trace. Check the temperature, its unit and the timeout sensor. A powered-down room node can cause this. |
| LED responds but relay seems backwards | Leave the contacts isolated. Compare the module's trigger polarity, D1 wiring and the [expected continuity table](wiring.md#controller-with-active-high-relay). |
| A board shows Offline in Device Builder | Check the board's IP and Home Assistant connection. Device discovery can fail across a Docker bridge. |
| Build log mentions a different CMake source path | Use **Clean build files** on the affected card and rebuild that board. Keep the YAML and keys. |
| Readings are consistently warm | Check the case divider, vent openings, placement and proximity to the XIAO or other heat sources. |

Continue with the [bench checks](checks.md), then [print and assemble the cases](../hardware/README.md). Add [Google Home](google-home.md) only after local control behaves as expected.

## References

[ESPHome installation](https://esphome.io/install/getting-started/) · [ESPHome CLI](https://esphome.io/guides/cli/) · [Generic Thermostat](https://www.home-assistant.io/integrations/generic_thermostat/)
