/*
  Gabarit de banc pour quatre filtres à bascule, positions espacées de 90°.
  La maquette motorisée avec les capteurs et la bride caméra s'ouvre
  dans Changeur-RASA11-V2.scad. Ce fichier lui fournit les volets.
  Unités : mm. L'axe Z pointe du RASA vers la caméra. Z=0 est le plan
  d'appui du RASA. Z=60,3 indique la face de référence caméra dans la
  configuration 12,5 mm. Le modèle ne représente ni ces fixations réelles,
  ni les fenêtres optiques, ni une transmission motorisée prête à imprimer.

  Choisir `piece`, puis F6 et exporter STL pour :
    porte_filtre  (x4, évaluer d'abord le logement avec un faux filtre)
    faux_filtre   (x4, Ø50 × 3, jeu radial nominal 0,20)
    bras_plein    (x4, équivalent monobloc pour les essais de mouvement)
    socle         (x1, alésage Ø78)
    entretoise    (x4)
    palier_angle  (x4, deux paliers adjacents par angle)
  `banc` et `station` sont des vues d'assemblage. `interferences` montre
  uniquement les volumes d'intersection pour l'angle choisi.
  Pour les essais manuels, utiliser quatre axes lisses Ø2,5 × 49 avec
  retenue aux extrémités, quatre tiges M3 de 70 à 75 mm et huit écrous.
  Caler le faux filtre sur le banc ou imprimer `bras_plein` pour l'essai
  dans toutes les orientations. Retenue d'un vrai verre à concevoir
  après mesure. Aucun bras motorisé, verre ni caméra sur ce gabarit.
*/

/* [Vues et export] */
piece = "banc"; // [banc,station,porte_filtre,faux_filtre,bras_plein,socle,entretoise,palier_angle,interferences]
angle = 0; // [0:0.5:102]
station_active = 0; // [0:3]
montrer_faux_filtres = true;
montrer_volume_servos = false;
montrer_face_camera = false;

/* [Filtres et bascule] */
diametre_filtre = 50;
epaisseur_filtre = 3;
jeu_radial = 0.20;
diametre_utile = 49;
diametre_porte_filtre = 52.6;
epaisseur_porte_filtre = 3.6;
deport_pivot = 28;
z_pivot = 58.6;
z_filtre = 55.8;
angle_parc = 102;
diametre_axe = 2.5;
diametre_alesage_axe = 2.8;

/* [Banc] */
diametre_socle = 110;
ouverture_socle = 78;
epaisseur_socle = 4;
entraxe_diagonal = 35;
diametre_entretoise = 8;
passage_m3 = 3.3;

/* [Hidden] */
$fn = 84;
eps = 0.02;
z_face_camera = 60.3;
rayon_cible = 57;
decalage_axial = z_pivot - z_filtre;
fond_porte_filtre = epaisseur_porte_filtre - epaisseur_filtre;
rayon_poche = (diametre_filtre + 2 * jeu_radial) / 2;
rayon_porte_filtre = diametre_porte_filtre / 2;
diametre_bossage_pivot = 6;
longueur_bossage_mobile = 4.5;
y_bossage_mobile = 12.5;
y_palier = 19.5;
longueur_palier = 6;
rayon_palier = 3.5;
hauteur_bloc_palier = 8;
z_dessous_palier = z_pivot - hauteur_bloc_palier/2;
longueur_entretoise = z_dessous_palier - epaisseur_socle;
diametre_faux_axe = diametre_axe;
longueur_axe = 49;

assert(fond_porte_filtre >= 0.5, "Épaulement trop mince pour ce gabarit.");
assert(rayon_poche + 0.85 <= rayon_porte_filtre, "Élargir la couronne du porte-filtre.");
assert(diametre_utile < diametre_filtre, "L'épaulement doit retenir le faux filtre.");
assert(deport_pivot - diametre_axe/2 > rayon_porte_filtre,
       "L'axe d'une autre station entre dans le disque déployé.");
assert(ouverture_socle / 2 < sqrt(2) * entraxe_diagonal - diametre_entretoise/2,
       "Les entretoises dépassent dans l'ouverture du socle.");
assert(sqrt(2) * entraxe_diagonal + diametre_entretoise/2 <= diametre_socle/2,
       "Diamètre extérieur du socle insuffisant pour les entretoises.");
assert(diametre_socle/2 <= rayon_cible,
       "Le socle dépasse le gabarit Ø114.");

module cylindre_y(diametre, longueur) {
    rotate([90, 0, 0]) cylinder(d=diametre, h=longueur, center=true);
}

module coins() {
    for (rotation = [0:90:270]) rotate([0, 0, rotation]) children();
}

