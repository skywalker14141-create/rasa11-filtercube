/*
  RASA 11 V2 / ASI6200MM Pro. Banc motorisé à quatre volets.
  Garder les quatre bibliothèques SCAD dans le même dossier.
  F5 pour manipuler la vue. Choisir la pièce, F6, puis exporter STL.
  Les fichiers imprimés sont des gabarits de banc pour disques factices.
  Les faces de la cellule et de la caméra doivent être relevées avant usinage.
*/

use <Prototype-RASA11.scad>
use <Entrainement-RASA11.scad>
use <Butees-RASA11.scad>
use <Camera-RASA11.scad>

/* [Vue et pièces] */
modele = "ensemble"; // [ensemble,secteur,socle_banc,couronne,support_servo,support_hall,palier_arriere,bride_releve,levier,biellette,came,bouchon,volet,faux_filtre,volet_plein,capot,interferences,encombrement]
volet_actif = 0; // [0:3]
angle_volet = 0; // [0:0.5:102]
voir_capot = false;
voir_camera_factice = true;
voir_servos = true;
voir_fins_course = true;

/* [Empreinte caméra] */
// Ne renseigner qu'après mesure des XY de la caméra nue.
empreinte_camera = [];
orientation_cam = 0;

/* [Cales métalliques] */
moyenne = 0.30; // [0.20:0.01:0.45]
delta_x = 0; // [-0.06:0.01:0.06]
delta_y = 0; // [-0.06:0.01:0.06]

/* [Hidden] */
$fn = 72;
decalage_mecanisme = 1.8;
z_couronne = 4.3;
hauteur_couronne = 2.5;
z_sur_couronne = z_couronne + hauteur_couronne;
z_pied_local = z_sur_couronne + decalage_mecanisme;
z_camera = 60.3;
angle_parc_v2 = 102;

module quatre_secteurs() {
    for (n=[0:3]) rotate([0,0,90*n]) children();
}

module repere_mecanisme() {
    translate([0,0,-decalage_mecanisme]) children();
}

module socle_banc() {
    difference() {
        cylinder(d=110,h=4);
        translate([0,0,-0.05]) cylinder(d=88,h=4.1);
        quatre_secteurs() translate([35,35,-0.05])
            cylinder(d=3.3,h=4.1);
    }
}

module couronne_motorisation() {
    difference() {
        drive_carrier_ring(z_couronne,hauteur_couronne);
        translate([0,0,z_couronne-0.05]) cylinder(d=94,h=hauteur_couronne+0.1);
    }
}

module volet_motorise(plein=false) {
    difference() {
        bras(plein);
        drive_leaf_lock_hole();
    }
}

module axe_tourne() {
    // Axe continu Ø2,5, épaulement Ø2 vers +Y. Le méplat est fait à l'atelier.
    translate([28,-24.5,58.6])
        rotate([-90,0,0]) cylinder(d=2.5,h=47.2);
    translate([28,22.69,58.6])
        rotate([-90,0,0]) cylinder(d=2,h=14.81);
}

module bascule_locale(theta) {
    translate([28,0,58.6])
        rotate([0,-theta,0]) translate([-28,0,-2.8]) children();
}

module pivot_coin() {
    difference() {
        union() {
            drive_half_palier();
            rotate([0,0,90]) limits_negative_bearing();
        }
        // Araser sous le plan de montage ZWO, même avec la face factice.
        translate([0,0,61.55]) cylinder(d=114,h=6);
    }
}

module limites_et_levier() {
    quatre_secteurs() {
        limits_bearing_clearance();
        drive_camera_relief();
    }
}

module bride_arriere() {
    difference() {
        union() {
            bride_camera(empreinte_camera,orientation_cam,poches=false);
            repere_mecanisme() quatre_secteurs() pivot_coin();
        }
        repere_mecanisme() limites_et_levier();
        quatre_secteurs() {
            translate([35,35,52]) cylinder(d=3.3,h=10);
            // Poches étroites au-dessus des bossages mobiles, avec un
            // pont de matière côté extérieur de la portée de caméra.
            intersection() {
                for (p=[-12,12])
                    translate([28,p,58.6-decalage_mecanisme])
                        rotate([90,0,0]) cylinder(d=6.7,h=7.6,center=true);
                translate([22,-20,58.6]) cube([15,40,4]);
            }
            // Garder les deux portées coaxiales après l'union des nervures.
            for (p=[-19.5,19.5])
                translate([28,p,58.6-decalage_mecanisme])
                    rotate([90,0,0]) cylinder(d=2.78,h=6.1,center=true);
        }
    }
}

