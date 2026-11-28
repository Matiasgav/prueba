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
UP, DOWN = 4.0, 2.6
UP_NEW = 6.0                        # con el soporte impreso 2,0 mm más corto


M25 = dict(name="M2,5x2,5", d=2.5, tap=2.05, L=2.5, ch=0.25)
M3UP = dict(name="M3x3", d=3.0, tap=2.5, L=3.0, ch=0.30)   # mejora: rebajes a 1,2 mm
POCKET = 0.92                       # profundidad del rebaje en el CAD
POCKET_UP = 1.2


def pulley():
    """Tres prisioneros M2,5x2,5 por plano. Uno sobre el rebaje del eje
    (traba el giro) y dos centrados en dientes a ~120° sobre el eje redondo
    (aprietan el eje contra el del rebaje y suman roce). El agujero del
    rebaje se puede pasar a M3 si el rebaje se profundiza a 1,2 mm."""
    prof = g.PROFILES["XL"]
    N = 7
    P = 360 / N
    sec, Rp, Ro = g.pulley_section(prof, N)
    ring = g.belt_ring(prof, N)
    best = None
    for a1 in np.arange(0, P, 0.25):
        angs = (a1, a1 + 90)
        if max(g.screw_clash(ring, M25, a, 0.75) for a in angs) > -0.05:
            continue
        if max(g.screw_clash(ring, M3UP, a, POCKET_UP) for a in angs) > -0.05:
            continue
        thr = min(g.thread_len(sec, a, M3UP["tap"]) for a in angs)
        if best is None or thr > best[0]:
            best = (thr, a1)
    a1 = best[1]
    teeth = [P / 2 + k * P for k in range(N)]
    holes = []
    for A, z in ((a1, Z_SCREWS[0]), (a1 + 90, Z_SCREWS[1])):
        holes.append(dict(screw=M25, ang=A, z=z, flat=POCKET, role="rebaje"))
        # dos dientes a cada lado, lo más cerca posible de A ± 120°
        for side in (+1, -1):
            t = min(teeth, key=lambda t: abs(((t - (A + side * 120)) + 180) % 360 - 180))
            holes.append(dict(screw=M25, ang=t, z=z, flat=0.0, role="diente"))
    for h in holes:
        h["thread"] = round(g.thread_len(sec, h["ang"], h["screw"]["tap"]), 2)
        h["gap"] = round(-g.screw_clash(ring, h["screw"], h["ang"], h["flat"]), 2)
        h["gap05"] = round(-g.screw_clash(ring, h["screw"], h["ang"], 0.5 if h["flat"] else 0.0), 2)
        h["gap_m3"] = round(-g.screw_clash(ring, M3UP, h["ang"], POCKET_UP), 2) if h["flat"] else None
        h["gap20"] = round(-g.screw_clash(ring, dict(h["screw"], L=2.0), h["ang"], h["flat"]), 2)
        h["thread_m3"] = round(g.thread_len(sec, h["ang"], M3UP["tap"]), 2) if h["flat"] else None
    def build(pocket_tap):
        body = cq.Workplane("XY").polyline(list(sec.exterior.coords)[:-1]).close().extrude(W)
        body = body.cut(cq.Workplane("XY").circle(g.BORE / 2).extrude(W))
        body = body.faces("<Z or >Z").edges(cq.selectors.RadiusNthSelector(0)).chamfer(0.3)
        relief = (cq.Workplane("XY").circle(Ro + 1).circle(D_RELIEF / 2).extrude(END_RELIEF))
        body = body.cut(relief).cut(relief.translate((0, 0, W - END_RELIEF)))
        for h in holes:
            a = math.radians(h["ang"])
            tap = pocket_tap if h["role"] == "rebaje" else h["screw"]["tap"]
            cyl = cq.Solid.makeCylinder(tap / 2, 10, cq.Vector(0, 0, h["z"]),
                                        cq.Vector(math.cos(a), math.sin(a), 0))
            body = body.cut(cq.Workplane().add(cyl))
        return body
    bodyA = build(M25["tap"])
    bodyB = build(M3UP["tap"])
    for tag, bd in (("A_M2.5", bodyA), ("B_M3", bodyB)):
        cq.exporters.export(bd, f"{OUT}/polea_XL_7T_oruga_{tag}.step")
        cq.exporters.export(bd, f"{OUT}/polea_XL_7T_oruga_{tag}.stl", tolerance=0.005, angularTolerance=0.1)
    body = bodyB
    for h in holes:
        print(f"  {h['screw']['name']:7s} z={h['z']:.1f} ángulo {h['ang'] % 360:6.2f}° ({h['role']}): "
              f"rosca {h['thread']} mm, luz {h['gap']} mm (rebaje 0,5: {h['gap05']}; limado a 2,0: {h["gap20"]}; "
              f"M3x3 con rebaje 1,2: {h['gap_m3']} rosca {h['thread_m3']})")
    m3 = [h for h in holes if h["role"] == "rebaje"]
    return dict(angles=[h["ang"] for h in m3], z=Z_SCREWS, thread=min(h["thread"] for h in m3),
                clash_05=-min(h["gap05"] for h in m3), clash_09=-min(h["gap"] for h in m3),
                holes=[dict(name=h["screw"]["name"], ang=round(h["ang"] % 360, 2), z=h["z"], role=h["role"],
                            thread=h["thread"], gap=h["gap"], gap05=h["gap05"], gap20=h["gap20"],
                            gap_m3=h["gap_m3"], thread_m3=h["thread_m3"]) for h in holes],
                holes_raw=holes, body=body,
                sec=sec, Rp=Rp, Ro=Ro, tooth_off=[0, 0])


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
                                     fits=-DOWN <= lo <= UP, slack_max=round(slack_up, 2),
                                     fits_new=-DOWN <= lo <= UP_NEW, slack_new=round(Lb - L(UP_NEW), 2))
    # holgura necesaria para pasar la correa sobre los dientes de la motriz
    need_mount = belt_path(Rp + ht, rr, UP).exterior.length - L(UP)
    d = math.dist(DRIVE, ROLLERS[0])
    wrap = 180 + 2 * math.degrees(math.asin((rr - Rp) / d))
    gap_flange = d - FLANGE_R - D_RELIEF / 2
    gap_tire = d - R_ROLL - Ro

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
    for key, dz in (("trabajo", res["168XL"]["dz"]), ("comprimido", UP_NEW)):
        P, o, i = ring_poly(dz)
        shapes[key] = dict(dz=dz, pitch=[[round(x, 2), round(y, 2)] for x, y in P.simplify(0.02).exterior.coords],
                           outer=[[round(x, 2), round(y, 2)] for x, y in o.simplify(0.02).exterior.coords],
                           inner=[[round(x, 2), round(y, 2)] for x, y in i.simplify(0.02).exterior.coords])
    sec = pr["sec"]
    data = dict(drive=DRIVE, rollers=ROLLERS, idler=IDLER, r_roll=R_ROLL, flange_r=FLANGE_R,
                up=UP, up_new=UP_NEW, down=DOWN, wrap=round(wrap), teeth_wrap=round(wrap / (360 / 7), 1),
                section=[[round(x + DRIVE[0], 3), round(y + DRIVE[1], 3)] for x, y in sec.simplify(0.003).exterior.coords],
                belts=res, shapes=shapes, need_mount=round(need_mount, 1),
                gap_flange=round(gap_flange, 2), gap_tire=round(gap_tire, 2),
                screws=dict(angles=pr["angles"], z=Z_SCREWS, thread=pr["thread"],
                            gap05=-pr["clash_05"], gap09=-pr["clash_09"], holes=pr["holes"]),
                holder_cut=2.0, travel_new=6.0)
    with open(f"{OUT}/montaje_172XL.json", "w") as fh:
        json.dump(data, fh, separators=(",", ":"))


if __name__ == "__main__":
    main()
