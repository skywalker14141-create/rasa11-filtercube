/*
  Interface ASI6200MM Pro sans la platine de tilt ZWO de 5 mm.
  Repère du changeur : z=0 sur l'appui RASA et z=60,3 sur l'appui ZWO.

  Export F6 : bride_ebauche, empreinte_zwo, cale ou pied_cale.
  Les coordonnées zwo_xy sont celles mesurées sur la caméra SANS la
  platine 5 mm. Aucun trou ZWO n'est prérempli. Le gabarit sert sur table.
  Pour intégrer : use <Camera-RASA11.scad>; camera_assembly();
  Pour visualiser le tilt de toute la cage :
  camera_pose(0.30, 0.02, 0) { mecanisme(); camera_assembly(montrer_cales=false); }
  cales_camera(0.30, 0.02, 0);

  Les quatre cales au pied des tirants sont métalliques sur instrument.
  La pièce pied_cale remplace un tronçon de 3 mm d'entretoise si utilisée.
  La bride employée en service est usinée et les paliers qui dépassent
  la face z=60,3 à l'intérieur de Ø90 doivent être repris. Éprouver avec
  une masse factice et conserver une retenue de caméra indépendante.
*/

/* [Export] */
camera_piece = "assemblage"; // [assemblage,bride_ebauche,empreinte_zwo,cale,pied_cale]
afficher_camera_factice = true;
afficher_plan_capteur = false;

/* [Interface camera] */
// Renseigner les centres mesurés [x,y], vus du côté caméra.
zwo_xy = [];
angle_camera = 0;
passage_zwo = 2.8;
ouverture_camera = 52;

/* [Cales] */
// Épaisseur moyenne et basculements différentiels sur 70 mm.
cale_moyenne = 0.30;
difference_x = 0;
difference_y = 0;

/* [Hidden] */
$fn = 120;
zwo_face = 60.3;
zwo_capteur = 72.8;
rad_max = 57;
entraxe = 35;
points = [[1,1], [-1,1], [-1,-1], [1,-1]];
diametre_tirant = 3.3;
diametre_pied = 8;
z_socle = 4;
z_bas_peau = 58.95;
e = 0.025;

// z=a+b*x+c*y. Les diagonales opposées ont la même somme.
function hauteur_cale(s, moyenne, dx, dy) =
    moyenne + (s[0]*dx + s[1]*dy)/2;

function surface_au_bord_poche(point, a) =
    let(x = cos(a)*point[0]+sin(a)*point[1],
        y = abs(-sin(a)*point[0]+cos(a)*point[1]),
        dx = max(24.5-x, 0, x-33),
        dy = max(8-y, 0, y-25))
    norm([dx,dy]);

module aux_tirants() {
    for (s = points)
        translate([s[0]*entraxe,s[1]*entraxe,0]) children();
}

module cale_camera(epaisseur = 0.30, diametre = diametre_pied) {
    assert(epaisseur > 0 && diametre > diametre_tirant);
    difference() {
        cylinder(d=diametre,h=epaisseur);
        translate([0,0,-e]) cylinder(d=diametre_tirant,h=epaisseur+2*e);
    }
}

module pied_cale() {
    difference() {
        cylinder(d=diametre_pied,h=3);
        translate([0,0,-e]) cylinder(d=diametre_tirant,h=3+2*e);
    }
}

module cales_camera(moyenne=0.30, dx=0, dy=0, z=z_socle) {
    assert(moyenne > (abs(dx)+abs(dy))/2,
           "Épaisseur négative ou nulle à au moins un coin.");
    for (s = points)
        translate([s[0]*entraxe,s[1]*entraxe,z])
            cale_camera(hauteur_cale(s,moyenne,dx,dy));
}

// Pose du sous-ensemble rigide au-dessus des cales. La rotation reproduit
// le plan des quatre appuis au premier ordre. Les pieds du changeur sont
// ramenés à z=4,30 au nominal, le socle fixe reste à z=4,00.
module camera_pose(moyenne=0.30, dx=0, dy=0) {
    translate([0,0,z_socle+moyenne])
        rotate([atan(dy/(2*entraxe)), -atan(dx/(2*entraxe)),0])
            translate([0,0,-z_socle-0.30]) children();
}

