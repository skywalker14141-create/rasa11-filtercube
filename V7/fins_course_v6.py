"""Reusable cam, flexure and pushbutton geometry for the V6 limit module."""
import math
import FreeCAD as App
import Part
from generer_v3 import V, X, Y, Z, box, cone, cylinder, cut, copy_at, holes, rounded_plate
from geometrie_v6 import plate_xz, polar, rotated

SENSE_PHASE = 240
SENSE_RADIUS = 3.65
SENSE_POINTS = [(25.65,44.30),(31.1,42.10)]

LEAF_REST = 34.65
LEAF_THICKNESS = 0.15
LEAF_SPAN = 5.65
CLAMP_EDGE = LEAF_SPAN - 1.10
SWITCH_AT = 1.42
PUSH_PAD = .13
CAM_BASE_Y = 32.42
CAM_NOSE_Y = 34.58
CAM_BASE_R = 1.65
CAM_NOSE_R = 0.23
MID_CAM_Y = 34.03
MID_CAM_R = 0.72
FOLLOWER_R = 0.45
FOLLOWER_Y = 34.34
SWITCH_PLANE = 36.89
BUTTON_REST = SWITCH_PLANE - 1.9
SWITCH_GAP = BUTTON_REST - LEAF_REST - LEAF_THICKNESS - PUSH_PAD
CONTACT_TRAVEL = 0.20

# Stations of the tapered spring steel strip. The wide end fits an M1.6 screw.
LEAF_STATIONS = ((-0.65, 0.63), (-0.30, 0.88), (0, 0.9), (.58, .9), (1.35, 0.9),
                 (2.60, 0.9), (3.45, 0.9), (4.0, 0.9), (4.6, 1.32),
                 (5.65, 1.32), (6.60, 1.32))



def configure(pivot, park):
    global PIVOT, PARK, ENDS, CAM, SUPPORT, PCB, BODY, LEAF
    PIVOT, PARK = pivot, park
    ENDS = ((0,-52,"Engage"),(PARK,-73,"Range"))
    CAM = cam()
    BODY = switch_body()
    LEAF = leaf(0)
    SUPPORT = mount()
    PCB = pcb()

def cam():
    body = plate_xz(-1.42, SENSE_RADIUS+1.58, -1.42, 1.42, 31.0, 32.47, 1.40)
    shoulder = cone(2*CAM_BASE_R,2*MID_CAM_R,MID_CAM_Y-CAM_BASE_Y,
                    SENSE_RADIUS,CAM_BASE_Y,0,Y)
    crown = cone(2*MID_CAM_R,2*CAM_NOSE_R,CAM_NOSE_Y-MID_CAM_Y,
                 SENSE_RADIUS,MID_CAM_Y,0,Y)
    set_direction = polar(1,-24)
    start = set_direction
    return cut(body.fuse(shoulder).fuse(crown).removeSplitter(),
               [cylinder(2.10,1.53,0,30.97,0,Y),
                cylinder(1.25,4.2,start.x,31.72,start.z,set_direction)])

def at_station(shape, endpoint, direction):
    point = PIVOT + polar(SENSE_RADIUS, SENSE_PHASE+endpoint)
    return copy_at(rotated(shape, V(), direction), point.x, dz=point.z)

def local_cam_position(angle, endpoint, direction):
    origin = polar(SENSE_RADIUS, SENSE_PHASE+endpoint)
    position = polar(SENSE_RADIUS, SENSE_PHASE+angle)-origin
    return App.Rotation(Y, direction).multVec(position)

def spring_fraction(x):
    if x < 0:
        return 1-1.5*x/CLAMP_EDGE
    t = max(0, 1-x/CLAMP_EDGE)
    return t*t*(3-t)/2

def cam_height(distance):
    if distance >= CAM_BASE_R:
        return CAM_BASE_Y
    if distance >= MID_CAM_R:
        return CAM_BASE_Y+(MID_CAM_Y-CAM_BASE_Y)*(CAM_BASE_R-distance)/(CAM_BASE_R-MID_CAM_R)
    return CAM_NOSE_Y-(CAM_NOSE_Y-MID_CAM_Y)*max(0,distance-CAM_NOSE_R)/(MID_CAM_R-CAM_NOSE_R)

def relief_at(x):
    return .21*min(1,max(0,(.58-x)/.58))


def tip_lift(angle, endpoint, direction):
    local = local_cam_position(angle, endpoint, direction)
    distance = local.Length
    lift = 0.0
    if distance < CAM_BASE_R+FOLLOWER_R:
        for i in range(61):
            offset = i*FOLLOWER_R/60
            front = FOLLOWER_Y-math.sqrt(FOLLOWER_R**2-offset**2)
            lift = max(lift,cam_height(abs(distance-offset))-front)
    # The leading edge can touch the slope before the spherical follower.
    # Include the profiled strip so this first contact also deflects the leaf.
    for (x0,w0),(x1,w1) in zip(LEAF_STATIONS,LEAF_STATIONS[1:]):
        if x1 < local.x-CAM_BASE_R or x0 > local.x+CAM_BASE_R:
            continue
        for n in range(41):
            t=n/40
            x=x0+t*(x1-x0)
            width=w0+t*(w1-w0)
            distance=math.hypot(x-local.x,max(0,abs(local.z)-width))
            approach=cam_height(distance)-(LEAF_REST-relief_at(x))
            if approach>0:
                lift=max(lift,approach/spring_fraction(x))
    return lift+0.009 if lift>0 else 0.0


