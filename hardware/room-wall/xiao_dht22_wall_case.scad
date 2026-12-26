// Wall-mounted room temperature & humidity sensor enclosure.
// XIAO ESP32-C6, direct wired; three-pin DHT22 breakout.
// Dimensions in mm. Select base or lid for printing.
// Sensor mounting slot is adjustable; check your module's exact dimensions.
part = "base"; // [base,lid,assembled,layout]
L=80;
W=53;
H=20; // rear shell depth
T=2.4; // front plate
wall=2.2;
floor=2.8;
R=8;
D=40; // thermal divider x
sensor_x=21;
sensor_mount_y0=35.5;
sensor_mount_y1=45;
sensor_pilot=2.5; // M3 self-tapping pilot slot; adapt to actual sensor mount
pcb_x=61;
pcb_y=5;
pcb_width=17.8;
pcb_length=21;
pcb_lift=3;
clip_clearance=.30;
clip_thickness=1.3;
clip_hook=.75;
clip_depth=7.2;
clip_width=9;
clip_centers=[17,36];
$fn=48;
eps=.04;

module rounded_prism(l,w,r,h) {
    linear_extrude(height=h)
        offset(r=r) translate([r,r]) square([l-2*r,w-2*r]);
}
module y_slot(x,y0,y1,d,h) {
    hull() {
        translate([x,y0,0]) cylinder(d=d,h=h);
        translate([x,y1,0]) cylinder(d=d,h=h);
    }
}
module shell() {
    difference() {
        rounded_prism(L,W,R,H);
        translate([wall,wall,floor])
            rounded_prism(L-2*wall,W-2*wall,R-wall,H-floor+eps);
    }
}
module divider() {
    difference() {
        translate([D-.8,wall-eps,floor-eps]) cube([1.6,W-2*wall+2*eps,H-floor-0.2+eps]);
        // Pass direct sensor wires through the narrow notch near the bottom.
        translate([D-2,7,H-8]) cube([4,7,8+eps]);
    }
}
module sensor_mount() {
    // Raised slotted pedestal gives variable mounting-hole height.
    difference() {
        translate([sensor_x-5,sensor_mount_y0-2,floor-eps])
            cube([10,sensor_mount_y1-sensor_mount_y0+4,3.6+eps]);
        translate([0,0,floor])
            y_slot(sensor_x,sensor_mount_y0,sensor_mount_y1,sensor_pilot,3.7);
    }
    // Supports for the lower part of the sensor PCB; leave sides and front open.
    for (y=[11,26])
        translate([sensor_x-9,y,floor-eps]) cube([18,2.2,3.5+eps]);
}
module xiao_cradle() {
    // Edge support rails; direct-wire PCB is retained with nonconductive foam tape.
    for(x=[pcb_x-pcb_width/2-.6,pcb_x+pcb_width/2-1.1])
        translate([x,pcb_y,floor-eps]) cube([1.7,pcb_length,pcb_lift+eps]);
    translate([pcb_x-5,pcb_y+5,floor-eps]) cube([10,12,2.1+eps]);
    translate([pcb_x-9.4,pcb_y+pcb_length+.6,floor-eps]) cube([18.8,1.8,pcb_lift+.7+eps]);
}
module wall_mount_hole(x,y) {
    translate([x,y,-eps]) cylinder(d=3.6,h=floor+2*eps);
    translate([x,y,floor-1.9]) cylinder(d1=3.6,d2=7.4,h=1.9+eps);
}
module left_recess(y) {
    // Internal shallow pocket, does not go through exterior.
    translate([wall-.92,y-clip_width/2-.35,H-6.4])
        cube([1.1,clip_width+.7,2.7]);
}
module base() {
    difference() {
        union() {
            shell();
            divider();
            sensor_mount();
            xiao_cradle();
        }
        // USB-C cable relief, open during printing, hidden beneath installed cover.
        translate([pcb_x-8.5,-eps,4.6]) cube([17,wall+2*eps,H-4.6+eps]);
        // Two concealed wall screw holes, positioned outside component footprints.
        wall_mount_hole(9.5,41.5);
        wall_mount_hole(70.5,41.5);
        for(y=clip_centers) {
            left_recess(y);
            translate([L,0,0]) mirror([1,0,0]) left_recess(y);
        }
    }
}
module left_clip(y) {
    // In assembled coordinates z=0 is the inside face of the cover.
    x=wall+clip_clearance;
    translate([x,y-clip_width/2,-clip_depth])
        cube([clip_thickness,clip_width,clip_depth+eps]);
    // Ramped detent: less than 45 degree slope for support-free printing.
    // Model the shape in X/Z, extruded along Y.
    translate([0,y+clip_width/2,0])
        rotate([90,0,0])
            linear_extrude(height=clip_width)
                polygon([[x+.03,-6.6],[x-clip_hook,-5.65],
                         [x-clip_hook,-4.8],[x+.03,-3.85]]);
}
module front_face() {
    difference() {
        rounded_prism(L,W,R,T);
        // Sensor slots: strong ribs and direct ventilation over the DHT22.
        for (y=[13:4.2:38.2])
            translate([9,y,-eps]) rounded_prism(24,2.5,1.2,T+2*eps);
        // Separate electronics ventilation above the XIAO.
        for (y=[39,43.5])
            translate([52,y,-eps]) rounded_prism(18,2.2,1.05,T+2*eps);
    }
}
module installed_lid() {
    union() {
        front_face();
        for(y=clip_centers) {
            left_clip(y);
            translate([L,0,0]) mirror([1,0,0]) left_clip(y);
        }
    }
}
module print_lid() {
    // Print external face down, clips grow vertically upward.
    translate([0,W,T]) rotate([180,0,0]) installed_lid();
}
module component_preview() {
    // Representative component envelope, actual breakout PCB may differ.
    color([0.14,.39,.25]) translate([sensor_x-9,8,floor+3.5]) cube([18,37,1.6]);
    color([.93,.93,.89]) translate([sensor_x-7.55,15,floor+5.1]) cube([15.1,25.1,7.7]);
    color([.18,.46,.3]) translate([pcb_x-8.9,pcb_y,floor+pcb_lift]) cube([17.8,21,1.2]);
    color([.67,.69,.72]) translate([pcb_x-4.3,pcb_y,floor+pcb_lift+1.2]) cube([8.6,7.3,3]);
}
if(part=="base") base();
else if(part=="lid") print_lid();
else if(part=="assembled") {
    color("white") base();
    color("white") translate([0,0,H]) installed_lid();
}
else if(part=="layout") {
    color("white") base();component_preview();
    color("white") translate([L+10,0,H]) installed_lid();
}
