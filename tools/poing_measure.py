"""Pixel aus Foto 1 → 3D-Punkt auf einer Ebene (Kamera wie blender/poing_cam.py).
Aufruf: py -3.12 tools/poing_measure.py x y u|v|z wert   (mehrere Quadrupel möglich)
Ebene u=const (linke Fassade, läuft in v), v=const (rechte Fassade, läuft in u), z=const (Boden/Decke)."""
import math, sys
F, CX, HOR = 2163.0, 960.0, 855.0
C = (-8.395, -10.57, 2.45)
yaw = math.radians(42.75)
fw = (math.sin(yaw), math.cos(yaw), 0.0)
rt = (math.cos(yaw), -math.sin(yaw), 0.0)

def ray(x, y):
    return tuple(fw[i] * F + rt[i] * (x - CX) + (0, 0, 1)[i] * (HOR - y) for i in range(3))

def hit(x, y, axis, val):
    d = ray(x, y); k = 'uvz'.index(axis)
    t = (val - C[k]) / d[k]
    return tuple(round(C[i] + t * d[i], 3) for i in range(3))

def proj(p):
    d = [p[i] - C[i] for i in range(3)]
    z = sum(d[i] * fw[i] for i in range(3))
    return (round(CX + F * sum(d[i] * rt[i] for i in range(3)) / z, 1), round(HOR - F * d[2] / z, 1))

if __name__ == '__main__':
    a = sys.argv[1:]
    for i in range(0, len(a), 4):
        x, y, ax, v = float(a[i]), float(a[i + 1]), a[i + 2], float(a[i + 3])
        print(f'({x:.0f},{y:.0f}) {ax}={v} ->', hit(x, y, ax, v))
