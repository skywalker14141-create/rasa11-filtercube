/*
  Secteur d'entraînement pour banc RASA 11, montage EST. Unités : mm.
  Usage autonome : choisir vue_entrainement, F6, exporter en STL.
  Vue "ensemble" montre le volume du HS-65MG et la tringlerie articulée.
  Pour assembler le banc, utiliser quatre secteurs tournés de 90 degrés.

  Hitec 32065S HS-65MG, orientation axe de sortie suivant +Y.
  Verifier la cote du plan d'appui des oreilles du servo sur la piece recue
  avant d'imprimer les quatre supports. Support nominal : Y14.3.
  Entraxes des oreilles nominal 27 ; fentes reglables de +/-1 mm.
  Un palonnier unilateral 25T Ø5 stock, perçage Ø1.7 sur rayon 8.5.
  Tronçonner le palonnier devant l'axe si sa forme dépasse l'enveloppe.
  Employer la vis axiale du servo Hitec.

  Axe de volet acier Ø2.5 × 62 mm (Y−24,5..+37,5), en rotation dans ses paliers.
  Tourner l'extrémité servo/came à Ø2.0 entre Y22.7 et Y37.5. Laisser au
  palier la portée Ø2.5. Faire un méplat de 0.25 mm au bossage mobile
  Y12.5 et de 0.20 mm sous la vis pointeau du levier côté Ø2.0.
  Indexer à 0° avant le serrage. Vis sans tête M2 courte côté bossage
  mobile et M1.6 courte côté levier, à affleurer. Contrôler le glissement.

  Assemblage des bielles : 2 vis M1.6 à épaulement ou axes Ø1.6 avec
  retenues, rondelles minces pour garder ~0.3 de jeu axial. Ni jeu sensible
  ni serrage en cisaillement sur le filetage. Mettre la bielle à Y26.0
  et le milieu des palonniers à Y24.3.

  Support : 2 x M2.5 bas (ancrages x=50.2, y=+/-7.5), 2 x M2 pour servo.
  Poche fraisée sous le socle pour les têtes si l'essai requiert z=0 plat.
  Les positions verticales de vis vérifient le volume nominal, contrôler
  la vraie tête de fixation et la sortie des fils avec le calibre Ø114.
*/

/* [Modes et export] */
vue_entrainement = "ensemble"; // [ensemble,support_servo,support_servo_couronne,couronne_mobile,biellette,levier_volet,porte_servo_factice]
angle_entrainement = 0; // [0:0.5:102]

function drive_hinge() = [28, 58.6];
function drive_servo_axis() = [46.3, 47.5];
function drive_rocker_length() = 4.5;
function drive_horn_length() = 8.5;
function drive_link_length() = 23;
function drive_anchor_points() = [[50.2, -7.5], [50.2, 7.5]];
function _drv_ears() = [28.3, 55.3];
function _drv_joint_y() = 24.3;
function _drv_rod_y() = 26;
function _drv_polar(l, a) = [l*cos(a), l*sin(a)];
function drive_rocker_tip(theta) = drive_hinge() + _drv_polar(drive_rocker_length(), 185 + theta);
function drive_horn_tip(theta) =
    let(axis = drive_servo_axis(),
        delta = drive_rocker_tip(theta) - axis,
        dist = norm(delta),
        direction = delta / dist,
        arm = drive_horn_length(),
        rod = drive_link_length(),
        projection = (arm*arm + dist*dist - rod*rod) / (2*dist),
        normal = [-direction[1], direction[0]])
    assert(dist > abs(arm-rod) && dist < arm+rod, "La biellette ne ferme pas.")
    axis + direction*projection + normal*sqrt(arm*arm-projection*projection);

function _drv_xz(p, y) = [p[0], y, p[1]];

module _drv_cylinder_y(diam, long) {
    rotate([90, 0, 0]) cylinder(d=diam, h=long, center=true, $fn=32);
}

module _drv_strip_xz(p, q, dp, dq, y, t) {
    hull() {
        translate(_drv_xz(p, y)) _drv_cylinder_y(dp, t);
        translate(_drv_xz(q, y)) _drv_cylinder_y(dq, t);
    }
}

