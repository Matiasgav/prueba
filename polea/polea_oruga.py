#!/usr/bin/env python3
"""
Polea XL 7 dientes ajustada al ensamble 00503-Z-200000 (oruga magnética).

Cotas tomadas del STEP:
  * eje Ø4 con dos rebajes a 90°, centrados a ±4,1 mm del centro de la
    correa (separación 8,2 mm). Rebaje en +y a x = −4,1 y en +z a x = +4,1:
    yendo de un prisionero al otro, el segundo está +90° (regla de la mano
    derecha alrededor de ese sentido).
  * rodillo superior a 13,51 mm del eje motriz, con pestañas Ø16,70 desde
    |x| = 8,4 mm. La polea de Ø10,81 las pisaría: se rebajan los extremos
    (|x| > 8,3) a Ø10,0.
  * correa de 17 mm centrada en x = 0.

Salidas en ./cad: polea_XL_7T_oruga.step/.stl y montaje_172XL.json (2D).
"""
import json
import math
import numpy as np
import cadquery as cq
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import generar_polea as g

OUT = "cad"
W = 19.0
SCREW_X = 4.1                       # mitad de la separación axial
Z_SCREWS = (W / 2 - SCREW_X, W / 2 + SCREW_X)
END_RELIEF = W / 2 - 8.3            # largo rebajado en cada extremo
D_RELIEF = 10.0
SC = dict(name="M2x2", d=2.0, tap=1.6, L=2.0, ch=0.21)

# ---- ensamble (plano y-z del STEP)
DRIVE = (0.0, 83.45)
R_ROLL = 7.35                       # banda de rodadura de los rodillos
FLANGE_R, FLANGE_X = 8.35, 8.4
ROLLERS = [(-0.6, 69.95), (-0.6, 3.45)]
IDLER = (-0.6, -111.95)
UP, DOWN = 4.2, 2.6


def pulley():
    prof = g.PROFILES["XL"]
    N, P = 7, 360 / 7
    sec, Rp, Ro = g.pulley_section(prof, N)
    ring = g.belt_ring(prof, N)
    best = None
    for a1 in np.arange(0, P, 0.25):
        angs = (a1, a1 + 90)
        thr = min(g.thread_len(sec, a, SC["tap"]) for a in angs)
        clash = max(g.screw_clash(ring, SC, a, 0.5) for a in angs)
        if clash < 0 and (best is None or thr > best[0]):
            best = (thr, a1, clash)
    thr, a1, clash = best
    angs = [a1, a1 + 90]
    body = cq.Workplane("XY").polyline(list(sec.exterior.coords)[:-1]).close().extrude(W)
    body = body.cut(cq.Workplane("XY").circle(g.BORE / 2).extrude(W))
    body = body.faces("<Z or >Z").edges(cq.selectors.RadiusNthSelector(0)).chamfer(0.3)
    relief = (cq.Workplane("XY").circle(Ro + 1).circle(D_RELIEF / 2).extrude(END_RELIEF))
    body = body.cut(relief).cut(relief.translate((0, 0, W - END_RELIEF)))
    for ang, z in zip(angs, Z_SCREWS):
        a = math.radians(ang)
        cyl = cq.Solid.makeCylinder(SC["tap"] / 2, 10, cq.Vector(0, 0, z),
                                    cq.Vector(math.cos(a), math.sin(a), 0))
        body = body.cut(cq.Workplane().add(cyl))
    cq.exporters.export(body, f"{OUT}/polea_XL_7T_oruga.step")
    cq.exporters.export(body, f"{OUT}/polea_XL_7T_oruga.stl", tolerance=0.005, angularTolerance=0.1)
    off = [((a - P / 2 + P / 2) % P) - P / 2 for a in angs]
    clash_09 = max(g.screw_clash(ring, SC, a, 0.92) for a in angs)
    return dict(angles=angs, z=Z_SCREWS, thread=round(thr, 2), clash_05=round(clash, 2),
                clash_09=round(clash_09, 2), sec=sec, Rp=Rp, Ro=Ro,
                tooth_off=[round(o, 2) for o in off])


def belt_path(Rp, rr, dz):
    circ = [Point(*DRIVE).buffer(Rp, resolution=1024)]
    circ += [Point(*c).buffer(rr, resolution=1024) for c in ROLLERS]
    circ.append(Point(IDLER[0], IDLER[1] + dz).buffer(rr, resolution=1024))
    return unary_union(circ).convex_hull


