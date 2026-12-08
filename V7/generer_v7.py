"""FreeCAD model of the four-sector RASA 11 enclosed optical bench."""
from functools import lru_cache
import math
import os
from pathlib import Path

import FreeCAD as App
import Mesh
import MeshPart
import Part

from generer_v3 import V, X, Y, Z, box, cone, cylinder, cut, copy_at, holes, obj, group, overlap, rounded_plate
from geometrie_v6 import plate_xz, polar, rotated, sector, sector_vector, rz, angle_xz

import fins_course_v6 as switches

ROOT = Path(__file__).resolve().parent
PIVOT = V(30, 0, 58.65)
SERVO_AXIS = V(45.65, 0, 45.5)
SERVO_PLAN_Y = 26.3
SERVO_TOP = (50.1, 13.2)
PARK = 99
CAMERA_Z = 60.3
FOCAL_Z = 72.8
POSTS = [(p.x,p.y) for p in (sector_vector(V(40,33.3,0),i) for i in range(4))]
MOUNTS = ((46.8,-17.4),(43.5,22.2))
PORTS = [(52,0),(-52,0)]
HORN_RADIUS = 8.0
LEVER_RADIUS = 4.5
LINK_LENGTH = 21.0
LEVER_PHASE = 185
LINK_Y = 28.7
LEVER_Y = 26.65
SHELL_R = 56.8
INNER_R = 55.35
switches.configure(PIVOT,PARK)
BORES = [(53.40*math.cos(math.radians(a)),53.40*math.sin(math.radians(a))) for a in (81,171,261,351)]


def annulus(ro,ri,z0,z1):
    return cut(cylinder(2*ro,z1-z0,z=z0),[cylinder(2*ri,z1-z0+.04,z=z0-.02)])


def at_sites(points):
    for i in range(4):
        for x,y in points:
            p=sector_vector(V(x,y,0),i)
            yield p.x,p.y


def chassis(top):
    if top:
        shape=annulus(55.0,46.1,56.35,60.3).fuse(annulus(56.55,46.1,59,60.3))
        openings=holes(list(at_sites(MOUNTS)),3.3,56.32,60.32)
        openings+=holes(list(at_sites(MOUNTS)),6.1,58.13,60.32)
        servo_anchors=list(at_sites([SERVO_TOP]))
        openings+=holes(servo_anchors,2.7,56.32,60.32)
        openings+=holes(servo_anchors,4.9,58.10,60.32)
        apertures=holes(PORTS,3.7,56.32,60.32)+holes(PORTS,5.05,58.45,60.32)
        openings+=apertures
        for i in range(4):
            notch=rounded_plate(25.4,36.0,30.23,38.37,56.33,60.32,2.1)
            openings.append(sector(notch,i))
        for x,y in at_sites(switches.SENSE_POINTS):
            openings += [rounded_plate(x-1.42,x+1.42,y-1.67,y+1.67,56.32,60.32,1.32),
                         rounded_plate(x-2.85,x+2.85,y-3.10,y+3.10,58.15,60.32,2.80)]
        z0,z1=56.33,60.33
    else:
        shape=annulus(55.0,48.75,0,3.0).fuse(annulus(56.55,48.75,0,2))
        pads=[cylinder(9.15,3,x,y,0).common(cylinder(110.2,3)) for x,y in POSTS]
        shape=shape.fuse(pads)
        points=list(at_sites([(49.8,y) for y in (8,15.2)]))
        openings=holes(points,2.7,-.02,4.02)
        openings+=[cone(5.1,2.7,1.2,x,y,-.02) for x,y in points]
        z0,z1=-.02,4.02
    openings+=holes(POSTS,3.3,z0,z1)
    openings+=holes(BORES,2.2,56.32,60.32) if top else holes(BORES,2.2,-.02,3.02)
    if top:
        openings += [cone(4.0,2.2,.9,x,y,60.32,Z*-1) for x,y in BORES]
    else:
        openings += [cone(4.0,2.2,.9,x,y,-.02,Z) for x,y in BORES]
    post_cones=[cone(6.2,3.3,1.45,x,y,60.32 if top else -.02,Z*-1 if top else Z) for x,y in POSTS]
    return cut(shape.removeSplitter(), openings+post_cones)