module _drv_slot_y(p, center_y, diam, travel, h) {
    hull()
        for (dz = [-travel/2, travel/2])
            translate(_drv_xz([p[0], p[1]+dz], center_y)) _drv_cylinder_y(diam, h);
}

// Use inside a difference for the lower plate. Replicate for all 4 sectors.
module drive_socle_holes() {
    for (p = drive_anchor_points()) {
        translate([p[0], p[1], -0.02]) cylinder(d=2.8, h=8.05, $fn=28);
        translate([p[0], p[1], -0.02]) cylinder(d=4.8, h=1.65, $fn=36);
    }
}

// Mechanical motor carrier attached to the four shimmed posts. Its
// 90 mm aperture misses the first 6.8 mm of nominal leaflet sweep.
module drive_carrier_ring(z_bottom=4.3, height=2.5) {
    difference() {
        translate([0,0,z_bottom])
            difference() {
                cylinder(d=110,h=height,$fn=120);
                translate([0,0,-0.05]) cylinder(d=90,h=height+0.1,$fn=120);
            }
        for (i=[0:3]) rotate([0,0,i*90]) {
            translate([0,0,z_bottom]) drive_socle_holes();
            translate([35,35,z_bottom-0.05]) cylinder(d=3.3,h=height+0.1,$fn=32);
        }
    }
}

module drive_motor_body(clearance=0) {
    // Lower longitudinal offset from 32.4/21.9/10.5 side view, approx.
    translate([40.5-clearance, 0.8-clearance, 30-clearance])
        cube([11.6+2*clearance, 17+2*clearance, 23.6+2*clearance]);
}

module drive_motor() {
    difference() {
        union() {
            drive_motor_body();
            translate([43.3, 14.3, 25.6]) cube([6, 2, 32.4]);
            translate(_drv_xz(drive_servo_axis(), 19.5)) _drv_cylinder_y(8.7, 3.4);
            translate(_drv_xz(drive_servo_axis(), 22.8)) _drv_cylinder_y(5, 3.6);
        }
        for (z = _drv_ears())
            translate([46.3, 15.3, z]) _drv_cylinder_y(2, 2.2);
    }
}

module drive_motor_mount(z_foot=4) {
    assert(z_foot <= 10, "Revoir le renfort bas du support servo.");
    difference() {
        union() {
            hull()
                for (p = drive_anchor_points())
                    translate([p[0], p[1], z_foot]) cylinder(d=7, h=4.1, $fn=36);
            translate([52.35, -7, z_foot+2]) cube([2.15, 14, 54.8-z_foot]);
            for (p = drive_anchor_points())
                hull() {
                    translate([p[0]-1.7, p[1]-1.7, z_foot+3.8]) cube([3.4, 3.4, 1]);
                    translate([52.35, p[1]-1.7, 17]) cube([2.15, 3.4, 1]);
                }
            for (z = _drv_ears())
                hull() {
                    translate([52.35, 4.5, z-2.7]) cube([2.15, 2.5, 5.4]);
                    translate([46.3, 13.05, z]) _drv_cylinder_y(6.7, 2.5);
                }
        }
        drive_motor_body(0.20);
        for (p = drive_anchor_points())
            translate([p[0], p[1], z_foot-0.1]) cylinder(d=2.8, h=4.3, $fn=32);
        for (z = _drv_ears())
            _drv_slot_y([46.3,z], 13.05, 2.15, 2, 2.75);
    }
}

module drive_link_part() {
    span = drive_link_length();
    difference() {
        hull()
            for (x = [0, span]) translate([x, 0, 0]) cylinder(d=3.4,h=1.6,$fn=36);
        for (x = [0, span]) translate([x, 0, -0.05]) cylinder(d=1.75,h=1.7,$fn=32);
    }
}

module drive_rocker_part() {
    span = drive_rocker_length();
    difference() {
        union() {
            hull() {
                cylinder(d=3, h=1.6, $fn=40);
                translate([span, 0, 0]) cylinder(d=3.4,h=1.6,$fn=36);
            }
            cylinder(d=3, h=2.3, $fn=40);
            linear_extrude(2.3)
                polygon(concat([[0,0]], [for(a=[-4:2:56]) _drv_polar(3.2,a)]));
        }
        translate([0, 0, -0.05]) cylinder(d=2.06,h=2.4,$fn=40);
        translate([span, 0, -0.05]) cylinder(d=1.75,h=1.7,$fn=32);
        rotate([0,0,30]) translate([0.85, 0, 1.15])
            rotate([0,90,0]) cylinder(d=1.32,h=2.45,$fn=28);
    }
}