module capot_banc() {
    difference() {
        translate([0,0,4]) cylinder(d=113.5,h=54.5,$fn=144);
        translate([0,0,3.98]) cylinder(d=111.6,h=54.55,$fn=144);
    }
}

module position_locale(index, theta) {
    rotate([0,0,90*index]) repere_mecanisme() {
        color("SteelBlue") bascule_locale(theta) volet_motorise();
        color("Orange",0.75) bascule_locale(theta)
            translate([0,0,0.30]) disque_essai();
        color("Silver") axe_tourne();
        drive_moving(theta);
        limits_moving(theta,voir_fins_course);
    }
}

module station_fixe(index) {
    rotate([0,0,90*index]) repere_mecanisme() {
        color("DarkSlateGray") drive_motor_mount(z_pied_local);
        if (voir_servos) color("DarkGoldenrod") drive_motor();
        limits_fixed(voir_fins_course,z_pied_local);
    }
}

module cage(nombre=4, avec_bride=true) {
    color("DarkSlateGray") couronne_motorisation();
    for (i=[0:nombre-1]) {
        station_fixe(i);
        position_locale(i, i==volet_actif || nombre==1 ? angle_volet : angle_parc_v2);
    }
    if (avec_bride) color("Silver",0.72) bride_arriere();
}

module ensemble(nombre=4) {
    color("DimGray") socle_banc();
    color("Gold") cales_camera(moyenne,delta_x,delta_y);
    camera_pose(moyenne,delta_x,delta_y) {
        cage(nombre);
        if (voir_camera_factice)
            %translate([0,0,z_camera]) cylinder(d=90,h=26);
    }
    if (voir_capot) %capot_banc();
}

module mobile(i,theta) {
    rotate([0,0,90*i]) repere_mecanisme() {
        bascule_locale(theta) volet_motorise(true);
        drive_moving(theta);
        limits_moving(theta,false);
    }
}

module fixes_sans_contacts() {
    couronne_motorisation();
    bride_arriere();
    quatre_secteurs() repere_mecanisme() {
        drive_motor_mount(z_pied_local);
        drive_motor();
        limits_fixed(false,z_pied_local);
    }
    translate([0,0,z_camera]) cylinder(d=90,h=12);
}

module interferences() {
    intersection() {
        camera_pose(moyenne,delta_x,delta_y) mobile(volet_actif,angle_volet);
        union() {
            socle_banc();
            camera_pose(moyenne,delta_x,delta_y) union() {
                fixes_sans_contacts();
                for(i=[0:3]) if(i!=volet_actif) mobile(i,angle_parc_v2);
            }
        }
    }
}

module hors_diametre() {
    difference() {
        union() {
            socle_banc();
            capot_banc();
            camera_pose(moyenne,delta_x,delta_y) cage();
        }
        translate([0,0,-5]) cylinder(d=114,h=85,$fn=180);
    }
}

if (modele=="ensemble") ensemble();
if (modele=="secteur") ensemble(1);
if (modele=="socle_banc") socle_banc();
if (modele=="couronne") translate([0,0,-z_couronne]) couronne_motorisation();
if (modele=="support_servo") translate([-46.3,0,-z_pied_local])
    drive_motor_mount(z_pied_local);
if (modele=="support_hall") translate([-35,-35,-z_pied_local])
    limits_support(z_pied_local);
if (modele=="palier_arriere")
    translate([0,0,z_camera]) rotate([180,0,0]) bride_arriere();
if (modele=="bride_releve") empreinte_zwo(empreinte_camera,orientation_cam);
if (modele=="levier") drive_rocker_part();
if (modele=="biellette") drive_link_part();
if (modele=="came") translate([0,0,4.7]) rotate([90,0,0]) limits_cam();
if (modele=="bouchon") limits_magnet_cap();
if (modele=="volet") translate([0,0,1.8]) volet_motorise();
if (modele=="faux_filtre") translate([0,0,1.5]) disque_essai();
if (modele=="volet_plein") translate([0,0,1.8]) volet_motorise(true);
if (modele=="capot") translate([0,0,-4]) capot_banc();
if (modele=="interferences") interferences();
if (modele=="encombrement") hors_diametre();
