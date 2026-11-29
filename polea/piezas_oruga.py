#!/usr/bin/env python3
"""
Piezas definitivas para la oruga 00503-Z-200000 con correa 168XL:

1. Polea XL 7 dientes en PETG, 19 mm, SIN rebaje en los extremos (los rodillos
   pasan a no tener pestaña). Agujero en D para un buje metálico y dos agujeros
   de paso Ø2,7 para llegar a los prisioneros.
2. Buje de aluminio (o bronce) torneado: Ø6,0 × Ø4,0 H7 × 19, un plano a 2,45
   del eje (transmite el par al PETG) y dos roscas M2,5 a 90° (z = 5,4 y 13,6)
   que caen sobre los rebajes del eje. Los prisioneros roscan en metal.
3. Aro 206006 sin pestañas (Ø14,70 en todo el ancho), para los 3 rodillos.
4. Soporte de tensora 00503-Z-200007 impreso: 2,0 mm más corto arriba y con
   la cara cilíndrica del extremo de los dos brazos corrida 3 mm hacia la
   tensora, para que la correa no pueda salirse de costado.

Uso: python3 piezas_oruga.py <carpeta con las piezas .brep del STEP>
     (002 = soporte 00503-Z-200007, 058 = aro 206006 de la tensora)
"""
import json
import math
import sys
import cadquery as cq
from shapely.geometry import Point, box
from shapely import affinity
import generar_polea as g

OUT = "cad"
W = 19.0
Z_SCREWS = (W / 2 - 4.1, W / 2 + 4.1)
A1 = 32.25                     # prisionero del plano 1; el del plano 2 a +90°
ANGS = (A1, A1 + 90)
HUB_R, HUB_FLAT, CLR = 3.0, 2.45, 0.05
FLAT_ANG = A1 + 225            # plano del buje, opuesto a los dos prisioneros
ACCESS_D = 2.7
TAP25 = 2.05

# ensamble
YC, ZC = -0.6, -111.95         # centro de la polea tensora (soporte en posición CAD)
R_TIRE = 7.35
CUT = 2.0                      # rebaje del soporte


def d_shape(r, flat, ang):
    s = Point(0, 0).buffer(r, resolution=256).intersection(box(-10, -10, flat, 10))
    return affinity.rotate(s, ang, origin=(0, 0))


BORE_EPOXI = 4.1               # Ø del agujero: 0,05 mm por lado para el epoxi


def pulley():
    """Polea PETG, agujero redondo Ø4,1 (se pega al eje con epoxi) y dos
    agujeros Ø2,05 para roscar M2,5 que caen sobre los rebajes del eje."""
    prof = g.PROFILES["XL"]
    sec, Rp, Ro = g.pulley_section(prof, 7)
    body = cq.Workplane("XY").polyline(list(sec.exterior.coords)[:-1]).close().extrude(W)
    body = body.cut(cq.Workplane("XY").circle(BORE_EPOXI / 2).extrude(W))
    for ang, z in zip(ANGS, Z_SCREWS):
        a = math.radians(ang)
        body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(
            TAP25 / 2, 10, cq.Vector(0, 0, z), cq.Vector(math.cos(a), math.sin(a), 0))))
    return body, sec, Ro


def hub():
    outer = d_shape(HUB_R, HUB_FLAT, FLAT_ANG)
    h = cq.Workplane("XY").polyline(list(outer.exterior.coords)[:-1]).close().extrude(W)
    h = h.cut(cq.Workplane("XY").circle(2.0).extrude(W))
    for ang, z in zip(ANGS, Z_SCREWS):
        a = math.radians(ang)
        h = h.cut(cq.Workplane().add(cq.Solid.makeCylinder(
            TAP25 / 2, 6, cq.Vector(0, 0, z), cq.Vector(math.cos(a), math.sin(a), 0))))
    return h


def load(folder, k):
    from OCP.BRepTools import BRepTools
    from OCP.TopoDS import TopoDS_Shape
    from OCP.BRep import BRep_Builder
    s = TopoDS_Shape()
    BRepTools.Read_s(s, f"{folder}/{k:03d}.brep", BRep_Builder())
    return cq.Shape.cast(s)


WHEEL_W, WHEEL_D = 19.6, 14.70        # ancho y diámetro de la rueda (igual que el aro 206006 sin pestaña)
WHEEL_BORE, CB_D, CB_H = 6.0, 10.0, 4.5   # anillo central Ø6; abocardado Ø10 × 4,5 de cada lado


def wheel_local():
    """Rueda lisa en una pieza: Ø14,70 × 19,6, agujero Ø6 y abocardados Ø10 × 4,5
    en ambas caras. El anillo central (10,6 mm) es el tope axial de los rodamientos."""
    w = cq.Workplane("XY").circle(WHEEL_D / 2).extrude(WHEEL_W)
    w = w.cut(cq.Workplane("XY").circle(WHEEL_BORE / 2).extrude(WHEEL_W))
    w = w.cut(cq.Workplane("XY").circle(CB_D / 2).extrude(CB_H))
    w = w.cut(cq.Workplane("XY").workplane(offset=WHEEL_W - CB_H).circle(CB_D / 2).extrude(CB_H))
    w = w.faces(">Z or <Z").edges().chamfer(0.3)          # entrada de rodamientos y borde exterior
    return w.val()


def tire_flangeless(folder):
    """Devuelve el aro original y la rueda nueva ubicada en el ensamble (eje x, en la tensora)."""
    T = load(folder, 58)
    w = wheel_local().translate(cq.Vector(0, 0, -WHEEL_W / 2))
    w = w.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90).translate(cq.Vector(0, YC, ZC))
    return T, w