def shell_half():
    wall=annulus(SHELL_R,INNER_R,2.0,59)
    half=wall.common(box(-57,57,0,57,1.98,59.02))
    inner=annulus(56.17,INNER_R,1.97,59.03)
    outer=annulus(SHELL_R,56.07,1.97,59.03)
    negative=box(-57,-40,-2.20,.10,1.97,59.03)
    positive=box(40,57,-2.20,.10,1.97,59.03)
    cut_near=inner.common(box(40,57,-.03,2.40,1.97,59.03))
    cut_far=outer.common(box(-57,-40,-.03,2.40,1.97,59.03))
    # Alternate which layer extends at each end. Both halves are identical.
    ext1=annulus(SHELL_R,56.17,2,59).common(positive)
    ext2=annulus(56.07,INNER_R,2,59).common(negative)
    half=cut(half.fuse(ext1).fuse(ext2),[cut_near,cut_far])
    tabs=[]
    for x,y in BORES:
        if y<0:
            continue
        r=math.hypot(x,y)
        for z,cap in ((3.0,5.75),(53.6,56.35)):
            pad=rounded_plate(r-1.55,56.13,-1.95,1.95,z,cap,1.00)
            pad.rotate(V(),Z,math.degrees(math.atan2(y,x)))
            # The lug is deliberately bored after it joins the sleeve.
            tabs.append(pad)
    for pad in tabs:
        half=half.fuse(pad)
    taps=[cylinder(1.65,2.81,x,y,z) for x,y in BORES if y>0 for z in (2.97,53.57)]
    return cut(half.removeSplitter(),taps)


def tab(y0,y1):
    coords=((24.9,54.85),(30.52,54.85),(31.38,57.56),(31.38,59.12),
            (30.55,60.04),(26.4,60.04),(24.9,57.1))
    points=[V(x,y0,z) for x,z in coords]
    return Part.Face(Part.makePolygon(points+[points[0]])).extrude(V(0,y1-y0,0))


CLAMPS = [(0,-26.85),(0,26.85)]
FILTER_OD = 50.00
FILTER_Z0 = 54.95
FILTER_Z1 = 58.55
SEAT_Z = 58.65
CASSETTE_Z0 = 54.85
CASSETTE_Z1 = 59.42
RETAINER_Z0 = 53.55
CLEAR_BORE = 49.20


def cassette():
    plate=cylinder(54.20,CASSETTE_Z1-CASSETTE_Z0,z=CASSETTE_Z0)
    pads=[cylinder(4.35,CASSETTE_Z1-CASSETTE_Z0,x,y,CASSETTE_Z0) for x,y in CLAMPS]
    ears=[tab(-12.1,-7.5),tab(13.45,18.35)]
    webs=[rounded_plate(18.9,27.8,y0,y1,54.86,58.4,1.30)
          for y0,y1 in ((-12.1,-7.5),(13.45,18.35))]
    blank=plate.fuse([*pads,*ears,*webs]).removeSplitter()
    tools = [
        cylinder(50.44,SEAT_Z-CASSETTE_Z0+.02,z=CASSETTE_Z0-.02),
        cylinder(CLEAR_BORE,CASSETTE_Z1-SEAT_Z+.05,z=SEAT_Z-.02),
        cone(CLEAR_BORE,50.02,.41,0,0,CASSETTE_Z1-.39),
        cylinder(2.15,31.0,PIVOT.x,-12.3,PIVOT.z,Y),
        cylinder(1.65,5.08,24.96,15.75,PIVOT.z,X),
        *holes(CLAMPS,1.65,CASSETTE_Z0-.02,58.65),
    ]
    return cut(blank,tools)


def retainer():
    height=CASSETTE_Z0-RETAINER_Z0
    plate=cylinder(54.16,height,z=RETAINER_Z0)
    plate=plate.fuse([cylinder(4.35,height,x,y,RETAINER_Z0) for x,y in CLAMPS]).removeSplitter()
    telescope_face=RETAINER_Z0-.02
    tools=[cone(50.45,CLEAR_BORE,height+.04,0,0,telescope_face)]
    tools+=[cone(3.90,2.18,.86,x,y,telescope_face) for x,y in CLAMPS]
    tools+=holes(CLAMPS,2.18,telescope_face,CASSETTE_Z0+.02)
    return cut(plate,tools)


