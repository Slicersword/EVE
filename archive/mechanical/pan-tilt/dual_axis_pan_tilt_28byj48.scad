/*
  Fully Parameterized Dual-Axis Pan/Tilt Mechanism
  Actuators: 2x 28BYJ-48 5V geared steppers
  Payload: 7 in display head + Raspberry Pi Camera Module v3

  Design intent:
  - FDM friendly, 0.4 mm nozzle
  - >=3 mm structural walls
  - 45 degree triangular gussets instead of unsupported horizontal shelves
  - 0.3 mm default mechanical clearance
  - M3 heat-set inserts where practical
  - Pan range: -90..+90 deg (software/end-stop limited)
  - Tilt range: -25..+35 deg (software/end-stop limited)

  IMPORTANT MECHANICAL NOTE:
  A 28BYJ-48 is best used with the tilt axis passing very close to the assembled
  head center of gravity. If the screen CG is far from the axis, use a reduction
  stage or counterbalance. This model keeps the mounting backplate close to the
  axis and provides an opposite-side pivot so the motor shaft is not the only
  radial support.

  Export workflow:
    Set PART below to one of:
      "assembly", "base", "yoke", "head", "coupler", "coupler_pair"
    Then F6 -> Export STL.
*/

$fn = 60;

// -----------------------------------------------------------------------------
// USER CALIBRATION / GLOBAL PARAMETERS
// -----------------------------------------------------------------------------
PART = "assembly";

clearance       = 0.30;   // general rotating/sliding clearance, radial/linear
press_fit_adj    = 0.00;   // printer-specific correction for heat-set holes
wall             = 3.20;   // minimum structural wall
floor_t          = 5.00;
chamfer           = 1.50;

m3_clear         = 3.40;
m3_tap           = 2.80;
m3_insert_od     = 4.20 + press_fit_adj;
m3_insert_depth  = 4.20;
m3_head_d        = 6.20;

// Camera screws are normally smaller than M3; kept separate and adjustable.
cam_screw_d      = 2.40;

// -----------------------------------------------------------------------------
// 28BYJ-48 MOTOR PARAMETERS
// -----------------------------------------------------------------------------
motor_body_d       = 28.0;
motor_body_depth   = 19.0;
motor_body_clear   = 0.60;
motor_flange_cc    = 35.0;
motor_flange_hole  = 3.5;
motor_shaft_d      = 5.0;
motor_shaft_flat   = 3.0;   // distance across the two flats
motor_shaft_len    = 9.0;

// -----------------------------------------------------------------------------
// BASE PARAMETERS
// -----------------------------------------------------------------------------
base_x              = 72;
base_y              = 72;
base_plate_t        = 6;
base_housing_od     = 38;
base_housing_h      = 22;
chassis_hole_x      = 56;
chassis_hole_y      = 56;
chassis_insert_side = false; // false = M3 clearance through holes

// -----------------------------------------------------------------------------
// PAN TURNTABLE / YOKE PARAMETERS
// -----------------------------------------------------------------------------
turntable_d        = 64;
turntable_t        = 7;
turntable_hub_od   = 18;
turntable_hub_h    = 13;

yoke_inner_x      = 72;  // clear distance between side plates
yoke_plate_t       = 5;
yoke_height        = 69;
yoke_plate_y       = 52;
tilt_axis_z        = 50;  // relative to top of turntable

gusset_len         = 18;
gusset_t           = 5;

// Tilt motor mounts outside LEFT side plate; shaft axis points along +X.
tilt_motor_body_relief = motor_body_d + motor_body_clear;

// Opposite-side support pivot (M3 screw acting as axle / retainer)
pivot_boss_od      = 12;
pivot_clear_d      = 3.5;

// -----------------------------------------------------------------------------
// HEAD / DISPLAY BRACKET PARAMETERS
// -----------------------------------------------------------------------------
head_crossbar_x      = 170;
head_crossbar_z      = 24;
head_crossbar_t      = 6;
head_axis_to_back    = 10;   // keep payload close to tilt axis
head_side_arm_z      = 70;
head_side_arm_w      = 18;
head_side_arm_t      = 6;

