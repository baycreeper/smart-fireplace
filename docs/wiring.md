# Parts and wiring

[Project overview](../README.md) · [Software setup](setup.md) · [Enclosure dimensions](../hardware/README.md)

Use the **three-pin** drawing for the wall sensor in this build. The original **four-pin** drawing at the bottom is for a bare DHT22. Both use the same room firmware. The relay has its own XIAO and USB power cable.

## Parts list

| Qty | Part | What to check |
| ---: | --- | --- |
| 2 | Seeed Studio XIAO ESP32-C6 | Downward headers fit the compact relay base. Use low-profile soldered leads for the wall case. |
| 1 | DHT22 temperature and humidity module | A three-pin carrier with a mounting hole, 3.3 V operation and a data pull-up. Check the board dimensions against the wall case. |
| 1 | Single-channel relay **module** | The project uses an active-high 3.3 V optocoupler board with a driver and screw terminals. Verify input polarity, supply voltage and current in the module's data sheet. |
| 2 | USB-C cables and suitable USB power sources | At least one cable must carry data for installation. |
| 1 set | Insulated wire and connectors | Use female jumper ends on the controller headers and wire ends suitable for the module's screw terminals. |
| 1 | Home Assistant host | An existing setup works. The fresh-install guide uses Linux, Docker Compose and a 2.4 GHz Wi-Fi network. |
| Optional | Printed parts and fasteners | Compact base and lid, four M3 × 8 mm countersunk screws, 2.5 mm ties, 1 mm insulating foam tape. For the wall sensor, match the mounting screw to your module's tab and use appropriate wall fixings. |
| Optional | Bare DHT22 and 4.7 kΩ resistor | Alternative to the three-pin carrier. The printed wall case assumes the carrier. |
| Optional | Half-size 400-point breadboard | Use the larger enclosure for this version. |

**Before wiring**, disconnect all power. View each XIAO from the component side with USB-C at the top. Match the printed labels on the module in your hand. Different boards put the terminals in different orders. Red is 3.3 V, dark gray is ground and blue is the signal. Crossings without a junction dot are separate wires.

## Room sensor with three-pin module

![Three-pin DHT22 breakout wiring to XIAO ESP32-C6](images/room-breakout.png)

| Room XIAO | DHT22 module |
| --- | --- |
| 3V3 | VCC or + |
| D2 / GPIO2 | DATA, OUT or S |
| GND | GND or − |

Check whether the module already provides a DATA pull-up. If it lacks one, add a 4.7 kΩ resistor between DATA and 3V3, following the electrical connection in the four-pin drawing. Keep the data lead short. Run the wires through the wall case divider and keep the sensor grille clear.

[Full-size PNG](images/room-breakout.png) · [Editable SVG](images/room-breakout.svg) · [Room firmware](../esphome/xiao-room-demo.yaml)

## Controller with active-high relay

![XIAO ESP32-C6 D1 to relay IN with module ground and conditional 3.3 V supply. The switching side is unloaded.](images/relay.png)

| Controller XIAO | Module control side | Purpose |
| --- | --- | --- |
| D1 / GPIO1 | IN | High requests ON. Low requests OFF. |
| GND | GND | Shared reference for this three-terminal input board |
| 3V3 | VCC | Only if the module runs on 3.3 V and the board has enough supply current during Wi-Fi activity and relay pickup |

**Check power first.** A 3.3 V input rating alone does not establish the supply voltage or current draw. If the module specifications or XIAO supply margin are unknown, leave the module unplugged. The onboard LED lets you try the software without it. Never power a bare coil from a GPIO or feed 5 V into an input pin on the XIAO.

The controller firmware has two output polarities. D1 uses `inverted: false`. The onboard LED on GPIO15 uses `inverted: true`. The LED mirrors the requested state, so the two pin voltages differ.

| Software command | D1 after firmware initialization | Onboard LED | Expected continuity on an isolated, working SPDT relay |
| --- | --- | --- | --- |
| Off | Low | Off | COM–NC closed, COM–NO open |
| On | High | On | COM–NC open, COM–NO closed |

**COM** is common, **NO** is normally open and **NC** is normally closed. Leave all three free of external wiring. The firmware cannot establish pin state during every phase of reset or detect welded contacts. Check the module's behavior with the [unloaded bench checklist](checks.md). A relay that energizes on Low does not match this configuration.

For a fireplace, the exact appliance manual and its approved interface determine which external controls are permissible. This diagram ends at the module. Keep the original safety circuit intact and have a qualified fireplace technician assess the appliance. Keep the prototype outside the appliance and its clearance zones.

[Full-size PNG](images/relay.png) · [Editable SVG](images/relay.svg) · [Controller firmware](../esphome/xiao-led-demo.yaml)

## Original four-pin DHT22 drawing

![Bare DHT22 viewed from the grille, with a 4.7 kΩ pull-up from 3V3 to DATA and pin 3 left open](images/XIAO-Room-DHT22.png)

With the grille facing you and the leads pointing down, count from the left. Pin 1 goes to 3V3, pin 2 to D2, pin 3 stays open and pin 4 goes to GND. The resistor connects across pins 1 and 2. Here the unused pin marked NC means **no connection**.

[Original PNG](images/XIAO-Room-DHT22.png) · [Editable SVG](images/room.svg)

## References

[Seeed board pin map](https://wiki.seeedstudio.com/xiao_esp32c6_getting_started/) · [ESPHome DHT pull-up notes](https://esphome.io/components/sensor/dht/) · [ESPHome GPIO behavior at reset](https://esphome.io/components/switch/gpio/#interlocking)

**Next → [Install and pair the boards](setup.md)**