module bras(plein=false) {
    difference() {
        union() {
            cylinder(d=diametre_porte_filtre, h=epaisseur_porte_filtre, center=true);
            for (signe = [-1, 1]) {
                hull() {
                    translate([24.15, signe*9.6, -0.1])
                        cylinder(d=1.5, h=2.2, center=true);
                    translate([deport_pivot, signe*y_bossage_mobile, decalage_axial])
                        cylindre_y(diametre_bossage_pivot, longueur_bossage_mobile);
                }
            }
        }
        if (!plein) {
            translate([0, 0, -epaisseur_porte_filtre/2-eps])
                cylinder(d=diametre_utile, h=epaisseur_porte_filtre+2*eps);
            translate([0, 0, -epaisseur_porte_filtre/2+fond_porte_filtre])
                cylinder(r=rayon_poche, h=epaisseur_filtre+eps);
        }
        translate([deport_pivot, 0, decalage_axial])
            cylindre_y(diametre_alesage_axe, 2*y_bossage_mobile+longueur_bossage_mobile+2*eps);
    }
}

module disque_essai() {
    cylinder(d=diametre_filtre, h=epaisseur_filtre, center=true);
}

module socle() {
    difference() {
        cylinder(d=diametre_socle, h=epaisseur_socle);
        translate([0, 0, -eps])
            cylinder(d=ouverture_socle, h=epaisseur_socle+2*eps);
        coins() translate([entraxe_diagonal, entraxe_diagonal, -eps])
            cylinder(d=passage_m3, h=epaisseur_socle+2*eps);
    }
}

module entretoise() {
    difference() {
        cylinder(d=diametre_entretoise, h=longueur_entretoise);
        translate([0, 0, -eps])
            cylinder(d=passage_m3, h=longueur_entretoise+2*eps);
    }
}

module miroir_diagonal() {
    rotate([0, 0, 90]) mirror([0, 1, 0]) children();
}

module demi_palier_angle() {
    hull() {
        translate([deport_pivot, y_palier, z_pivot])
            cylindre_y(2*rayon_palier, longueur_palier);
        translate([entraxe_diagonal, entraxe_diagonal, z_dessous_palier])
            cylinder(d=diametre_entretoise, h=hauteur_bloc_palier);
    }
}

module passage_axe_palier() {
    translate([deport_pivot, y_palier, z_pivot])
        cylindre_y(diametre_alesage_axe, longueur_palier+3);
}

module palier_angle() {
    difference() {
        union() {
            demi_palier_angle();
            miroir_diagonal() demi_palier_angle();
        }
        passage_axe_palier();
        miroir_diagonal() passage_axe_palier();
        translate([entraxe_diagonal, entraxe_diagonal, z_dessous_palier-eps])
            cylinder(d=passage_m3, h=hauteur_bloc_palier+2*eps);
    }
}

module support_fixe() {
    socle();
    coins() {
        translate([entraxe_diagonal, entraxe_diagonal, epaisseur_socle]) entretoise();
        palier_angle();
    }
}

module bras_en_place(index, theta) {
    rotate([0, 0, 90*index])
        translate([deport_pivot, 0, z_pivot])
            rotate([0, -theta, 0])
                translate([-deport_pivot, 0, -decalage_axial]) children();
}

module axe_en_place(index) {
    rotate([0, 0, 90*index]) translate([deport_pivot, 0, z_pivot])
        cylindre_y(diametre_faux_axe, longueur_axe);
}

module volume_servo() {
    translate([40.5, -7, 29]) cube([11.6, 24, 23.6]);
}

module station(index, theta) {
    color("Silver") axe_en_place(index);
    bras_en_place(index, theta) {
        color("RoyalBlue") bras();
        if (montrer_faux_filtres)
            color("Orange", 0.75)
                translate([0, 0, fond_porte_filtre/2]) disque_essai();
    }
}

module montage(nombre_stations) {
    color("SlateGray") support_fixe();
    if (nombre_stations == 1)
        station(0, angle);
    else
        for (index = [0:nombre_stations-1])
            station(index, index == station_active ? angle : angle_parc);
    if (montrer_volume_servos)
        %coins() volume_servo();
    if (montrer_face_camera)
        %translate([0, 0, z_face_camera]) cylinder(d=90, h=0.25);
}

module collisions(index, theta) {
    intersection() {
        bras_en_place(index, theta) bras(true);
        union() {
            support_fixe();
            if (montrer_volume_servos) coins() volume_servo();
            for (autre = [0:3]) if (autre != index) {
                bras_en_place(autre, angle_parc) bras(true);
                axe_en_place(autre);
            }
        }
    }
}

if (piece == "banc") montage(4);
if (piece == "station") montage(1);
if (piece == "porte_filtre")
    translate([0, 0, epaisseur_porte_filtre/2]) bras();
if (piece == "faux_filtre")
    translate([0, 0, epaisseur_filtre/2]) disque_essai();
if (piece == "bras_plein")
    translate([0, 0, epaisseur_porte_filtre/2]) bras(true);
if (piece == "socle") socle();
if (piece == "entretoise") entretoise();
if (piece == "palier_angle")
    translate([0, 0, -z_dessous_palier]) palier_angle();
if (piece == "interferences") collisions(station_active, angle);
