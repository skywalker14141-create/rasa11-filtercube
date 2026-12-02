/*
  Fins de course d'un volet. Repliquer par rotation de 90 degres autour de Z.
  Coordonnees d'assemblage en mm. Volet Est, mecanisme du cote Y positif,
  au-dela de la tringlerie servo. Came Hall Y=32, came d'indexage Y=35,5.
  Exports : support_fins (remplace une entretoise diagonale), came_fins,
  bouchon_aimant. Ne pas utiliser les pieces imprimees comme liaison porteuse.

  Quincaillerie par volet : 1 aimant axial NdFeB D3 x 1, 2 DRV5033AJQLPG
  (TO-92 LPG, face marquee vers l'aimant), 2 vis M2 x 5 sans tete a bout
  plat avec frein mecanique, 1 poussoir a bille GN 615.3-M3-KN, 1 axe acier
  D2,5 avec bout D2,0 meplat +X (a prolonger jusque Y=37,5), fils fins
  et gainage. Le support necessite
  un alesage pilote taraude M2 et un alesage pilote taraude M3. Les filetages
  critiques passent sur support metallique apres les essais.

  Solidariser la came ET le volet a l'axe, puis limiter son jeu axial.
  Position = contact reel sur la butee. Le Hall ne regle pas l'angle.
  Employer un limiteur de couple/une liaison elastique moteur sur le banc.
  Sans courant verifier que le poussoir maintient les deux positions, sous
  la masse du faux filtre et dans toutes les orientations.
*/

/* [Export des pieces] */
piece = "banc_fins"; // [banc_fins,support_fins,came_fins,bouchon_aimant,palier_fins]
angle_fins = 0; // [0:0.5:102]

/* [Hidden] */
lm_pivot = [28, 58.6];
lm_park = 102;
lm_ref = -141;
lm_radius = 8;
lm_flag_y = -26.4;
lm_flag_h = 1.9;
lm_index_y = -29.9;
lm_index_h = 2.4;
lm_hall_y = -29.62;
lm_stop_y = lm_flag_y;
lm_ball_z = 54.07;
lm_corner_y = -29.4;

module lm_drive_side() {
    translate([0,5.6,0]) mirror([0,1,0]) children();
}

function lm_v(scale, a) = [scale*cos(a), scale*sin(a)];
function lm_add(a, b) = [a[0]+b[0], a[1]+b[1]];
function lm_pt(a) = lm_add(lm_pivot, lm_v(lm_radius, a));
function lm_limit_a(parked) = lm_ref + (parked ? lm_park : 0);
function lm_side(parked) = parked ? 1 : -1;
function lm_along(a, delta) = lm_add(lm_pt(a), lm_v(delta, a+90));
function lm_relief(angle, center) = max(0, 1 - abs(angle-center)/13);
function lm_track(angle) =
    4.65 - 0.29*max(lm_relief(angle, -193), lm_relief(angle, -89));

module lm_cylinder_y(d, h) {
    rotate([90, 0, 0]) cylinder(d=d, h=h, center=true, $fn=48);
}

module lm_at(p, y) {
    translate([p[0], y, p[1]]) children();
}

module lm_xz_cylinder(p, y, a, d, h) {
    lm_at(p, y)
        rotate([0, 90-a, 0]) cylinder(d=d, h=h, center=true, $fn=32);
}

module lm_d_bore() {
    intersection() {
        lm_cylinder_y(2.10, 10);
        translate([-2, -6, -2]) cube([2.75, 12, 4]);
    }
}

module lm_hub() {
    translate([0,-1.6,0])
        union() {
            lm_cylinder_y(3.2, 6);
            rotate([90,0,0])
                linear_extrude(height=6,center=true)
                    polygon(concat([[0,0]],
                        [for(a=[-177:1:-104]) lm_v(3.2,a)]));
        }
}

module lm_flag_body() {
    union() {
        lm_hub();
        hull() {
            lm_cylinder_y(3.2, lm_flag_h);
            lm_at(lm_v(lm_radius,lm_ref), 0)
                lm_cylinder_y(4.5, lm_flag_h);
        }
    }
}

module lm_index_cam() {
    translate([0,lm_index_y-lm_flag_y,0])
        rotate([90,0,0]) linear_extrude(height=lm_index_h,center=true)
            polygon(concat([[0,0]],
                [for(a=[-200:1:-82]) lm_v(lm_track(a),a)]));
}

