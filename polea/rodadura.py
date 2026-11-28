#!/usr/bin/env python3
"""
Altura del módulo de tracción sobre la superficie y su oscilación al rodar.

Los tres rodillos lisos (Ø14,70, centros en z = 69,95 / 3,45 / −106,68 con
la 168XL en marcha) apoyan sobre los dientes del tramo inferior de la correa,
que está apoyada por el dorso sobre el acero. Un rodillo liso no rueda sobre
una superficie continua: pasa de punta de diente a punta de diente y baja en
el hueco entre dientes. Se calcula:

  h(u): altura del centro del rodillo sobre el acero en función de la
        posición u de la correa (envolvente del círculo sobre el perfil).
  módulo: cuerpo rígido apoyado en los 3 rodillos, empujado contra la
        superficie por los imanes (centro de fuerza en z = 3,45, el rodillo
        central). Descansa sobre los apoyos más altos: se calcula la altura
        en el centro y el cabeceo.

No se considera la deformación de la goma de los dientes (la reduce).
Salida: cad/rodadura.json para el visor.
"""
import json
import math
import numpy as np
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union

R = 7.35
Z_ROLL = [69.95, 3.45, -111.95 + 5.27]     # rodillo superior, central, tensora (168XL en marcha)
Z_CM = 3.45                                 # centro de la fuerza de los imanes

BELTS = {
    # p: paso, hs: espesor total, ht: altura de diente, s: ancho de diente en la base,
    # beta: semiángulo del flanco, rt/rr: radios de punta y de raíz
    "MXL": dict(p=2.032, hs=1.14, ht=0.51, s=1.14, beta=20, rt=0.13, rr=0.13),
    "XL": dict(p=5.08, hs=2.30, ht=1.27, s=2.57, beta=25, rt=0.38, rr=0.38),
}


def profile(b, n=40):
    """Contorno superior de la correa (dientes hacia arriba, dorso en y = 0)."""
    land = b["hs"] - b["ht"]
    tip = b["hs"]
    wb = b["s"] / 2
    wt = wb - b["ht"] * math.tan(math.radians(b["beta"]))
    parts = [box(-n * b["p"], 0, n * b["p"], land)]
    for k in range(-n, n + 1):
        c = k * b["p"]
        t = Polygon([(c - wb - 1, land - 1), (c + wb + 1, land - 1), (c + wt, tip), (c - wt, tip)])
        t = t.intersection(box(c - wb, land - 1, c + wb, tip))
        t = Polygon([(c - wb, land), (c + wb, land), (c + wt, tip), (c - wt, tip)])
        t = t.buffer(-b["rt"], join_style=1).buffer(b["rt"], join_style=1)   # punta redondeada
        parts.append(t)
    belt = unary_union(parts)
    belt = belt.buffer(b["rr"], join_style=1).buffer(-b["rr"], join_style=1)  # raíz redondeada
    return belt.segmentize(0.01)


def h_curve(b, npts=400):
    """Altura del centro del rodillo sobre el acero para u en un paso."""
    belt = profile(b)
    pts = np.array([c for c in belt.exterior.coords if c[1] > 1e-6])
    us = np.linspace(0, b["p"], npts, endpoint=False)
    hs = []
    for u in us:
        sel = pts[np.abs(pts[:, 0] - u) < R]
        dy = np.sqrt(R ** 2 - (sel[:, 0] - u) ** 2)
        hs.append((sel[:, 1] + dy).max())
    return us, np.array(hs)


def module_motion(b, us, hs, travel=None):
    p = b["p"]
    travel = travel or 3 * p
    f = lambda u: np.interp(u % p, us, hs, period=p)
    U = np.linspace(0, travel, 600)
    H, TILT = [], []
    for u in U:
        c = [f(u + z) for z in Z_ROLL]
        best = None
        # recta apoyada en dos rodillos, por encima del tercero; la de menor altura en Z_CM
        for i in range(3):
            for j in range(i + 1, 3):
                m = (c[j] - c[i]) / (Z_ROLL[j] - Z_ROLL[i])
                y = lambda z: c[i] + m * (z - Z_ROLL[i])
                if all(y(Z_ROLL[k]) >= c[k] - 1e-9 for k in range(3)):
                    hc = y(Z_CM)
                    if best is None or hc < best[0]:
                        best = (hc, m)
        H.append(best[0])
        TILT.append(math.degrees(math.atan(best[1])))
    return U, np.array(H), np.array(TILT)


def main():
    out = {}
    for name, b in BELTS.items():
        us, hs = h_curve(b)
        U, H, TILT = module_motion(b, us, hs)
        drop = hs.max() - hs.min()
        out[name] = dict(
            p=b["p"], hs=b["hs"], ht=b["ht"],
            roll_top=round(hs.max(), 4), roll_drop=round(drop, 4),
            module_mean=round(H.mean(), 4), module_min=round(H.min(), 4), module_max=round(H.max(), 4),
            module_osc=round(H.max() - H.min(), 4), tilt_max=round(np.abs(TILT).max(), 4),
            curve=dict(u=[round(x, 4) for x in us[::4]], h=[round(x, 4) for x in hs[::4]]),
            motion=dict(u=[round(x, 3) for x in U[::3]], h=[round(x, 4) for x in H[::3]],
                        tilt=[round(x, 4) for x in TILT[::3]]),
        )
        print(f"{name}: rodillo sobre punta de diente a {hs.max():.3f} mm del acero; "
              f"baja {drop:.3f} mm en el hueco entre dientes")
        print(f"     módulo: altura media {H.mean():.3f}, oscila {H.max() - H.min():.3f} mm "
              f"({H.min():.3f}…{H.max():.3f}), cabeceo máx {np.abs(TILT).max():.4f}°")
    d = out["XL"]["module_mean"] - out["MXL"]["module_mean"]
    out["delta_mean"] = round(d, 3)
    print(f"Con XL el módulo queda en promedio {d:.2f} mm más alto que con MXL")
    with open("cad/rodadura.json", "w") as fh:
        json.dump(out, fh, separators=(",", ":"))


if __name__ == "__main__":
    main()