// Place on the original wing prior to its transformation. Subtract this
// pilot where leaf coordinates use z=0 at the mid-thickness of the disk.
module drive_leaf_lock_hole() {
    translate([29.17, 12.5, 2.8]) rotate([0,90,0])
        cylinder(d=1.63, h=1.98, $fn=28);
}

module drive_rocker_in_place(theta) {
    translate(_drv_xz(drive_hinge(), _drv_joint_y()+0.8))
        rotate([0,-(185+theta),0])
            rotate([90,0,0]) drive_rocker_part();
}

module drive_horn_in_place(theta) {
    axis = drive_servo_axis();
    pin = drive_horn_tip(theta);
    difference() {
        _drv_strip_xz(axis, pin, 6.2, 3.4, _drv_joint_y(), 1.6);
        translate(_drv_xz(pin, _drv_joint_y())) _drv_cylinder_y(1.75, 1.8);
    }
}

module drive_link_in_place(theta) {
    from = drive_rocker_tip(theta);
    vector = drive_horn_tip(theta) - from;
    translate(_drv_xz(from, _drv_rod_y()+0.8))
        rotate([0,-atan2(vector[1],vector[0]),0])
            rotate([90,0,0]) drive_link_part();
}

module drive_joint_fasteners(theta) {
    for (pin = [drive_rocker_tip(theta), drive_horn_tip(theta)])
        translate(_drv_xz(pin,25.15)) {
            _drv_cylinder_y(1.6,4.2);
            translate([0,2.18,0]) _drv_cylinder_y(2.9,0.65);
            translate([0,-2.18,0]) _drv_cylinder_y(2.9,0.65);
        }
}

// Subtract from the upper camera plate in each sector. This rectangle
// covers the link and hub at the level where the ZWO bridge crosses them.
module drive_camera_relief() {
    translate([21.5,22.2,57.4]) cube([10.3,5.15,3.2]);
}

// Upper positive-side bearing support, east quadrant. Bench geometry
// above Z60.1 must be relieved against the measured camera profile.
module drive_half_palier() {
    difference() {
        union() {
            hull() {
                translate([28,19.5,58.6]) _drv_cylinder_y(7,6);
                translate([34,16.5,55]) cube([4,6,5]);
            }
            hull() {
                translate([34,16.5,55]) cube([4,6,5]);
                translate([35,35,54.6]) cylinder(d=8,h=8,$fn=48);
            }
        }
        translate([28,19.5,58.6]) _drv_cylinder_y(2.8,6.12);
        translate([35,35,54.58]) cylinder(d=3.3,h=8.05,$fn=36);
    }
}

module drive_fixed(z_foot=4) {
    color("DarkSlateGray") drive_motor_mount(z_foot);
    color("DarkGoldenrod") drive_motor();
}

module drive_moving(theta=0) {
    color("DimGray") drive_rocker_in_place(theta);
    color("DimGray") drive_horn_in_place(theta);
    color("Gainsboro") drive_link_in_place(theta);
    color("Silver") drive_joint_fasteners(theta);
}

module drive_assembly(theta=0,z_foot=4) {
    drive_fixed(z_foot);
    drive_moving(theta);
}

if (vue_entrainement == "ensemble") drive_assembly(angle_entrainement);
if (vue_entrainement == "support_servo") translate([-46.3, 0, -4]) drive_motor_mount();
if (vue_entrainement == "support_servo_couronne")
    translate([-46.3,0,-6.8]) drive_motor_mount(6.8);
if (vue_entrainement == "couronne_mobile") drive_carrier_ring(0);
if (vue_entrainement == "biellette") drive_link_part();
if (vue_entrainement == "levier_volet") drive_rocker_part();
if (vue_entrainement == "porte_servo_factice") rotate([90,0,0]) translate([-46.3,-0.8,-47.5]) drive_motor();
