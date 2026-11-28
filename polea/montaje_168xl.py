#!/usr/bin/env python3
"""
Verifica si la correa 168XL (84 dientes, 426,72 mm primitivo) entra en la
oruga 00503-Z-200000 con la polea XL de 7 dientes, usando las cotas medidas
en el STEP del ensamble:

  polea motriz      eje en (y, z) = (0, 83,45)
  rodillo superior  (−0,6, 69,95)  Ø14,78 liso
  rodillo central   (−0,6, 3,45)   Ø14,78 liso
  polea tensora     (−0,6, −111,95) Ø14,78 lisa, sobre soporte con resortes
  tensor: sube 4,2 mm (soporte contra bastidor), baja 2,6 mm (perno en ranura)

Los dientes de la correa apoyan sobre los rodillos lisos: la línea
primitiva queda a (altura de diente + PLD) del rodillo.
"""
import math
from shapely.geometry import Point, MultiPoint
from shapely.ops import unary_union

R_ROLL = 14.78 / 2
Y_ROLL = -0.6
Z_TOP, Z_MID, Z_IDLER = 69.95, 3.45, -111.95
UP, DOWN = 4.2, 2.6

BELTS = {
    "MXL": dict(p=2.032, ht=0.51, pld=0.254, hs=1.14, Rp=15 * 2.032 / (2 * math.pi)),
    "XL": dict(p=5.08, ht=1.27, pld=0.254, hs=2.30, Rp=7 * 5.08 / (2 * math.pi)),
}


def path(b, dz=0.0, ext=0.0):
    """Largo primitivo del recorrido. dz: desplazamiento de la tensora
    (+ = sube, comprime). ext: radio extra en la motriz (para calzar)."""
    rr = R_ROLL + b["ht"] + b["pld"]
    circ = [Point(0, 83.45).buffer(b["Rp"] + ext, resolution=2048),
            Point(Y_ROLL, Z_TOP).buffer(rr, resolution=2048),
            Point(Y_ROLL, Z_MID).buffer(rr, resolution=2048),
            Point(Y_ROLL, Z_IDLER + dz).buffer(rr, resolution=2048)]
    return unary_union(circ).convex_hull.exterior.length


def wrap_drive(b):
    rr = R_ROLL + b["ht"] + b["pld"]
    d = math.hypot(0 - Y_ROLL, 83.45 - Z_TOP)
    # tangentes externas entre motriz (Rp) y rodillo superior (rr)
    ang_c = math.atan2(83.45 - Z_TOP, 0 - Y_ROLL)
    a = math.acos((rr - b["Rp"]) / d)
    # el abrazamiento es 2·(π − a) medido sobre la motriz, menos lo que cubre el rodillo
    return math.degrees(2 * (math.pi - a)) - 0.0, ang_c


for name, b in BELTS.items():
    L0 = path(b)
    print(f"{name}: largo en posición del CAD {L0:.2f} mm = {L0/b['p']:.2f} dientes")
    print(f"   tensora arriba (+{UP}): {path(b, UP):.2f}   abajo (−{DOWN}): {path(b, -DOWN):.2f}")

xl = BELTS["XL"]
L168 = 84 * 5.08
# posición de la tensora para la 168XL
lo, hi = -10, 10
for _ in range(60):
    mid = (lo + hi) / 2
    (lo, hi) = (mid, hi) if path(xl, mid) > L168 else (lo, mid)
print(f"\n168XL = {L168:.2f} mm: la tensora queda {lo:+.2f} mm respecto del CAD "
      f"(rango −{DOWN} … +{UP})")
print(f"Holgura disponible comprimiendo a tope: {L168 - path(xl, UP):+.2f} mm")
# para pasar la correa por encima de los dientes de la motriz sin sacarla hace falta
# que la correa 'abra' sobre la punta de los dientes: radio extra ~ altura de diente
for ext in (0.5, 1.27, 2.3):
    need = path(xl, UP, ext) - L168
    print(f"  calzar con {ext} mm de radio extra en la motriz: falta {need:+.2f} mm")
w, _ = wrap_drive(xl)
print(f"abrazamiento en la motriz (aprox.): {w:.0f}°")