// Generic 7 inch display/backplate hole pattern. Measure your exact panel and edit.
display_hole_x       = 150;
display_hole_z       = 55;
display_mount_hole_d = m3_clear;

// Camera Module v3 adjustable bracket pattern.
cam_plate_x          = 34;
cam_plate_z          = 30;
cam_plate_t          = 3;
cam_hole_x           = 21;
cam_hole_z           = 12.5;
cam_offset_z         = 55;  // camera plate above top display crossbar

// -----------------------------------------------------------------------------
// COUPLER PARAMETERS
// -----------------------------------------------------------------------------
coupler_od         = 14;
coupler_len        = 17;
coupler_bore_depth = 11;
coupler_split_w    = 1.2;
coupler_set_z      = 7;

// -----------------------------------------------------------------------------
// MOTION LIMIT VISUALIZATION ONLY
// -----------------------------------------------------------------------------
pan_angle_demo  = 0;   // -90..+90
tilt_angle_demo = 0;   // -25..+35

// -----------------------------------------------------------------------------
// HELPERS
// -----------------------------------------------------------------------------

module rounded_box(size=[10,10,10], r=1.5, center=false) {
    // 2D offset + linear extrusion gives clean vertical radii and printable base.
    sx=size[0]; sy=size[1]; sz=size[2];
    translate(center ? [-sx/2,-sy/2,-sz/2] : [0,0,0])
        linear_extrude(height=sz)
            offset(r=r)
                square([max(0.1,sx-2*r), max(0.1,sy-2*r)], center=false);
}

module tri_gusset(length=15, height=15, thickness=5) {
    // Right triangle extruded in Y. All slopes <=45 deg when length >= height.
    rotate([90,0,0])
        linear_extrude(height=thickness, center=true)
            polygon(points=[[0,0],[length,0],[0,height]]);
}

module d_shaft_negative(len=12, extra=0.0) {
    // Double-flat bore: 5 mm nominal OD, 3 mm nominal across flats.
    // Intersection preserves curved sides while clipping top/bottom to flat distance.
    intersection() {
        cylinder(d=motor_shaft_d + 2*clearance + extra, h=len, center=false);
        translate([-(motor_shaft_d+2)/2,
                   -(motor_shaft_flat + 2*clearance + extra)/2,
                   -0.1])
            cube([motor_shaft_d+2,
                  motor_shaft_flat + 2*clearance + extra,
                  len+0.2], center=false);
    }
}

module insert_hole_z(depth=m3_insert_depth, through=0) {
    cylinder(d=m3_insert_od, h=depth+0.2);
    if (through > 0)
        cylinder(d=m3_clear, h=through+0.2);
}

module motor_flange_holes_z(h=20, d=m3_clear) {
    for (x=[-motor_flange_cc/2, motor_flange_cc/2])
        translate([x,0,-0.1]) cylinder(d=d, h=h+0.2);
}

module motor_flange_holes_x(depth=20, d=m3_clear) {
    // Axis along X, flange-hole centers displaced along Y.
    for (y=[-motor_flange_cc/2, motor_flange_cc/2])
        translate([-depth/2, y, 0])
            rotate([0,90,0]) cylinder(d=d, h=depth, center=false);
}

module motor_body_preview(axis="z") {
    color([0.72,0.72,0.72,0.75]) {
        if (axis=="z") {
            cylinder(d=motor_body_d, h=motor_body_depth);
            translate([0,0,motor_body_depth])
                cylinder(d=motor_shaft_d, h=motor_shaft_len);
        } else {
            rotate([0,90,0]) cylinder(d=motor_body_d, h=motor_body_depth);
            translate([motor_body_depth,0,0])
                rotate([0,90,0]) cylinder(d=motor_shaft_d, h=motor_shaft_len);
        }
    }
}