EXT = 3.0                      # alargue de los brazos hacia el lado de la tensora


def holder(folder):
    """Soporte 2,0 mm más corto arriba. Abajo, la cara cilíndrica del extremo
    de cada brazo (alrededor del eje de la tensora) se corre 3 mm hacia afuera:
    el brazo se alarga con sus mismos lados y el agujero del eje no se mueve."""
    H = load(folder, 2)
    keep = H.intersect(cq.Solid.makeBox(40, 30, 40, cq.Vector(-20, -15, -94.45 - CUT - 40)))
    out = keep
    CZ, R = -111.44, 8.0                                 # centro y radio de la cara cilíndrica (medidos)
    for sx in (1, -1):
        x0, x1 = (9.95, 15.05) if sx > 0 else (-15.05, -9.95)
        lowbox = cq.Solid.makeBox(x1 - x0, 40, CZ - (-130), cq.Vector(x0, -20, -130))
        A = keep.intersect(lowbox)                       # mitad inferior del extremo del brazo
        bb = A.BoundingBox()
        ybox = cq.Solid.makeBox(bb.xlen, bb.ylen, 60, cq.Vector(bb.xmin, bb.ymin, -150))   # planos laterales
        cyl = cq.Solid.makeCylinder(R, bb.xlen, cq.Vector(bb.xmin, 0, CZ), cq.Vector(1, 0, 0)).intersect(ybox)
        voids = cyl.cut(A)                               # agujero del eje y avellanado, en su lugar
        filler = cq.Solid.makeBox(bb.xlen, bb.ylen, EXT, cq.Vector(bb.xmin, bb.ymin, CZ - EXT))
        newA = A.fuse(cyl.translate(cq.Vector(0, 0, -EXT))).fuse(filler).cut(voids)
        print(f"  brazo x {bb.xmin:.2f}..{bb.xmax:.2f}: y {bb.ymin:.2f}..{bb.ymax:.2f}, vacíos {voids.Volume():.1f} mm3")
        out = out.cut(lowbox).fuse(newA)
    return H, keep, out.clean()


def main():
    folder = sys.argv[1]
    body, sec, Ro = pulley()
    h = hub()
    cq.exporters.export(body, f"{OUT}/polea_XL_7T_oruga_PETG.step")
    cq.exporters.export(body, f"{OUT}/polea_XL_7T_oruga_PETG.stl", tolerance=0.005, angularTolerance=0.1)
    T, T2 = tire_flangeless(folder)
    wl = wheel_local()
    cq.exporters.export(cq.Workplane().add(wl), f"{OUT}/rueda_lisa_D14.7_rodamientos_PETG.step")
    cq.exporters.export(cq.Workplane().add(wl), f"{OUT}/rueda_lisa_D14.7_rodamientos_PETG.stl", tolerance=0.01, angularTolerance=0.1)
    H, keep, Hg = holder(folder)
    z0 = Hg.BoundingBox().zmin
    Hl = Hg.translate(cq.Vector(0, 0, -z0))
    cq.exporters.export(cq.Workplane().add(Hl), f"{OUT}/00503-Z-200007_rebaje2.0_brazos3_PETG.step")
    cq.exporters.export(cq.Workplane().add(Hl), f"{OUT}/00503-Z-200007_rebaje2.0_brazos3_PETG.stl", tolerance=0.01, angularTolerance=0.1)

    # ---- verificaciones
    rep = {}
    # polea vs rodillo superior sin pestaña
    d = math.dist((0, 83.45), (-0.6, 69.95))
    rep["luz_polea_rodillo"] = round(d - R_TIRE - Ro, 3)
    # brazos alargados vs aro sin pestaña y correa en marcha
    rr = R_TIRE + 1.27 + 0.254
    belt2d = Point(YC, ZC).buffer(rr + 0.776, resolution=256).union(box(YC - rr - 0.776, ZC, YC + rr + 0.776, ZC + 30))
    belt2d = belt2d.difference(Point(YC, ZC).buffer(R_TIRE, resolution=256).union(box(YC - R_TIRE, ZC, YC + R_TIRE, ZC + 30)))
    bsolid = cq.Workplane("YZ").workplane(offset=-8.5).polyline(list(belt2d.exterior.coords)[:-1]).close().extrude(17)
    rep["soporte_vs_aro"] = round(Hg.intersect(T2).Volume(), 4)
    rep["soporte_vs_correa"] = round(Hg.intersect(bsolid.val()).Volume(), 4)
    bbz = Hg.BoundingBox()
    rep["soporte_z"] = [round(bbz.zmin, 2), round(bbz.zmax, 2)]
    rep["fondo_correa_z"] = round(ZC - rr - 0.776, 2)
    # recorrido del soporte con guías contra el resto del ensamble
    names = {}
    for line in open(f"{folder}/../nombres.txt"):
        k, n = line.split(" ", 1)
        names[int(k)] = n.strip()
    moving = {2, 3, 4, 45, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 14, 15, 16, 17, 95, 0, 1}
    others = {k: load(folder, k) for k in names if k not in moving}
    hits = {}
    for t in (-2.6, 0.0, 4.0, 5.27, 6.0):
        m = Hg.translate(cq.Vector(0, 0, t))
        hh = []
        for k, o in others.items():
            try:
                v = m.intersect(o).Volume()
            except Exception:
                v = 0
            if v > 1e-3:
                hh.append(f"{names[k]} {v:.2f}")
        hits[str(t)] = hh
    rep["recorrido"] = hits
    rep["soporte_alto"] = round(Hl.BoundingBox().zlen, 2)
    print(json.dumps(rep, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
