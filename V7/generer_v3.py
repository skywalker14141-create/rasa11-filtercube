"""FreeCAD 26.3. Rebuild the RASA 11 manual bench, exports and checks."""
from pathlib import Path
import math
import os

import FreeCAD as App
import Mesh
import MeshPart
import Part

ROOT = Path(__file__).resolve().parent
V = App.Vector
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
EPS = 0.02
CAMERA_Z = 60.3
PIVOT = V(27.2, 0, 57.8)
PARK = 92
POSTS = [(x, y) for x in (-35, 35) for y in (-35, 35)]
HINGE_Y = 15.5
SUPPORT_Y = 22.90
DETENT = V(26.2, 0, 54.9)
TAB_SCREWS = [(23.7, y) for y in (-2.15, 2.15)]
RETAINER_POINTS = [
    (26.9 * math.cos(math.radians(a)), 26.9 * math.sin(math.radians(a)))
    for a in (45, 135, 225, 315)
]


def cylinder(diameter, height, x=0, y=0, z=0, axis=Z):
    return Part.makeCylinder(diameter / 2, height, V(x, y, z), axis)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rounded_plate(x0, x1, y0, y1, z0, z1, radius):
    plate = box(x0 + radius, x1 - radius, y0, y1, z0, z1)
    plate = plate.fuse(box(x0, x1, y0 + radius, y1 - radius, z0, z1))
    for x in (x0 + radius, x1 - radius):
        for y in (y0 + radius, y1 - radius):
            plate = plate.fuse(cylinder(2 * radius, z1 - z0, x, y, z0))
    return plate.removeSplitter()


def cut(shape, tools):
    return shape.cut(Part.makeCompound(list(tools))).removeSplitter()


def holes(points, diameter, z0, z1):
    return [cylinder(diameter, z1 - z0, x, y, z0) for x, y in points]


def cone(d0, d1, height, x, y, z, axis=Z):
    return Part.makeCone(d0 / 2, d1 / 2, height, V(x, y, z), axis)


def annulus(outer, inner, z0, z1):
    return cut(cylinder(outer, z1 - z0, z=z0),
               [cylinder(inner, z1 - z0 + 2 * EPS, z=z0 - EPS)])


def ring(inner, z0, z1, points, from_bottom=False):
    axis = Z if from_bottom else Z * -1
    face = z0 - EPS if from_bottom else z1 + EPS
    countersinks = [cone(8.35, 4.3, 2.025, x, y, face, axis) for x, y in points]
    return cut(annulus(112, inner, z0, z1),
               [*holes(points, 4.3, z0 - EPS, z1 + EPS), *countersinks])


def round_outline(shape, height):
    shape = shape.removeSplitter()
    corners = []
    for edge in shape.Edges:
        bounds = edge.BoundBox
        if bounds.ZLength < height - 1e-5 or max(bounds.XLength, bounds.YLength) > 1e-5:
            continue
        faces = shape.ancestorsOfType(edge, Part.Face)
        if len(faces) == 2:
            point = edge.CenterOfMass
            normals = [face.normalAt(*face.Surface.parameter(point)) for face in faces]
            if normals[0].dot(normals[1]) < 0.99999:
                corners.append(edge)
    return shape.makeFillet(1.5, corners).removeSplitter()


def filter_outline(z0, z1):
    body = cylinder(53.8, z1 - z0, z=z0)
    for x, y in RETAINER_POINTS:
        body = body.fuse(cylinder(4.7, z1 - z0, x, y, z0))
    return body.removeSplitter()


def carrier():
    body = filter_outline(51, 55.8)
    for y in (-HINGE_Y, HINGE_Y):
        body = body.fuse(rounded_plate(18, 28.05, y - 4.65, y + 4.65, 51, 55.8, 2))
    tap_points = RETAINER_POINTS + [(x, y + dy) for x, dy in TAB_SCREWS for y in (-HINGE_Y, HINGE_Y)]
    index_sockets = [cone(1.45, 0.25, 0.60, DETENT.x, y * 20.16, DETENT.z, Y * -y) for y in (-1, 1)]
    return cut(round_outline(body, 4.8), [*index_sockets, cylinder(49, 5, z=50.98),
                      cylinder(50.6, 3.25 + EPS, z=52.55),
                      *holes(tap_points, 1.65, 50.98, 55.82)])


