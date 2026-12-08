"""Kamera eines Außenfotos an bekannte 3D-Punkte (u, v, z) anpassen (Shift-Objektiv, Senkrechte senkrecht).
obs: Liste ((x, y|None), (u, v, z|None)) – y None = nur senkrechte Kante, z None = nur x."""
import numpy as np
from lm import lm

def P(p, X):
    cu, cv, h, yaw, F, hor = p
    fw = np.array([np.sin(yaw), np.cos(yaw), 0]); rt = np.array([np.cos(yaw), -np.sin(yaw), 0])
    d = np.array(X, float) - np.array([cu, cv, h]); z = d @ fw
    return np.array([640 + F * (d @ rt) / z, hor - F * d[2] / z]), z

def fit(obs, p0, cx=640):
    def res(p):
        r = []
        for (x, y), X in obs:
            q, z = P(p, (X[0], X[1], X[2] if X[2] is not None else 0))
            r.append(q[0] - x)
            if y is not None and X[2] is not None:
                r.append(q[1] - y)
        return np.array(r)
    p = lm(res, p0)
    return p, res(p)

def hit(p, x, y, axis, val):
    cu, cv, h, yaw, F, hor = p
    fw = np.array([np.sin(yaw), np.cos(yaw), 0]); rt = np.array([np.cos(yaw), -np.sin(yaw), 0])
    d = fw * F + rt * (x - 640) + np.array([0, 0, 1.]) * (hor - y); C = np.array([cu, cv, h])
    k = 'uvz'.index(axis); t = (val - C[k]) / d[k]; return np.round(C + t * d, 2)