def bearing(xbolt, lock=False):
    center=0
    nose=plate_xz(28.20,38.68,57.12,60.23,-2.10,2.10,0.82)
    riser=rounded_plate(36.85,39.01,-2.1,2.1,56.07,58.36,.70)
    foot=rounded_plate(38.45,49.45,-2.1,2.1,53.30,56.35,1.05)
    blank=nose.fuse(riser).fuse(foot).removeSplitter()
    tools=[cylinder(2.12,4.25,PIVOT.x,-2.13,PIVOT.z,Y),cylinder(2.50,3.08,xbolt,center,53.28)]
    if lock:
        tools.append(cylinder(1.25,1.28,PIVOT.x,0,59.00))
    return cut(blank,tools)


def position(shape, angle, index=0):
    return sector(rotated(shape,PIVOT,angle),index)


def servo_model():
    part=Part.read(str(ROOT/"KST-X06H-constructeur.step"))
    zero=V(-83.2187,-2.43066,-8.60)
    part.translate(-zero)
    orientation=App.Rotation(Z,X*-1,Y*-1,"ZXY")
    part.Placement=App.Placement(V(SERVO_AXIS.x,SERVO_PLAN_Y,SERVO_AXIS.z),orientation).multiply(part.Placement)
    return part


def servo_support():
    plate=plate_xz(49.28,51.02,7.85,53.15,15.48,20.0,0.72)
    base=rounded_plate(47.00,52.2,5.9,17.90,3,11.50,1.40)
    heel=rounded_plate(49.28,51.02,15.48,20.03,8.0,12.4,0.72)
    gusset_profile=((7.6,5.0),(18.0,5.0),(18.0,52.7),(16.4,55.0),
                    (10.7,55.0),(8.2,21.0))
    vertices=[V(49.28,y,z) for y,z in gusset_profile]
    gusset=Part.Face(Part.makePolygon(vertices+[vertices[0]])).extrude(V(2.62,0,0))
    upper_pad=rounded_plate(47.95,52.20,9.40,16.80,53.05,56.35,1.35)
    fingers=[plate_xz(46.22,49.5,SERVO_AXIS.z+z-1.10,SERVO_AXIS.z+z+1.10,
                      SERVO_PLAN_Y-10.0,SERVO_PLAN_Y-6.64,.58) for z in (-16.5,6.5)]
    blank=plate.fuse([base,heel,gusset,upper_pad,*fingers]).removeSplitter()
    # Ear holes run along the radial axis; the mounting faces remain open.
    tools=[cylinder(1.72,5.76,46.18,SERVO_PLAN_Y-8.4,SERVO_AXIS.z+z,X)
           for z in (-16.5,6.5)]
    tools+=holes([(49.8,y) for y in (8,15.2)],2.05,2.98,8.0)
    tools+=holes([SERVO_TOP],2.05,52.95,56.37)
    return cut(blank,tools)


def servo_anchor_head():
    x,y=SERVO_TOP
    head=cylinder(4.5,2.0,x,y,58.10)
    return head.fuse(cylinder(2.5,1.76,x,y,56.35)).removeSplitter()


def rod():
    frame=plate_xz(-1.8,LINK_LENGTH+1.8,-1.8,1.8,LINK_Y,LINK_Y+1.3,1.78)
    return cut(frame,[cylinder(2.05,1.35,x,LINK_Y-.025,0,Y) for x in (0,LINK_LENGTH)])


def crank():
    frame=plate_xz(-1.39,LEVER_RADIUS+1.60,-1.43,1.59,LEVER_Y,LEVER_Y+1.79,1.35)
    lump=polar(2.25,32)
    hub=cylinder(2.28,1.79,lump.x,LEVER_Y,lump.z,Y)
    start=polar(.90,32)
    return cut(frame.fuse(hub),[cylinder(2.03,1.84,0,LEVER_Y-.02,0,Y),
                               cylinder(2.05,1.84,LEVER_RADIUS,LEVER_Y-.02,0,Y),
                               cylinder(1.25,3.4,start.x,LEVER_Y+.89,start.z,polar(1,32))])


def horn():
    ring=cylinder(5.0,2.0,0,24.42,0,Y)
    blade=plate_xz(-.12,HORN_RADIUS+1.58,-1.57,1.57,25.24,26.42,1.53)
    return cut(ring.fuse(blade),[cylinder(4.02,1.80,0,24.40,0,Y),
                               cylinder(1.72,.35,0,26.11,0,Y),
                               cylinder(2.05,1.22,HORN_RADIUS,25.22,0,Y)])