def button_travel(lift):
    return max(0, lift*spring_fraction(SWITCH_AT)-SWITCH_GAP)

def contact_state(angle):
    return tuple(button_travel(tip_lift(angle,end,direction)) >= CONTACT_TRAVEL
                 for end,direction,_ in ENDS)

def leaf(lift):
    # Piecewise-linear representation of cantilever deflection.
    sections = []
    for x, width in LEAF_STATIONS:
        y = LEAF_REST+lift*spring_fraction(x)-relief_at(x)
        corners = [V(x,y,-width),V(x,y,width),V(x,y+LEAF_THICKNESS,width),
                   V(x,y+LEAF_THICKNESS,-width),V(x,y,-width)]
        sections.append(Part.makePolygon(corners))
    strip = Part.makeLoft(sections, True, True)
    drill = cylinder(1.75,0.29,LEAF_SPAN,LEAF_REST-0.04,0,Y)
    follower = cylinder(0.75,0.36,0,34.33+lift,0,Y).fuse(
               Part.makeSphere(FOLLOWER_R,V(0,FOLLOWER_Y+lift,0)))
    pad_y=LEAF_REST+LEAF_THICKNESS+lift*spring_fraction(SWITCH_AT)
    dimple=cylinder(0.82,PUSH_PAD+0.12,SWITCH_AT,pad_y-0.12,0,Y)
    return cut(strip.fuse(follower).fuse(dimple).removeSplitter(), [drill])

def switch_body():
    return cut(plate_xz(SWITCH_AT-2.10,SWITCH_AT+2.10,-1.10,1.10,
                       SWITCH_PLANE-1.40,SWITCH_PLANE,0.18),
               [cylinder(1.46,0.85,SWITCH_AT,SWITCH_PLANE-1.42,0,Y)])

def button(travel):
    # Rounded end models the contact at the center of the actuator.
    height = BUTTON_REST+travel
    blank = cylinder(1.35,SWITCH_PLANE-.58-height,SWITCH_AT,height,0,Y)
    try:
        cap = blank.makeFillet(0.13,[e for e in blank.Edges if e.BoundBox.YMax < height+1e-5])
    except Part.OCCError:
        cap = blank
    return cap
def mount():
    bridge = plate_xz(27.15,37.28,47.68,59.15,SWITCH_PLANE+.8,39.00,0.83)
    foot = rounded_plate(27.15,36.85,38.0,45.4,53.35,56.35,1.25)
    lug=rounded_plate(24.22,28.80,41.85,46.25,53.35,56.35,1.10)
    blank = bridge.fuse([foot,lug]).removeSplitter()
    taps = []
    for end,direction,_ in ENDS:
        collar = cylinder(2.18,SWITCH_PLANE+.94-LEAF_REST-LEAF_THICKNESS,
                          LEAF_SPAN,LEAF_REST+LEAF_THICKNESS,0,Y)
        axial = cylinder(1.28,5.30,LEAF_SPAN,LEAF_REST-.02,0,Y)
        blank = blank.fuse(at_station(collar,end,direction))
        taps.append(at_station(axial,end,direction))
    rim_clearance=box(25.8,37.8,33,40.0,56.35,60.1)
    return cut(blank.common(cylinder(109.60,61)).removeSplitter(), [rim_clearance,*taps,*holes(SENSE_POINTS,2.05,53.32,56.38)])


def pcb():
    stem=plate_xz(-.15,6.72,-1.46,1.46,SWITCH_PLANE,SWITCH_PLANE+.8,.43)
    head=plate_xz(-1.22,3.98,-1.52,1.52,SWITCH_PLANE,SWITCH_PLANE+.8,.43)
    it=stem.fuse(head).removeSplitter()
    top=at_station(it,*ENDS[0][:2])
    bottom=at_station(it,*ENDS[1][:2])
    join=plate_xz(30.2,35.35,50.75,52.35,SWITCH_PLANE,SWITCH_PLANE+.8,.4)
    blank=top.fuse([bottom,join]).removeSplitter()
    cutouts=[at_station(cylinder(2.37,.84,LEAF_SPAN,SWITCH_PLANE-.02,0,Y),end,direction)
             for end,direction,_ in ENDS]
    return cut(blank,cutouts)


def fixed_geometry():
    result={"SupportPoussoirs":SUPPORT,"CartePoussoirs":PCB}
    for end,direction,name in ENDS:
        result["Corps"+name]=at_station(BODY,end,direction)
    return result


def moving_geometry(angle):
    result={"Came":copy_at(rotated(CAM,V(),SENSE_PHASE+angle),PIVOT.x,dz=PIVOT.z)}
    for end,direction,tag in ENDS:
        lift=tip_lift(angle,end,direction)
        result["Lamelle"+tag]=at_station(leaf(lift) if lift else LEAF,end,direction)
        result["Bouton"+tag]=at_station(button(button_travel(lift)),end,direction)
    return result