def main():
    pr = pulley()
    Rp, Ro = pr["Rp"], pr["Ro"]
    ht, pld, hs = 1.27, 0.254, 2.30
    rr = R_ROLL + ht + pld
    L = lambda dz: belt_path(Rp, rr, dz).exterior.length

    res = {}
    for teeth in (84, 85, 86):
        Lb = teeth * 5.08
        lo, hi = -15.0, 15.0
        for _ in range(60):
            mid = (lo + hi) / 2
            (lo, hi) = (mid, hi) if L(mid) > Lb else (lo, mid)
        slack_up = Lb - L(UP)
        res[f"{teeth * 2}XL"] = dict(teeth=teeth, L=round(Lb, 2), dz=round(lo, 2),
                                     fits=-DOWN <= lo <= UP, slack_max=round(slack_up, 2))
    # holgura necesaria para pasar la correa sobre los dientes de la motriz
    need_mount = belt_path(Rp + ht, rr, UP).exterior.length - L(UP)
    d = math.dist(DRIVE, ROLLERS[0])
    wrap = 180 + 2 * math.degrees(math.asin((rr - Rp) / d))
    gap_flange = d - FLANGE_R - D_RELIEF / 2
    gap_tire = d - R_ROLL - Ro

    print(f"prisioneros M2 a {pr['angles'][0]:.2f}° y {pr['angles'][1]:.2f}° en z = "
          f"{Z_SCREWS[0]:.1f} y {Z_SCREWS[1]:.1f}; a {pr['tooth_off']}° del centro de diente")
    print(f"rosca útil {pr['thread']} mm; luz con la correa: rebaje 0,5 -> {-pr['clash_05']} mm, "
          f"rebaje 0,9 -> {-pr['clash_09']} mm")
    print(f"distancia motriz-rodillo {d:.3f}; luz extremos Ø{D_RELIEF} a pestaña {gap_flange:.2f} mm; "
          f"luz dientes a banda del rodillo {gap_tire:.2f} mm")
    print(f"abrazamiento en la motriz {wrap:.0f}° -> {wrap / (360 / 7):.1f} dientes")
    for k, v in res.items():
        print(f"{k}: L {v['L']} -> tensora {v['dz']:+.2f} mm (entra: {v['fits']}); "
              f"comprimiendo a tope sobra {v['slack_max']:+.2f} mm")
    print(f"para pasarla sobre los dientes de la motriz hacen falta ~{need_mount:.1f} mm de largo extra")

    # datos 2D para el visor (plano y-z)
    def ring_poly(dz):
        P = belt_path(Rp, rr, dz)
        return P, P.buffer(hs - ht - pld, resolution=96), P.buffer(-pld, resolution=96)
    shapes = {}
    for key, dz in (("trabajo", res["172XL"]["dz"]), ("comprimido", UP)):
        P, o, i = ring_poly(dz)
        shapes[key] = dict(dz=dz, pitch=[[round(x, 2), round(y, 2)] for x, y in P.simplify(0.02).exterior.coords],
                           outer=[[round(x, 2), round(y, 2)] for x, y in o.simplify(0.02).exterior.coords],
                           inner=[[round(x, 2), round(y, 2)] for x, y in i.simplify(0.02).exterior.coords])
    sec = pr["sec"]
    data = dict(drive=DRIVE, rollers=ROLLERS, idler=IDLER, r_roll=R_ROLL, flange_r=FLANGE_R,
                up=UP, down=DOWN, wrap=round(wrap), teeth_wrap=round(wrap / (360 / 7), 1),
                section=[[round(x + DRIVE[0], 3), round(y + DRIVE[1], 3)] for x, y in sec.simplify(0.003).exterior.coords],
                belts=res, shapes=shapes, need_mount=round(need_mount, 1),
                gap_flange=round(gap_flange, 2), gap_tire=round(gap_tire, 2),
                screws=dict(angles=pr["angles"], z=Z_SCREWS, thread=pr["thread"],
                            gap05=-pr["clash_05"], gap09=-pr["clash_09"]))
    with open(f"{OUT}/montaje_172XL.json", "w") as fh:
        json.dump(data, fh, separators=(",", ":"))


if __name__ == "__main__":
    main()