module lunette_zwo(h) {
    difference() {
        cylinder(d=86,h=h);
        translate([0,0,-e]) cylinder(d=ouverture_camera,h=h+2*e);
    }
}

// Zones où les oreilles de pivot et les extrémités d'axe remontent
// au niveau de la plaque. Ajuster les largeurs après montage à blanc.
module degagements_charniere(z, hauteur) {
    for (a=[0:90:270], s=[-1,1])
        rotate([0,0,a]) scale([1,s,1])
            translate([24.5,8,z]) cube([8.5,17,hauteur]);
}

module percages_zwo(h, z=0, xy=zwo_xy, angle=angle_camera) {
    for (point=xy) {
        assert(len(point)==2, "Entrer les centres XY mesurés.");
        assert(norm(point) > ouverture_camera/2+passage_zwo/2,
               "Trou ZWO dans le passage optique.");
        assert(norm(point) < 43-passage_zwo/2,
               "Trou ZWO hors de la portée de l'ébauche.");
        rotate([0,0,angle])
            translate([point[0],point[1],z])
                cylinder(d=passage_zwo,h=h);
    }
}

module bride_camera(implantation=zwo_xy, angle=angle_camera, poches=true) {
    assert(sqrt(2)*entraxe+4.5 < rad_max);
    if (poches) for (point=implantation, a=[0:90:270])
        assert(surface_au_bord_poche(point,a-angle) >= passage_zwo/2+0.8,
               "Revoir le relevé, l'orientation ou les poches : fixation ZWO trop près d'une charnière.");
    difference() {
        union() {
            translate([0,0,z_bas_peau])
                lunette_zwo(zwo_face-z_bas_peau);
            for (s=points)
                hull() {
                    translate([s[0]*28,s[1]*28,z_bas_peau])
                        cylinder(d=10,h=zwo_face-z_bas_peau);
                    translate([s[0]*entraxe,s[1]*entraxe,55.0])
                        cylinder(d=9,h=zwo_face-55.0);
                }
        }
        // Les nervures ne peuvent pas entrer dans le volume du faisceau.
        translate([0,0,54]) cylinder(d=ouverture_camera,h=8);
        if (poches) degagements_charniere(54,8);
        aux_tirants() translate([0,0,54]) cylinder(d=diametre_tirant,h=8);
        percages_zwo(8,54,implantation,angle);
    }
}

// Couronne de transfert des centres. La caler sur l'orientation capteur
// et contrôler sa concentricité avant de mesurer les trous de la caméra.
module empreinte_zwo(implantation=zwo_xy, angle=angle_camera) {
    difference() {
        lunette_zwo(2.4);
        percages_zwo(2.4+2*e,-e,implantation,angle);
    }
}

module camera_assembly(moyenne=0.30, dx=0, dy=0, montrer_corps=false,
                       montrer_capteur=false, montrer_cales=true) {
    color([0.72,0.75,0.8]) bride_camera();
    if (montrer_cales)
        color("Goldenrod") cales_camera(moyenne,dx,dy);
    // Volumes transparents de contrôle, pas la géométrie fabricant.
    if (montrer_corps)
        %translate([0,0,zwo_face]) cylinder(d=90,h=22);
    if (montrer_capteur)
        %translate([-18,-12,zwo_capteur]) cube([36,24,0.25]);
}

if (camera_piece=="assemblage")
    camera_assembly(cale_moyenne,difference_x,difference_y,
                    afficher_camera_factice,afficher_plan_capteur);
if (camera_piece=="bride_ebauche") translate([0,0,-55]) bride_camera();
if (camera_piece=="empreinte_zwo") empreinte_zwo();
if (camera_piece=="cale") cale_camera(cale_moyenne);
if (camera_piece=="pied_cale") pied_cale();