// -----------------------------------------------------------------------------
// 1. BASE MOUNT
// -----------------------------------------------------------------------------
module base_mount() {
    difference() {
        union() {
            // Main chassis plate
            translate([-base_x/2,-base_y/2,0])
                rounded_box([base_x,base_y,base_plate_t], r=2.0);

            // Pan motor protective housing / centering tower
            translate([0,0,base_plate_t])
                cylinder(d=base_housing_od, h=base_housing_h);

            // 45 degree reinforcing cones around housing base
            translate([0,0,base_plate_t-0.01])
                cylinder(d1=base_housing_od+10, d2=base_housing_od,
                         h=5.0);
        }

        // Motor body cavity; motor enters from underside and shaft exits upward.
        translate([0,0,-0.1])
            cylinder(d=motor_body_d + motor_body_clear,
                     h=base_plate_t + base_housing_h + 0.2);

        // 28BYJ flange screw slots/holes through base and tower.
        motor_flange_holes_z(base_plate_t + base_housing_h + 1,
                             max(motor_flange_hole,m3_clear));

        // Four chassis mounting holes with top counterbores.
        for (x=[-chassis_hole_x/2, chassis_hole_x/2],
             y=[-chassis_hole_y/2, chassis_hole_y/2]) {
            translate([x,y,-0.1])
                cylinder(d=m3_clear, h=base_plate_t+0.2);
            translate([x,y,base_plate_t-2.2])
                cylinder(d=m3_head_d, h=2.4);
        }

        // Cable exit slot toward rear (+Y), with sloped/large printable opening.
        translate([-6, 0, base_plate_t+4])
            cube([12,base_y/2+2,10]);
    }
}

// -----------------------------------------------------------------------------
// 2. PAN TURNTABLE / YOKE
// -----------------------------------------------------------------------------
module pan_yoke() {
    side_x = yoke_inner_x/2 + yoke_plate_t/2;

    difference() {
        union() {
            // Turntable
            cylinder(d=turntable_d, h=turntable_t);

            // Integrated shaft hub below/inside table
            cylinder(d=turntable_hub_od, h=turntable_t+turntable_hub_h);

            // Left and right yoke cheeks
            for (sx=[-1,1]) {
                translate([sx*side_x - yoke_plate_t/2,
                           -yoke_plate_y/2,
                           turntable_t])
                    rounded_box([yoke_plate_t,yoke_plate_y,yoke_height], r=1.2);

                // Front and rear 45-degree gussets at each cheek
                for (sy=[-1,1])
                    translate([sx*(side_x-yoke_plate_t/2),
                               sy*(yoke_plate_y/2-gusset_t/2),
                               turntable_t])
                        rotate([0, sx<0 ? 0 : 180, 0])
                            tri_gusset(gusset_len,gusset_len,gusset_t);
            }

            // Opposite-side pivot boss on RIGHT cheek outer face.
            translate([side_x + yoke_plate_t/2,
                       0,
                       turntable_t + tilt_axis_z])
                rotate([0,90,0])
                    cylinder(d=pivot_boss_od, h=5, center=false);
        }

        // D-shaft socket from underside of turntable.
        translate([0,0,-0.1])
            d_shaft_negative(coupler_bore_depth+0.2);

        // Radial M3 heat-set insert pocket for PAN hub set screw.
        translate([turntable_hub_od/2-0.1,0,coupler_set_z])
            rotate([0,90,0])
                cylinder(d=m3_insert_od, h=m3_insert_depth+0.2, center=false);
        translate([motor_shaft_d/2,0,coupler_set_z])
            rotate([0,90,0])
                cylinder(d=m3_tap, h=turntable_hub_od, center=false);

        // LEFT cheek: tilt motor body relief and flange holes.
        // Motor shaft axis is X, centered at tilt axis.
        translate([-side_x-yoke_plate_t/2-0.1,0,turntable_t+tilt_axis_z])
            rotate([0,90,0])
                cylinder(d=tilt_motor_body_relief,
                         h=yoke_plate_t+0.2,
                         center=false);

        // LEFT cheek motor flange holes: displaced in Y about shaft center.
        for (yy=[-motor_flange_cc/2, motor_flange_cc/2])
            translate([-side_x-yoke_plate_t/2-0.1,
                       yy,
                       turntable_t+tilt_axis_z])
                rotate([0,90,0])
                    cylinder(d=max(motor_flange_hole,m3_clear),
                             h=yoke_plate_t+0.2);

        // RIGHT cheek pivot through-hole.
        translate([side_x-yoke_plate_t/2-0.1,
                   0,
                   turntable_t+tilt_axis_z])
            rotate([0,90,0])
                cylinder(d=pivot_clear_d,
                         h=yoke_plate_t+5.4);

        // Cable pass-through in turntable.
        translate([0,18,-0.1]) cylinder(d=8, h=turntable_t+0.2);
    }
}