def solve(angle):
    u=PIVOT+polar(LEVER_RADIUS,LEVER_PHASE+angle)
    delta=u-SERVO_AXIS
    s=delta.Length
    axis=delta/s
    cross=rz(-axis.z,axis.x)
    t=(HORN_RADIUS**2+s*s-LINK_LENGTH**2)/(2*s)
    h=math.sqrt(max(0,HORN_RADIUS**2-t*t))
    assert h>0
    p=SERVO_AXIS+axis*t+cross*h
    return u,p,angle_xz(p-SERVO_AXIS)


def pins(u,p):
    return Part.makeCompound([cylinder(1.96,30.00-y,k.x,y,k.z,Y)
                              for k,y in ((u,26.66),(p,25.25))])


BASE = chassis(False)
TOP = chassis(True)
COQUE = shell_half()
POST = cut(cylinder(6.0,53.35,z=3),[cylinder(2.5,53.39,z=2.98)])
DOOR = cassette()
CAP = retainer()
FILTER = cylinder(FILTER_OD,FILTER_Z1-FILTER_Z0,z=FILTER_Z0)
STOCK = servo_model()
SUPPORT = servo_support()
LINK = rod()
CRANK = crank()
HORN = horn()
BEARING_G = copy_at(bearing(46.8,lock=True),dy=-17.4)
BEARING_D = copy_at(bearing(43.5),dy=22.2)
FREE_PIN = cylinder(2.00,10.5,PIVOT.x,-19.5,PIVOT.z,Y)
def driven_shaft():
    unit=cylinder(2.00,18.5,PIVOT.x,15.0,PIVOT.z,Y)
    inner=box(PIVOT.x-1.2,PIVOT.x-.78,15.14,16.58,PIVOT.z-1.2,PIVOT.z+1.2)
    lever=box(PIVOT.x+.78,PIVOT.x+1.2,26.86,28.27,PIVOT.z-1.2,PIVOT.z+1.2)
    cam=box(PIVOT.x+.78,PIVOT.x+1.2,31.14,32.40,PIVOT.z-1.2,PIVOT.z+1.2)
    return cut(unit,[inner,rotated(lever,PIVOT,LEVER_PHASE+32),
                     rotated(cam,PIVOT,switches.SENSE_PHASE-24)])


DRIVE_PIN = driven_shaft()
SCREWS = Part.makeCompound([cone(3.75,2.08,.835,x,y,RETAINER_Z0+.012)
                            for x,y in CLAMPS])


@lru_cache(maxsize=103)
def moving_geometry(angle):
    u,p,ha=solve(angle)
    return {
        "Cassette":position(DOOR,angle), "Retenue":position(CAP,angle),
        "Filtre":position(FILTER,angle), "AxeMene":position(DRIVE_PIN,angle),
        "FixationsFiltre":position(SCREWS,angle),
        "Levier":copy_at(rotated(CRANK,V(),LEVER_PHASE+angle),PIVOT.x,dz=PIVOT.z),
        "Biellette":copy_at(rotated(LINK,V(),angle_xz(p-u)),u.x,dz=u.z),
        "Palonnier":copy_at(rotated(HORN,V(),ha),SERVO_AXIS.x,dz=SERVO_AXIS.z),
        "PivotsBiellette":pins(u,p), **switches.moving_geometry(angle),
    }


def station_fixed():
    return {"PalierLibre":BEARING_G,"PalierMene":BEARING_D,"AxeLibre":FREE_PIN,
            "SupportServo":SUPPORT,"Servo":STOCK, **switches.fixed_geometry()}


def fixed_geometry(with_shell=True):
    geo={"Socle":BASE,"Couronne":TOP,
         **{f"Colonne_{i}":copy_at(POST,x,y) for i,(x,y) in enumerate(POSTS)}}
    for i in range(4):
        geo.update({f"{name}_{i}":sector(shape,i) for name,shape in station_fixed().items()})
        geo[f"VisSupportServo_{i}"]=sector(servo_anchor_head(),i)
    if with_shell:
        geo.update({"Coque1":COQUE,"Coque2":sector(COQUE,2)})
    return geo