def hinge_tab():
    body = rounded_plate(21.0, 29.15, -4.65, 4.65, 55.8, 59.5, 1.2)
    axial_bore = cylinder(2.7, 9.4, PIVOT.x, -4.7, PIVOT.z, Y)
    screw_centres = TAB_SCREWS
    # Relieve the upper outer corner that rotates below the camera plane.
    points = [V(x, -5, z) for x, z in ((27.8, 60), (31, 56.8), (31, 60), (27.8, 60))]
    clearance_chamfer = Part.Face(Part.makePolygon(points)).extrude(V(0, 10, 0))
    return cut(body, [clearance_chamfer, axial_bore, *holes(screw_centres, 2.2, 55.78, 59.52),
                      *(cone(3.9, 2.2, 0.85, x, y, 59.52, Z * -1) for x, y in screw_centres)])


def bearing():
    lower = rounded_plate(24.8, 48, -2.35, 2.35, 52.3, 56.3, 1.2)
    high = rounded_plate(24.8, 36.0, -2.35, 2.35, 55.9, 60.1, 1.2)
    base = lower.fuse(high)
    bore = cylinder(2.55, 4.9, PIVOT.x, -2.45, PIVOT.z, Y)
    parked_detent = PIVOT + App.Rotation(Y, -PARK).multVec(DETENT - PIVOT)
    detents = [cylinder(1.65, 4.9, p.x, -2.45, p.z, Y) for p in (DETENT, parked_detent)]
    return cut(base, [bore, *detents, cylinder(1.65, 1.25, PIVOT.x, 0, 58.95),
                      cylinder(2.5, 4.04, 44, 0, 52.28)])


def copy_at(shape, dx=0, dy=0, dz=0):
    result = shape.copy()
    result.translate(V(dx, dy, dz))
    return result


def sector(shape, index):
    result = shape.copy()
    result.rotate(V(), Z, 90 * index)
    return result


def swing(shape, angle, index):
    result = shape.copy()
    result.rotate(PIVOT, Y, -angle)
    return sector(result, index)


def top_ring():
    centres = [sector_vector(V(44, y, 0), s)
               for s in range(4) for y in (-SUPPORT_Y, SUPPORT_Y)]
    points = [(p.x, p.y) for p in centres]
    return cut(ring(92, 56.3, CAMERA_Z, POSTS),
               [*holes(points, 3.3, 56.28, 60.32), *holes(points, 6.1, 58.0, 60.32)])


def sector_vector(point, index):
    return App.Rotation(Z, 90 * index).multVec(point)


def filter_dummy():
    return cylinder(50, 3, z=52.66)


def shoulder_pin(y_sign):
    # Insert from outside each bracket until the outer end is flush.
    return cylinder(2.5, 9.65, PIVOT.x, y_sign * 25.25, PIVOT.z, Y * -y_sign)


def hardware():
    heads = holes(RETAINER_POINTS, 3.8, 57.1, 58.55)
    return Part.makeCompound(heads)


BASE = ring(88, 0, 4, POSTS, from_bottom=True)
TOP = top_ring()
POST = cut(cylinder(9, 52.3, z=4), [cylinder(3.3, 52.34, z=3.98)])
CARRIER = carrier()
RETAINER = cut(round_outline(filter_outline(55.8, 57.1), 1.3), [cylinder(49, 1.34, z=55.78), *holes(RETAINER_POINTS, 2.2, 55.78, 57.12)])
TAB = hinge_tab()
BEARING = bearing()
DUMMY = filter_dummy()

FABRICATION = (
    ("01_Socle", BASE, 1),
    ("02_Couronne_haute", TOP, 1),
    ("03_Entretoise", POST, 4),
    ("04_Porte_filtre", CARRIER, 4),
    ("05_Contre_bague", RETAINER, 4),
    ("06_Oreille_mobile", TAB, 8),
    ("07_Palier_fixe", BEARING, 8),
    ("08_Disque_factice", DUMMY, 4),
)