// -----------------------------------------------------------------------------
// 3. TILT HEAD BRACKET
// -----------------------------------------------------------------------------
module tilt_head_bracket() {
    // Axis along X. Bracket's nominal tilt axis is X=world horizontal.
    // Model is authored around axis center at [0,0,0].

    left_axis_x  = -yoke_inner_x/2;
    right_axis_x =  yoke_inner_x/2;

    difference() {
        union() {
            // Main display mounting rail, placed close behind tilt axis.
            translate([-head_crossbar_x/2,
                       head_axis_to_back,
                       -head_crossbar_z/2])
                rounded_box([head_crossbar_x,head_crossbar_t,head_crossbar_z], r=1.2);

            // Vertical display rails left/right for 4-hole mounting pattern.
            for (sx=[-1,1])
                translate([sx*display_hole_x/2-head_side_arm_w/2,
                           head_axis_to_back,
                           -head_side_arm_z/2])
                    rounded_box([head_side_arm_w,head_side_arm_t,head_side_arm_z], r=1.2);

            // LEFT motor-shaft hub, inward of yoke plate.
            translate([left_axis_x,0,0])
                rotate([0,90,0])
                    cylinder(d=coupler_od, h=16, center=true);

            // RIGHT pivot boss.
            translate([right_axis_x,0,0])
                rotate([0,90,0])
                    cylinder(d=pivot_boss_od, h=14, center=true);

            // Arms from tilt axis to display rail, with triangular form.
            for (sx=[-1,1])
                hull() {
                    translate([sx*(yoke_inner_x/2-6),0,0])
                        rotate([0,90,0]) cylinder(d=14,h=8,center=true);
                    translate([sx*(yoke_inner_x/2-6),
                               head_axis_to_back+head_crossbar_t/2,
                               0])
                        cube([8,head_crossbar_t,18], center=true);
                }

            // Camera plate above center, connected by two 45 degree ribs.
            translate([-cam_plate_x/2,
                       head_axis_to_back,
                       cam_offset_z])
                rounded_box([cam_plate_x,cam_plate_t,cam_plate_z], r=1.0);

            for (sx=[-1,1])
                hull() {
                    translate([sx*10,
                               head_axis_to_back+head_crossbar_t/2,
                               head_crossbar_z/2-2])
                        cube([5,head_crossbar_t,4], center=true);
                    translate([sx*(cam_plate_x/2-5),
                               head_axis_to_back+cam_plate_t/2,
                               cam_offset_z+2])
                        cube([5,cam_plate_t,4], center=true);
                }
        }

        // LEFT D-shaft bore. Hole axis along X.
        translate([left_axis_x-9,0,0])
            rotate([0,90,0])
                d_shaft_negative(18.2);

        // LEFT radial heat-set pocket / set-screw passage.
        translate([left_axis_x, coupler_od/2-0.1,0])
            rotate([-90,0,0])
                cylinder(d=m3_insert_od,h=m3_insert_depth+0.2);
        translate([left_axis_x, motor_shaft_d/2,0])
            rotate([-90,0,0])
                cylinder(d=m3_tap,h=coupler_od);

        // RIGHT support pivot clearance through boss.
        translate([right_axis_x-8,0,0])
            rotate([0,90,0])
                cylinder(d=pivot_clear_d,h=16.2);

        // Display mounting holes, 4-hole rectangle.
        for (sx=[-1,1], sz=[-1,1])
            translate([sx*display_hole_x/2,
                       head_axis_to_back-0.1,
                       sz*display_hole_z/2])
                rotate([-90,0,0])
                    cylinder(d=display_mount_hole_d,
                             h=head_side_arm_t+0.2);

        // Camera Module v3 hole pattern.
        for (sx=[-1,1], sz=[-1,1])
            translate([sx*cam_hole_x/2,
                       head_axis_to_back-0.1,
                       cam_offset_z + cam_plate_z/2 + sz*cam_hole_z/2 - cam_plate_z/2])
                rotate([-90,0,0])
                    cylinder(d=cam_screw_d,h=cam_plate_t+0.2);

        // Weight-reduction windows in display crossbar.
        for (sx=[-1,1])
            translate([sx*55-head_crossbar_z/4,
                       head_axis_to_back-0.1,
                       -head_crossbar_z/4])
                cube([head_crossbar_z/2,
                      head_crossbar_t+0.2,
                      head_crossbar_z/2]);
    }
}