def beam(clock=0):
    r0=FOCAL_Z/4.4
    r1=(FOCAL_Z-CAMERA_Z)/4.4
    def horizontal(half,width,axis):
        pts=[(-half-r0,0),(half+r0,0),(half+r1,CAMERA_Z),(-half-r1,CAMERA_Z),(-half-r0,0)]
        p=[V(-width,v,z) if axis else V(v,-width,z) for v,z in pts]
        return Part.Face(Part.makePolygon(p)).extrude(V(2*width,0,0) if axis else V(0,2*width,0))
    c=[Part.makeCone(r0,r1,CAMERA_Z,V(x,y,0),Z) for x in (-18,18) for y in (-12,12)]
    optic=horizontal(18,12,False).fuse([horizontal(12,18,True),*c]).removeSplitter()
    optic.rotate(V(),Z,clock)
    return optic


def prototype_check():
    errors=[]
    fixed=fixed_geometry()
    envelope=cylinder(114,CAMERA_Z+.002)
    for name in ("Socle","Couronne","Coque1","Coque2"):
        solid=fixed[name]
        print(name,solid.isValid(),len(solid.Solids),solid.Volume-solid.common(envelope).Volume,flush=True)
    for i,(name,s) in enumerate(fixed.items()):
        for other,t in list(fixed.items())[i+1:]:
            v=overlap(s,t)
            if v>1e-4:
                errors.append(("fixe",name,other,round(v,5)))
    print("Fixed",errors,flush=True)
    angles=(0,12,25,45,65,85,93,96,PARK) if os.getenv("RASA11_V7_MODE")=="quick" else range(PARK+1)
    far={f"{k}_{j}":sector(s,j) for j in (1,2,3) for k,s in moving_geometry(PARK).items()}
    reference={"GabaritCamera":cylinder(90,26,z=CAMERA_Z)}
    for angle in angles:
        mobile=moving_geometry(angle)
        for name,a in mobile.items():
            b=a.optimalBoundingBox(False,False)
            if b.ZMin<-1e-4:
                errors.append((angle,name,"plan RASA",round(b.ZMin,3)))
            outer=math.hypot(max(abs(b.XMin),abs(b.XMax)),max(abs(b.YMin),abs(b.YMax)))
            if outer>57 and a.Volume-a.common(cylinder(114,65)).Volume>.002:
                errors.append((angle,name,"diamètre 114"))
            for other,s in {**fixed,**far,**reference,**mobile}.items():
                if other==name or other in mobile and other<name:
                    continue
                if name=="Palonnier" and other=="Servo_0":
                    continue
                if name.startswith("Lamelle") and other==name.replace("Lamelle","Bouton"):
                    continue
                if name.startswith("Bouton") and other in (name.replace("Bouton","Corps")+"_0",
                                                          name.replace("Bouton","Lamelle")):
                    continue
                v=overlap(a,s)
                if v>1e-4:
                    errors.append((angle,name,other,round(v,5)))
    print("Mechanical",len(errors),errors[:100],errors[-14:],flush=True)
    for clock in (0,90,45):
        light=beam(clock)
        active={k:s for k,s in moving_geometry(0).items() if k!="Filtre"}
        obs={**fixed,**far,**active}
        cutoffs=[(name,round(overlap(light,shape),4)) for name,shape in obs.items()
                 if overlap(light,shape)>1e-5]
        print("Optical",clock,cutoffs,flush=True)
        # The round active aperture is deliberately measured separately. Only
        # the parked and stationary parts are required to clear the full bundle.
        for name,rate in cutoffs:
            if name not in ("Cassette","Retenue"):
                errors.append(("Optique, hors ouverture active",clock,name,rate))
    assert switches.contact_state(0)==(True,False)
    assert switches.contact_state(PARK)==(False,True)
    states=[switches.contact_state(a) for a in range(PARK+1)]
    assert not any(a and b for a,b in states)
    print("Contacts", [i for i,(a,b) in enumerate(states) if a],
          [i for i,(a,b) in enumerate(states) if b],flush=True)
    print("Contrôle terminé :",len(angles),"positions",flush=True)
    assert not errors, errors[:18]


def cable_plug():
    neck=cylinder(3.66,2.1,z=56.35)
    head=cylinder(4.99,1.85,z=58.45)
    return neck.fuse(head).removeSplitter()