MECHANISM = (
    ("PorteFiltre", "Porte-filtre", CARRIER, (0.27, 0.55, 0.79)),
    ("Disque", "Disque factice Ø50 × 3", DUMMY, (0.94, 0.65, 0.24)),
    ("ContreBague", "Contre-bague", RETAINER, (0.35, 0.64, 0.84)),
    ("VisBague", "Têtes de vis M2", hardware(), (0.26, 0.28, 0.30)),
    ("OreilleG", "Oreille mobile gauche", copy_at(TAB, dy=-HINGE_Y), (0.35, 0.64, 0.84)),
    ("OreilleD", "Oreille mobile droite", copy_at(TAB, dy=HINGE_Y), (0.35, 0.64, 0.84)),
)
BASE_FRAME = [BASE, TOP, *[copy_at(POST, x, y) for x, y in POSTS]]
ALL_BEARINGS = [sector(copy_at(BEARING, dy=y), index)
                for index in range(4) for y in (-SUPPORT_Y, SUPPORT_Y)]
PINS = [sector(shoulder_pin(y), index)
        for index in range(4) for y in (-1, 1)]


def overlap(a, b):
    if not a.BoundBox.intersect(b.BoundBox):
        return 0
    return a.common(b).Volume


def pose_collisions(angle, index=0):
    parked = [swing(shape, PARK, other) for _, _, shape, _ in MECHANISM
              for other in range(4) if other != index]
    fixed = BASE_FRAME + ALL_BEARINGS + PINS + parked
    moving = [(name, swing(shape, angle, index)) for name, _, shape, _ in MECHANISM]
    for name, shape in moving:
        for obstacle_index, obstacle in enumerate(fixed):
            size = overlap(shape, obstacle)
            if size > 1e-5:
                yield name, obstacle_index, round(size, 5)


def verify():
    for name, shape, _ in FABRICATION:
        assert shape.isValid() and len(shape.Solids) == 1, name
    # Opening and screw/tool access before the camera gauge is installed.
    for sign in (-1, 1):
        insertion = cylinder(2.5, 9.7, PIVOT.x, sign * 25.27, PIVOT.z, Y * sign)
        assert not any(overlap(insertion, part) > 1e-5 for part in BASE_FRAME + ALL_BEARINGS)
        hex_driver = cylinder(3.0, 12, PIVOT.x, sign * SUPPORT_Y, 60.1)
        assert not any(overlap(hex_driver, part) > 1e-5 for part in BASE_FRAME + ALL_BEARINGS)
    structure = BASE_FRAME + ALL_BEARINGS + PINS
    for i, first in enumerate(structure):
        assert all(overlap(first, other) < 1e-5 for other in structure[i + 1:]), i
    parked = [swing(shape, PARK, other) for _, _, shape, _ in MECHANISM
              for other in range(1, 4)]
    for dz in range(0, 26):
        for name, _, shape, _ in MECHANISM:
            lifted = copy_at(shape, dz=dz)
            assert all(overlap(lifted, other) < 1e-5
                       for other in BASE_FRAME + ALL_BEARINGS + parked), (name, dz)
    poses = range(0, PARK + 1)
    envelope = cylinder(114, CAMERA_Z + 0.01, z=0)
    assert all(envelope.common(p).Volume >= p.Volume - 1e-4 for p in BASE_FRAME + ALL_BEARINGS + PINS)
    failures = []
    min_z = CAMERA_Z
    max_z = 0
    for angle in poses:
        for name, _, shape, _ in MECHANISM:
            bounds = swing(shape, angle, 0).optimalBoundingBox(False, False)
            min_z = min(min_z, bounds.ZMin)
            max_z = max(max_z, bounds.ZMax)
            assert math.hypot(max(abs(bounds.XMin), abs(bounds.XMax)),
                              max(abs(bounds.YMin), abs(bounds.YMax))) < 57, (angle, name)
        if min_z < 0 or max_z > CAMERA_Z - 0.35:
            failures.append((angle, "garde axiale insuffisante", min_z, max_z))
        for name, obstacle, volume in pose_collisions(angle):
            failures.append((angle, name, obstacle, volume))
    # Camera envelope starts at the nominal camera seating plane.
    gauge = cylinder(90, 26, z=CAMERA_Z)
    for angle in poses:
        for name, _, shape, _ in MECHANISM:
            size = overlap(swing(shape, angle, 0), gauge)
            if size > 1e-5:
                failures.append((angle, name, "gabarit caméra", round(size, 5)))
    if failures:
        print(f"{len(failures)} intersections:", failures[:15], failures[-20:], flush=True)
        raise ValueError("Mechanical clearance check failed")
    print(f"{len(poses)} poses verified; mobile Z = {min_z:.2f} to {max_z:.2f} mm", flush=True)


