"""Planar work and placements used by the V6 mechanical modules."""
import math
import FreeCAD as App
from generer_v3 import V, X, Y, Z, rounded_plate, sector

def rz(x, z):
    return V(x, 0, z)

def polar(radius, angle):
    angle = math.radians(angle)
    return rz(radius * math.cos(angle), radius * math.sin(angle))

def angle_xz(vector):
    return math.degrees(math.atan2(vector.z, vector.x))

def rotated(shape, center, angle):
    result = shape.copy()
    result.rotate(center, Y, -angle)
    return result

def plate_xz(x0, x1, z0, z1, y0, y1, radius):
    plate = rounded_plate(x0, x1, -z1, -z0, y0, y1, radius)
    plate.rotate(V(), X, -90)
    return plate


def sector_vector(point, index):
    return App.Rotation(Z,90*index).multVec(point)