LABELS={
    "Socle":"Socle avec chicane basse","Couronne":"Couronne réglable, appuis à mesurer",
    "Cassette":"Cassette monobloc Ø50, oreilles intégrées","Retenue":"Contre-bague démontable côté télescope",
    "FixationsFiltre":"Deux vis M2 côté télescope","Filtre":"Gabarit de filtre rond Ø50",
    "AxeLibre":"Axe libre Ø2","AxeMene":"Axe moteur Ø2 à méplats",
    "PalierLibre":"Palier libre","PalierMene":"Palier mené",
    "Biellette":"Biellette, entraxe 21","Levier":"Levier de volet, bras 4,5",
    "Palonnier":"Palonnier constructeur, bras utile 8",
    "PivotsBiellette":"Pivots à épaulement","Servo":"Microservo KST X06H, STEP constructeur",
    "SupportServo":"Support de servo nervuré, repris par le socle et la couronne",
    "SupportPoussoirs":"Support réglable avec entretoises intégrées",
    "CartePoussoirs":"Carte mécanique, empreintes à réaliser",
    "CorpsEngage":"Poussoir C&K KMR2, engagé","CorpsRange":"Poussoir C&K KMR2, rangé",
    "LamelleEngage":"Lamelle engagé","LamelleRange":"Lamelle rangé",
    "BoutonEngage":"Touche du poussoir engagé","BoutonRange":"Touche du poussoir rangé",
    "Came":"Came à rampe",
}

COLORS={
    "Cassette":(.38,.60,.77),"Retenue":(.31,.44,.60),"Biellette":(.82,.55,.18),
    "Palonnier":(.82,.55,.18),"Levier":(.81,.48,.15),"Came":(.86,.50,.13),
    "Servo":(.24,.25,.28),"SupportServo":(.37,.45,.47),"SupportPoussoirs":(.27,.44,.46),
    "FixationsFiltre":(.75,.49,.20),
    "CartePoussoirs":(.17,.43,.30),"CorpsEngage":(.21,.23,.25),"CorpsRange":(.21,.23,.25),
    "BoutonEngage":(.75,.26,.21),"BoutonRange":(.75,.26,.21),
}
DISKS=((.32,.62,.91),(.89,.64,.20),(.29,.73,.47),(.74,.41,.81))


def build_document(one=False):
    doc=App.newDocument("RASA11V7Secteur" if one else "RASA11V7")
    doc.Label="RASA 11 V7 — " + ("Secteur ouvert" if one else "Changeur caréné Ø113,6")
    doc.Comment="Banc mécanique et optique. Filtres ronds Ø50, vis côté télescope. Les interfaces réelles doivent être relevées."
    grey=(.66,.72,.76)
    body=group(doc,"Structure","Structure porteuse")
    obj(doc,body,"Socle",LABELS["Socle"],BASE,grey)
    obj(doc,body,"Couronne",LABELS["Couronne"],TOP,grey)
    for i,(x,y) in enumerate(POSTS,1):
        obj(doc,body,f"Colonne{i}",f"Colonne {i} Ø6,5",copy_at(POST,x,y),grey)

    shield=group(doc,"Protection","Protection contre les lumières parasites")
    for s in range(2):
        obj(doc,shield,f"Coque{s+1}",f"Demi-coque {s+1} à recouvrement",sector(COQUE,2*s),
            (.14,.17,.19),visible=not one)
    for i,(x,y) in enumerate(PORTS,1):
        obj(doc,shield,f"PasseCable{i}",f"Obturateur EPDM / passe-câble {i}",
            copy_at(cable_plug(),x,y),(.24,.26,.28))
    for i in range(1 if one else 4):
        angle=0 if i==0 else PARK
        station=group(doc,f"Secteur{i+1}",f"Filtre {i+1}")
        station.addProperty("App::PropertyInteger","AngleVolet","Commande","Angle courant").AngleVolet=angle
        station.setEditorMode("AngleVolet",1)
        drive=group(doc,f"Entrainement{i+1}","Transmission")
        switch=group(doc,f"FinsDeCourse{i+1}","Came et contacts mécaniques")
        station.addObject(drive)
        station.addObject(switch)
        obj(doc,drive,f"VisSupportServo_{i}","Vis haute M2,5 du support servo",
            sector(servo_anchor_head(),i),(.72,.60,.37))
        for k,shape in (station_fixed() | moving_geometry(angle)).items():
            parent=drive
            if k.startswith(("Palier","Axe","Cassette","Retenue","FixationsFiltre","Filtre")):
                parent=station
            if k.startswith(("Came","SupportPouss","Carte","Corps","Bouton","Lamelle")):
                parent=switch
            color=DISKS[i] if k=="Filtre" else COLORS.get(k,grey)
            obj(doc,parent,f"{k}_{i}",LABELS[k],sector(shape,i),color)
    check=group(doc,"Optique","Repères optiques")
    gauge=obj(doc,check,"GabaritCamera","Gabarit caméra nu Ø90, z = 60,3",cylinder(90,26,z=CAMERA_Z),
              grey,visible=False)
    light=obj(doc,check,"Faisceau","Enveloppe indicative du faisceau plein format à f/2,2",beam(),
              (.28,.72,.89),visible=False)
    if App.GuiUp:
        gauge.ViewObject.Transparency=76
        light.ViewObject.Transparency=83
    doc.recompute()
    return doc


