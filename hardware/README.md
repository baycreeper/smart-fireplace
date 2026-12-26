# Hardware and printed parts

All dimensions are millimeters. Import the STLs at 100% scale. A 0.4 mm nozzle, 0.2 mm layers and four walls are a starting point. Start with supports off. Inspect the short bridges under the tie anchors in the slicer. Use the case in a cool, dry location.

## Compact controller

[Base STL](relay-compact/XIAO-Base.stl) · [Lid STL](relay-compact/XIAO-Lid.stl) · [Fusion-compatible STEP](relay-compact/XIAO-Compact.step) · [CadQuery source](relay-compact/XIAO-Compact.py)

![Closed compact case](relay-compact/closed.jpg)

The outside measures **92 × 50 × 38** with the lid installed. The solid lid has an inner lip and a tongue that closes the cable slot. The cable openings admit dust. There is no ingress or heat rating.

1. Print the base floor down and the lid exterior down. The files already have these orientations.
2. Place 1 mm insulating foam tape on the center pedestal. The XIAO straddles it, USB-C facing the cable slot and the header pins pointing down. The model allows 25 mm under the board, including the jumper housings and wire bends.
3. Route the USB cable through the open slot. The fit check used a 30 × 14 × 9 plug housing and a 4.4 mm cord. The smaller end posts accept cable ties around the insulated jackets.
4. Rest the relay module on the low rails. Keep solder joints off the rails and floor. Thread a 2.5 mm tie under both rails through matching slots, then around the plastic relay body. Leave the screw terminals clear. Keep both switching contacts and the common terminal isolated from any external circuit.
5. Seat the tongue over the USB cable without pinching the jacket. The four corner bosses have 2.6 mm pilot holes for M3 × 8 mm countersunk fasteners. Start gently by hand. Stop if a post splits or the lid bends.

**Check the purchased board.** The fit model allows 70 × 20 including terminal blocks, 23 above the PCB underside and 4 below at the terminal ends. These are design allowances. The exact relay listing dimensions were unverified. Check terminal direction, wire clearance and underside projections before closing.

To adjust the dimensions, edit the parameters at the top of the Python model and run it with CadQuery 2.7. The script rewrites the STEP and both STLs next to the source. The STEP contains the assembled case and lid. Electronic components are excluded.

## Wall sensor

[Base STL](room-wall/xiao_dht22_wall_base.stl) · [Lid STL](room-wall/xiao_dht22_wall_lid.stl) · [OpenSCAD](room-wall/xiao_dht22_wall_case.scad)

![Wall case and representative component placement](room-wall/xiao_dht22_wall_preview.png)

The 80 × 53 × 22.4 case uses a snap-on face. Mount with the USB cable exiting downward. The two rear mounting holes are 61 mm apart. Keep the front slots clear.

- The left compartment holds a **three-pin DHT22 breakout**. The top mounting tab aligns with a raised 2.5 mm-wide pilot slot. Its centers span 9.5 mm. Check your tab, screw diameter and engagement depth before tightening. The drawing assumes an 18 × 37 board.
- The XIAO sits on the right with just 3 mm under it. Use low-profile wiring. Downward headers with full-size female jumpers will not fit this version.
- Route sensor leads through the divider notch. The partition and separate vents reduce heat transfer. Check the assembled readings against a reference away from drafts, direct sun, screens and heat sources.

For the OpenSCAD models set `part` to `base`, `lid`, `layout` or `assembled`. Export each printable part separately.

## Breadboard version

[Base STL](relay-breadboard/xiao_relay_base.stl) · [Lid STL](relay-breadboard/xiao_relay_lid.stl) · [OpenSCAD](relay-breadboard/xiao_relay_enclosure.scad)

The original 112 × 104 × 39 design has space for a half-size 400-point board, a tie-down relay bay and a vented cover. Its relay allowance differs from the compact model.

![Original half-size breadboard design](relay-breadboard/xiao_relay_preview.png)
