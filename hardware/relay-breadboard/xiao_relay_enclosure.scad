// XIAO ESP32-C6 + 400-point breadboard + mechanical relay
// Parametric low-voltage bench/electronics enclosure. Units: mm.
// Render with part = "base" or "lid". Use "assembled" or "layout" for inspection.
// Designed for room-temperature use, not installation in a gas appliance.
part = "base"; // [base,lid,assembled,layout]
length = 112;
width = 104;
base_height = 36;
wall = 2.4;
floor = 3;
lid_thickness = 3;
corner_radius = 5;
boss_diameter = 9.2;
boss_inset = 6.5;
pilot_diameter = 2.7; // M3 screws, gently self-tap; adjust to match print/material
pilot_depth = 9;
clearance_diameter = 3.4;
$fn = 48;
eps = 0.05;

assert(length >= 110 && width >= 100, "Keep enough room for the half breadboard and relay.");
assert(base_height >= 28, "Allow space for relay, headers and wires.");
mounts = [
    [boss_inset, boss_inset],
    [length-boss_inset, boss_inset],
    [boss_inset,width-boss_inset],
    [length-boss_inset,width-boss_inset]
];

module rounded_prism(l,w,r,h) {
    linear_extrude(height=h)
        offset(r=r) translate([r,r]) square([l-2*r,w-2*r]);
}
module shell() {
    difference() {
        rounded_prism(length,width,corner_radius,base_height);
        translate([wall,wall,floor])
            rounded_prism(length-2*wall,width-2*wall,
                max(corner_radius-wall,0.6),base_height-floor+eps);
    }
}
module screw_bosses() {
    for (p=mounts)
        translate([p[0],p[1],floor-eps])
            cylinder(h=base_height-floor+eps,d=boss_diameter);
}
module board_guides() {
    // 86 x 57 pocket for nominal 83 x 55 breadboard; use adhesive if desired.
    translate([12,8,floor-eps]) cube([82,2,2+eps]);
    translate([12,67,floor-eps]) cube([82,2,2+eps]);
    translate([9,17,floor-eps]) cube([2,42,2+eps]);
    translate([97,17,floor-eps]) cube([2,42,2+eps]);
}
module wall_slot(x,y,w,z) {
    // Open at the top during printing, then closed by lid.
    translate([x-wall-eps,y-w/2,z]) cube([2*wall+2*eps,w,base_height-z+eps]);
}
module strap_holes() {
    // Two pairs of floor slots for 2.5-3.5 mm miniature cable ties.
    // Relay bay approx 58 x 26, terminals face the short enclosure sides.
    for (x=[34,64], y=[73,96])
        translate([x-2.15,y-4,-eps]) cube([4.3,8,floor+2*eps]);
}
module base() {
    difference() {
        union() {
            shell();
            screw_bosses();
            board_guides();
        }
        for (p=mounts)
            translate([p[0],p[1],base_height-pilot_depth])
                cylinder(h=pilot_depth+eps,d=pilot_diameter);
        wall_slot(0,37,22,10); // side access for USB-C cable
        wall_slot(0,83,14,18); // control wire access
        wall_slot(length,83,14,18); // switch-side wire access
        strap_holes();
    }
}
module lid() {
    difference() {
        rounded_prism(length,width,corner_radius,lid_thickness);
        for (p=mounts)
            translate([p[0],p[1],-eps])
                cylinder(h=lid_thickness+2*eps,d=clearance_diameter);
        // Vent slots over both low-voltage electronics areas.
        for (x=[25:10:85], y=[35,83])
            translate([x-1.4,y-9,-eps])
                rounded_prism(2.8,18,1.35,lid_thickness+2*eps);
    }
}
module components_preview() {
    // Space claims only: exact relay dimensions and USB placement vary.
    color([0.92,0.93,0.95]) translate([12,11,floor]) cube([83,55,8.5]);
    color([0.16,0.35,0.22]) translate([18,29,floor+10])
        cube([21,18,2]);
    color([0.25,0.25,0.25]) translate([26,74,floor])
        cube([54,20,1.6]);
    color([0.12,0.33,0.68]) translate([42,75,floor+1.6])
        cube([19,16,15.5]);
    color([0.17,0.62,0.28]) for (x=[27,68])
        translate([x,76,floor+1.6]) cube([11,16,10]);
}
if (part=="base") base();
else if (part=="lid") lid();
else if (part=="assembled") {
    color("slategray") base();
    color("lightgray") translate([0,0,base_height]) lid();
}
else if (part=="layout") {
    color("slategray") base();
    components_preview();
    color("lightgray") translate([length+12,0,0]) lid();
}