// -----------------------------------------------------------------------------
// 4. MOTOR SHAFT COUPLER
// -----------------------------------------------------------------------------
module shaft_coupler() {
    difference() {
        union() {
            cylinder(d=coupler_od,h=coupler_len);

            // Set-screw boss gives enough plastic around heat-set pocket.
            translate([coupler_od/2-1.0,0,coupler_set_z])
                rotate([0,90,0])
                    cylinder(d=9,h=4,center=false);
        }

        // Double-flat shaft bore from bottom.
        translate([0,0,-0.1])
            d_shaft_negative(coupler_bore_depth+0.2);

        // Axial split: allows slight clamping compliance.
        translate([-coupler_split_w/2,
                   -coupler_od/2-1,
                   -0.1])
            cube([coupler_split_w,
                  coupler_od/2+1.5,
                  coupler_len+0.2]);

        // Heat-set pocket from outer radial face, followed by M3 pilot to shaft.
        translate([coupler_od/2-0.1,0,coupler_set_z])
            rotate([0,90,0])
                cylinder(d=m3_insert_od,h=m3_insert_depth+0.2);
        translate([motor_shaft_d/2,0,coupler_set_z])
            rotate([0,90,0])
                cylinder(d=m3_tap,h=coupler_od);
    }
}

// -----------------------------------------------------------------------------
// ASSEMBLY PREVIEW
// -----------------------------------------------------------------------------
module assembly() {
    // Base
    color([0.80,0.82,0.86]) base_mount();

    // Pan yoke rotates around Z at top of base housing.
    z_yoke = base_plate_t + base_housing_h + 0.6;
    translate([0,0,z_yoke])
        rotate([0,0,pan_angle_demo]) {
            color([0.95,0.55,0.20]) pan_yoke();

            // Tilt bracket around X-axis.
            translate([0,0,turntable_t+tilt_axis_z])
                rotate([tilt_angle_demo,0,0])
                    color([0.20,0.55,0.90]) tilt_head_bracket();

            // Tilt motor preview on left side.
            side_x = yoke_inner_x/2 + yoke_plate_t/2;
            translate([-side_x-yoke_plate_t/2-motor_body_depth,
                       0,
                       turntable_t+tilt_axis_z])
                motor_body_preview("x");
        }

    // Pan motor preview, approximate insertion from underside.
    translate([0,0,-motor_body_depth+base_plate_t])
        motor_body_preview("z");
}

// -----------------------------------------------------------------------------
// PART SELECTOR
// -----------------------------------------------------------------------------
if (PART == "base") {
    base_mount();
} else if (PART == "yoke") {
    pan_yoke();
} else if (PART == "head") {
    // Rotate for a generally support-free print orientation: display rail on bed.
    rotate([90,0,0]) tilt_head_bracket();
} else if (PART == "coupler") {
    shaft_coupler();
} else if (PART == "coupler_pair") {
    translate([-10,0,0]) shaft_coupler();
    translate([ 10,0,0]) shaft_coupler();
} else {
    assembly();
}
