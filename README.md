# Smart Fireplace

Two tiny ESP32 boards turn a wall-mounted thermometer and a relay into a thermostat you can control from Home Assistant or Google Home.

![Open controller case with a XIAO and relay on the left, vented room sensor on the right](docs/images/smart-fireplace.jpg)

*CAD render of the printable enclosures with representative electronics. The compact controller is 38 mm tall.*

**[Build guide](docs/setup.md) · [Parts and wiring](docs/wiring.md) · [Printable cases](hardware/README.md) · [Google Home](docs/google-home.md)**

## Why two boards?

The spot where the controller fits is a poor place to measure room temperature. A separate XIAO and DHT22 can sit across the room, near the people using it. That also gives Home Assistant a humidity reading without adding another sensor.

![The room node reports readings to Home Assistant, which sends a heat request to the relay controller](docs/images/system.svg)

Say the room is **68 °F** and you set the thermostat to **72 °F**. Home Assistant calls for heat. The second XIAO raises D1 and lights its onboard LED. With the example's 1 °F tolerance, a reading of **74 °F** ends that call. The thermostat can stay in Heat mode while the output is idle.

The first prototype used a half-size breadboard. Moving to jumper wires cut the controller case's footprint by about **60%**. The repo includes both versions so you can start on a breadboard and keep the same firmware when you switch cases.

> [!WARNING]
> **Build and test with the relay contacts disconnected.** This guide covers low-voltage electronics for a thermostat prototype. The LED indicates a command and cannot confirm flame or contact state. The room sensor cannot detect overheating inside the appliance. For an actual fireplace, have a qualified technician verify the manufacturer's approved controls for your exact model. Keep printed parts outside hot compartments and required clearance zones.

## Build one

1. **[Gather parts and wire the boards](docs/wiring.md).** Use the [three-pin DHT22](docs/images/room-breakout.png) or [bare four-pin sensor](docs/images/XIAO-Room-DHT22.png) diagram and the [active-high relay diagram](docs/images/relay.png).
2. **[Install ESPHome and pair both boards](docs/setup.md).** The guide includes a fresh Docker setup, USB installation and wireless updates. The [room firmware](esphome/xiao-room-demo.yaml) and [controller firmware](esphome/xiao-led-demo.yaml) use separate API keys.
3. **[Configure Home Assistant](docs/setup.md#4-connect-the-thermostat-and-watchdog).** Match the [thermostat](home-assistant/thermostat.example.yaml) and [watchdog](home-assistant/automations.example.yaml) examples to your local entity IDs.
4. **[Check the behavior](docs/checks.md)** with the relay unloaded. Verify polarity, startup, loss of readings and automatic shutoff before fitting the cases.
5. **[Add Google Home](docs/google-home.md)** if you want voice control or separate temperature and humidity readings. Local thermostat control works without Google.

> [!IMPORTANT]
> **Test LED** is the original Home Assistant switch name. In this version it controls **the relay output and the LED together**. The device names keep existing pairings usable. For a visual demo you can leave the relay module unplugged.

## What stops a heat request?

| Where | What happens |
| --- | --- |
| Room XIAO | Samples every 10 seconds. A reading expires after 35 seconds without a fresh sample while the node is running. |
| Home Assistant | While in Heat mode, the watchdog requests Off at **90 °F** or above, on invalid temperature or units, or if the timeout sensor fails to report Off. |
| Controller XIAO | Commands the output off after **90 continuous minutes**, on Wi-Fi loss, when the last subscribed API client disconnects or when an OTA update begins. |

Each real output-off transition ends the current timer. A later heat request starts a new one. After a timeout the example watchdog waits for **both** the thermostat and switch to report Off before clearing the lockout. It leaves the thermostat off. [See the limits and test cases](docs/checks.md).

## Print the enclosures

[Download all six STLs on Thingiverse](https://www.thingiverse.com/thing:7460301) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

For the pair shown above, print the **Wall-Sensor** and **Compact-Relay** bases and lids. If you’re using a half-size breadboard, choose **Breadboard-Relay** in place of **Compact-Relay**.

| Compact controller | Wall sensor |
| :---: | :---: |
| [![Controller base with jumper clearance and tie rails](hardware/relay-compact/open.jpg)](hardware/relay-compact/) | [![Wall sensor with separate vented chambers](hardware/room-wall/xiao_dht22_wall_preview.png)](hardware/room-wall/) |
| 92 × 50 × 38 mm · [Base](hardware/relay-compact/XIAO-Base.stl) · [Lid](hardware/relay-compact/XIAO-Lid.stl) · [STEP](hardware/relay-compact/XIAO-Compact.step) | 80 × 53 × 22.4 mm · [Base](hardware/room-wall/xiao_dht22_wall_base.stl) · [Lid](hardware/room-wall/xiao_dht22_wall_lid.stl) · [OpenSCAD](hardware/room-wall/xiao_dht22_wall_case.scad) |

Also included are the [400-point breadboard enclosure](hardware/relay-breadboard/) and [mounting instructions](hardware/README.md). Check your module sizes before printing.

## Files and license

The ESPHome files are the project configurations. The Home Assistant and Docker files are portable examples. Generate your own secrets locally and keep backups of existing pairing keys. The [offline checks](tests/check.py) cover the watchdog templates, pins and key generation. The [original LED-only experiment](examples/led-only/) is archived separately.

[MIT license](LICENSE)