module limits_cam() {
    difference() {
        union() { lm_flag_body(); lm_index_cam(); }
        lm_d_bore();
        // Insertion par l'arriere du doigt. Voile de 0,35 mm cote Hall.
        lm_at(lm_v(lm_radius,lm_ref), 0.20)
            lm_cylinder_y(3.20, 1.60);
    }
}

module limits_magnet_cap() {
    cylinder(d=3.23, h=0.53, $fn=40);
}

module lm_hall_frame(parked,jeu=0) {
    p = lm_pt(lm_limit_a(parked));
    lm_at(p,-30.60) translate([0,0,-0.15])
        cube([5.9,3.8,4.4]+[2,2,2]*jeu, center=true);
}

module lm_hall_pocket(parked) {
    p = lm_pt(lm_limit_a(parked));
    // Fenetre ouverte cote came. Caler le boitier et reprendre la retenue
    // du fil sur le support avant de valider le capteur sur le banc.
    lm_at(p, -29.35) cube([4.3,2.4,3.55], center=true);
    lm_at(p, -29.4) translate([0,0,-3.0])
        cube([3.5,2.2,4.4], center=true);
}

module lm_hall_sensor(parked) {
    p = lm_pt(lm_limit_a(parked));
    color("DarkSlateGray") lm_at(p, lm_hall_y)
        cube([4.0,1.55,3.15], center=true);
    for (x = [-1.27,0,1.27])
        color("Silver") lm_at(p,lm_hall_y) translate([x,0,-2.8])
            cube([0.46,0.42,2.6],center=true);
}

module lm_stop_boss(parked,jeu=0) {
    a = lm_limit_a(parked);
    s = lm_side(parked);
    lm_xz_cylinder(lm_along(a, s*4.6), lm_stop_y, a+90, 4.25+2*jeu, 3.7+2*jeu);
}

module lm_stop_hole(parked) {
    a = lm_limit_a(parked);
    s = lm_side(parked);
    lm_xz_cylinder(lm_along(a,s*4.6),lm_stop_y,a+90,1.65,7.2);
}

module lm_stop_screw(parked) {
    a = lm_limit_a(parked);
    s = lm_side(parked);
    // Valeur nominale au contact du bossage mobile R2,25.
    color("Silver")
        lm_xz_cylinder(lm_along(a,s*4.75),lm_stop_y,a+90,2,5);
}

module lm_ball_holder(jeu=0) {
    translate([28,lm_index_y,48.9-jeu])
        cylinder(d=5.50+2*jeu,h=4.8+2*jeu,$fn=40);
}

module lm_ball_hole() {
    translate([28,lm_index_y,39])
        cylinder(d=2.50,h=16,$fn=32);
}

module lm_ball_plunger() {
    color("Silver") translate([28,lm_index_y,lm_ball_z-8.4])
        cylinder(d=3,h=8,$fn=40);
    color("Silver") translate([28,lm_index_y,lm_ball_z-0.60])
        sphere(d=1.5,$fn=24);
}

module lm_anchor(jeu=0) {
    translate([35,lm_corner_y,47.5-jeu]) cylinder(d=6.5+2*jeu,h=4+2*jeu,$fn=40);
}

module lm_branch_block(p,y,size,jeu) {
    lm_at(p,y) cube(size+[2,2,2]*jeu,center=true);
}

module lm_fixed_branches(jeu=0) {
    for (parked = [false,true]) {
        hull() {
            lm_anchor(jeu);
            lm_branch_block([34,52.3],-30.8,[2.5,2.5,3],jeu);
        }
        hull() {
            lm_branch_block([34,52.3],-30.8,[2.5,2.5,3],jeu);
            lm_hall_frame(parked,jeu);
        }
        hull() {
            lm_stop_boss(parked,jeu);
            lm_branch_block(lm_along(lm_limit_a(parked),lm_side(parked)*4.6),
                            -30.9,[3.4,2.4,3.4],jeu);
        }
        hull() {
            lm_hall_frame(parked,jeu);
            lm_branch_block(lm_along(lm_limit_a(parked),lm_side(parked)*4.6),
                            -30.9,[3.4,2.4,3.4],jeu);
        }
    }
    hull() { lm_anchor(jeu); lm_ball_holder(jeu); }
}