def obj(doc, group, name, label, shape, color, visible=True):
    feature = doc.addObject("Part::Feature", name)
    feature.Label = label
    feature.Shape = shape
    if group:
        group.addObject(feature)
    if App.GuiUp:
        feature.ViewObject.ShapeColor = color
        feature.ViewObject.DisplayMode = "Flat Lines"
        feature.ViewObject.Visibility = visible
    return feature


def group(doc, name, label):
    result = doc.addObject("App::DocumentObjectGroup", name)
    result.Label = label
    return result


def build_document(exploded=False):
    grey = (0.71, 0.75, 0.79)
    ferrite = (0.32, 0.35, 0.40)
    doc = App.newDocument("RASA11V3Eclate" if exploded else "RASA11V3Banc")
    doc.Label = "RASA 11 V3 — " + ("Montage éclaté" if exploded else "Banc manuel quatre filtres")
    doc.Comment = "Prototype de banc manuel. Unités : mm. Un filtre engagé, trois rangés."
    frame = group(doc, "Structure", "Structure")
    obj(doc, frame, "Socle", "Socle Ø112 / Ø88", BASE, grey)
    obj(doc, frame, "Couronne", "Couronne haute Ø112 / Ø92", copy_at(TOP, dz=40 if exploded else 0), grey)
    for i, (x, y) in enumerate(POSTS, 1):
        obj(doc, frame, f"Entretoise{i}", f"Entretoise {i} — Ø9 × 52,3", copy_at(POST, x, y), ferrite)
    for index in range(4):
        station = group(doc, f"Secteur{index+1}", f"Secteur {index+1}")
        angle = 0 if index == 0 or exploded else PARK
        radial = 36 if exploded else 0
        for sign, side in ((-1, "G"), (1, "D")):
            bearing_shape = sector(copy_at(BEARING, radial, sign * SUPPORT_Y, 24 if exploded else 0), index)
            pin_shape = sector(copy_at(shoulder_pin(sign), radial, sign * (15 if exploded else 0), 24 if exploded else 0), index)
            obj(doc, station, "Palier" + side, "Palier fixe " + side, bearing_shape, grey)
            obj(doc, station, "Axe" + side, "Axe lisse Ø2,5 " + side, pin_shape, ferrite)
        for name, label, shape, color in MECHANISM:
            if exploded:
                dz = {"PorteFiltre": 0, "Disque": 10, "ContreBague": 20,
                      "VisBague": 26, "OreilleG": 14, "OreilleD": 14}[name]
                part = sector(copy_at(shape, radial, dz=dz), index)
            else:
                part = swing(shape, angle, index)
            obj(doc, station, name, label, part, color)
    gauge = obj(doc, None, "GabaritCamera", "Gabarit caméra Ø90, appui à z = 60,3",
                cylinder(90, 26, z=CAMERA_Z), grey, visible=False)
    if App.GuiUp:
        gauge.ViewObject.Transparency = 78
    doc.recompute()
    return doc


def export():
    import FreeCADGui as Gui
    Gui.showMainWindow()
    for exploded, name in ((False, "RASA11-V3-Banc.FCStd"), (True, "RASA11-V3-Eclate.FCStd")):
        doc = build_document(exploded)
        view = Gui.activeDocument().activeView()
        view.viewAxonometric()
        view.fitAll()
        destination = ROOT / name
        doc.saveAs(str(destination))
        App.closeDocument(doc.Name)
        doc = App.openDocument(str(destination))
        assert sum(o.TypeId == "Part::Feature" for o in doc.Objects) == 47
        assert not doc.getObject("GabaritCamera").ViewObject.Visibility
        App.closeDocument(doc.Name)

    step = ROOT / "STEP"
    stl = ROOT / "STL-banc"
    step.mkdir(exist_ok=True)
    stl.mkdir(exist_ok=True)
    for name, original, _ in FABRICATION:
        shape = copy_at(original, dz=-original.BoundBox.ZMin)
        shape.exportStep(str(step / (name + ".step")))
        check = Part.read(str(step / (name + ".step")))
        assert check.isValid() and len(check.Solids) == 1
        mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.07,
                                      AngularDeflection=0.10, Relative=False)
        path = stl / (name + ".stl")
        mesh.write(str(path))
        assert Mesh.Mesh(str(path)).isSolid(), name
    print("Both FCStd documents reopened; 8 STEP solids and 8 closed STL meshes verified.", flush=True)


def main():
    if os.environ.get("RASA11_V3_MODE") == "export":
        export()
    else:
        verify()