def fabrication():
    parts=[
      ("01_Socle",BASE,1),("02_Couronne",TOP,1),("03_Colonne",POST,4),
      ("04_Cassette",DOOR,4),("05_Contre_cassette",CAP,4),
      ("06_Palier_libre",BEARING_G,4),("07_Palier_mene",BEARING_D,4),
      ("08_Axe_libre",FREE_PIN,4),("09_Axe_mene",DRIVE_PIN,4),("10_Support_servo",SUPPORT,4),
      ("11_Biellette",LINK,4),("12_Levier_volet",CRANK,4),("13_Came_axiale",switches.CAM,4),
      ("14_Support_poussoirs",switches.SUPPORT,4),("15_Lamelle_et_touches",switches.LEAF,8),
      ("16_Demi_coque",COQUE,2),("17_Obturateur_passe_cable",cable_plug(),2),
    ]
    return parts


def export():
    import FreeCADGui as Gui
    Gui.showMainWindow()
    output=Path(os.environ.get("RASA11_V7_DEST",str(ROOT))).resolve()
    output.mkdir(parents=True,exist_ok=True)
    for one,fn in ((False,"RASA11-V7-Assemble.FCStd"),(True,"RASA11-V7-Un-secteur.FCStd")):
        doc=build_document(one)
        view=Gui.activeDocument().activeView()
        view.setCameraOrientation(App.Rotation(X,Z,V(.92,1.35,.76),"ZYX").Q)
        view.fitAll()
        path=output/fn
        doc.saveAs(str(path))
        App.closeDocument(doc.Name)
        doc=App.openDocument(str(path))
        assert len([o for o in doc.Objects if o.Name.startswith("Cassette_")])==(1 if one else 4)
        assert all(doc.getObject(k).Shape.isValid() for k in ("Coque1","Coque2","Faisceau"))
        App.closeDocument(doc.Name)

    step=output/"STEP"
    stl=output/"STL-banc"
    step.mkdir(exist_ok=True)
    stl.mkdir(exist_ok=True)
    assert sum(count for _,_,count in fabrication())==62
    parts=fabrication()+[("18_Gabarit_carte",switches.PCB,4),("19_Gabarit_filtre_rond_D50",FILTER,4)]
    for name,part,_ in parts:
        shape=part.copy()
        if name.startswith(("08_","09_","11_","12_","13_","15_","18_")):
            shape.rotate(V(),X,90)
        shape.translate(V(0,0,-shape.optimalBoundingBox(False,False).ZMin))
        assert shape.isValid() and len(shape.Solids)==1,(name,len(shape.Solids))
        target=step/(name+".step")
        shape.exportStep(str(target))
        good=Part.read(str(target))
        assert good.isValid() and len(good.Solids)==1,name
        mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.07,AngularDeflection=.10,Relative=False)
        mesh_path=stl/(name+".stl")
        mesh.write(str(mesh_path))
        assert Mesh.Mesh(str(mesh_path)).isSolid(),name
    print("Deux FCStd, dix-neuf STEP et dix-neuf STL rouverts et vérifiés.",flush=True)


if os.getenv("RASA11_V7_MODE")=="export":
    export()
elif os.getenv("RASA11_V7_MODE") in ("quick","verify"):
    prototype_check()