module lm_cam_sweep_clearance() {
    // Dégagement de fabrication dans les bras fixes derrière le doigt.
    // Les bossages M2 restent des pièces de contact indépendantes.
    hull() {
        lm_at(lm_pivot,lm_flag_y) lm_cylinder_y(3.9,lm_flag_h+0.6);
        for(a=[-1:4:103])
            lm_at(lm_pt(lm_ref+a),lm_flag_y)
                lm_cylinder_y(5.35,lm_flag_h+0.6);
    }
}

module lm_moving_clearance() {
    lm_cam_sweep_clearance();
    lm_at(lm_pivot,lm_flag_y-1.6) lm_cylinder_y(6.9,6.6);
    lm_at(lm_pivot,lm_index_y) lm_cylinder_y(9.8,lm_index_h+0.5);
}

module lm_support_raw(post_from=4) {
    assert(post_from >= 4 && post_from < 46, "Face inferieure de colonne hors plage.");
    difference() {
        union() {
            translate([35,lm_corner_y,post_from]) cylinder(d=8,h=54.6-post_from,$fn=64);
            lm_fixed_branches();
        }
        translate([35,lm_corner_y,post_from-0.05])
            cylinder(d=3.3,h=54.72-post_from,$fn=40);
        for(parked=[false,true]) {
            lm_stop_hole(parked);
            lm_hall_pocket(parked);
        }
        lm_ball_hole();
        lm_moving_clearance();
    }
}

module limits_support(post_from=4) {
    lm_drive_side() lm_support_raw(post_from);
}

module limits_fixed(show_components=true,post_from=4) {
    lm_drive_side() {
        color("LightSlateGray") lm_support_raw(post_from);
        if(show_components) {
            for(parked=[false,true]) {
                lm_hall_sensor(parked);
                lm_stop_screw(parked);
            }
            lm_ball_plunger();
        }
    }
}

module limits_negative_bearing() {
    // Demi-palier Est Y−. Le chemin contourne axialement la came.
    difference() {
        union() {
            hull() {
                lm_at([28,58.6],-19.5) lm_cylinder_y(6.6,5);
                translate([44.5,-19.5,55]) cylinder(d=5,h=5,$fn=32);
            }
            hull() {
                translate([44.5,-19.5,55]) cylinder(d=5,h=5,$fn=32);
                translate([35,-35,54.6]) cylinder(d=8,h=5.4,$fn=48);
            }
        }
        lm_at([28,58.6],-19.5) lm_cylinder_y(2.78,7);
        translate([35,-35,54.55]) cylinder(d=3.3,h=5.5,$fn=32);
    }
}

module limits_bearing_clearance() {
    lm_drive_side() {
        lm_moving_clearance();
        lm_fixed_branches(0.25);
    }
}

module limits_corner_bearing() {
    // Coin nord-est : ce coin partage les axes des volets Est et Nord.
    // Le même modèle tourne ensuite de 0, 90, 180 et 270 degrés.
    difference() {
        mirror([0,1,0]) union() {
            limits_negative_bearing();
            rotate([0,0,-90]) mirror([0,1,0]) limits_negative_bearing();
        }
        limits_bearing_clearance();
        // L'essai manuel conserve ici une gorge supplémentaire pour l'axe
        // moteur voisin. Les détails de l'entraînement sont en fichier séparé.
    }
}

module limits_moving(angle=0,show_components=true) {
    assert(angle>=0 && angle<=lm_park, "Angle de bascule hors course.");
    lm_drive_side()
        translate([lm_pivot[0],lm_flag_y,lm_pivot[1]])
            rotate([0,-angle,0]) {
                color("Crimson") limits_cam();
                if(show_components)
                    color("Gold") lm_at(lm_v(lm_radius,lm_ref),-0.10)
                        lm_cylinder_y(3,1);
            }
}

module limits_assembly(angle=0,show_components=true,post_from=4) {
    limits_fixed(show_components,post_from);
    limits_moving(angle,show_components);
}

if (piece == "banc_fins") limits_assembly(angle_fins);
if (piece == "support_fins") translate([-35,-35,-4]) limits_support();
if (piece == "came_fins") translate([0,0,4.7]) rotate([90,0,0]) limits_cam();
if (piece == "bouchon_aimant") limits_magnet_cap();
if (piece == "palier_fins") translate([-35,-35,-54.6]) limits_corner_bearing();
