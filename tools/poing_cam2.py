"""Kamera Foto 1, kalibriert an Grundriss (fertighaus.de, 35,87 px/m im 800-px-Plan).
Ursprung: Außenecke Balkon/Terrassenstütze (Plan 40,465). u = Plan-x nach rechts, v = Plan-y nach oben."""
import numpy as np
S = 35.87
CU, CV, CH = -7.633, -11.248, 1.755
YAW = np.radians(43.1149)
F, CX, HOR = 2294.8, 960.0, 895.6
fw = np.array([np.sin(YAW), np.cos(YAW), 0]); rt = np.array([np.cos(YAW), -np.sin(YAW), 0]); up = np.array([0, 0, 1.])
C = np.array([CU, CV, CH])
def uv(px, py): return ((px - 40) / S, (465 - py) / S)
def proj(p):
    d = np.array(p) - C; z = d @ fw
    return CX + F * (d @ rt) / z, HOR - F * (d @ up) / z
def hit(x, y, axis, val):
    d = fw * F + rt * (x - CX) + up * (HOR - y); k = 'uvz'.index(axis)
    t = (val - C[k]) / d[k]; return C + t * d
if __name__ == '__main__':
    import sys; a = sys.argv[1:]
    for i in range(0, len(a), 4):
        print(a[i:i+4], np.round(hit(float(a[i]), float(a[i+1]), a[i+2], float(a[i+3])), 3))
