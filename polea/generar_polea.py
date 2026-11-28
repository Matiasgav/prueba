#!/usr/bin/env python3
"""
Polea dentada de emergencia: eje Ø4, 2 prisioneros a 120°, separados 10 mm
en dirección axial (simétricos respecto del plano medio), sin pestañas,
ancho de cara 19 mm.  Perfiles XL (paso 5,08) y HTD 5M (paso 5).

El perfil del diente de la polea se obtiene por GENERACIÓN: una cremallera
cuyo diente es el de la correa (más holgura) rueda sin deslizar sobre la
circunferencia primitiva y se resta del disco exterior. Así trabaja la
fresa madre y es la única forma correcta de obtener el hueco con tan pocos
dientes (7), muy por debajo del mínimo de catálogo.

Después se envuelve la correa sobre la polea con 170° de abrazamiento
(flexión pura alrededor de la línea primitiva = cordones) y se mide la
interferencia y la holgura mínima.

Salidas en ./cad : STEP + STL de cada variante, y datos.json para el visor.
"""
import json, math
import numpy as np
import shapely
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity
import cadquery as cq

OUT = "cad"
WIDTH = 19.0           # ancho de cara
BORE = 4.0             # eje
SCREW_Z = (WIDTH / 2 - 5.0, WIDTH / 2 + 5.0)   # 10 mm entre sí, simétricos
WRAP = 170.0           # abrazamiento


# ----------------------------------------------------------------------------
# Perfiles de diente de correa en coordenadas de la correa:
#   u = a lo largo de la correa, d = profundidad medida desde la LÍNEA
#   PRIMITIVA hacia la polea (positiva hacia el centro).
# ----------------------------------------------------------------------------
def tooth_xl(pld, c=0.0, extra_depth=0.0):
    """Diente XL (ISO 5296): 2β = 50°, ht = 1,27, s = 2,57 en la base,
    radio de raíz 0,38 y de punta 0,38.  c = holgura de flanco (offset),
    extra_depth = profundidad adicional (solo para la herramienta)."""
    ht, s, half = 1.27, 2.57, math.radians(25)
    land = pld
    tip = land + ht + extra_depth
    wb = s / 2 + c / math.cos(half)
    wt = wb - (tip - land) * math.tan(half)
    trap = Polygon([(-wb - 3 * math.tan(half), land - 3), (wb + 3 * math.tan(half), land - 3),
                    (wt, tip), (-wt, tip)])
    # redondeo de punta 0.38
    trap = trap.buffer(-0.38, join_style=1).buffer(0.38, join_style=1)
    # radio de raíz 0.38 (material añadido en la unión con el dorso)
    body = trap.union(box(-10, land - 3, 10, land))
    body = body.buffer(0.38, join_style=1).buffer(-0.38, join_style=1)
    return body.intersection(box(-10, land - 0.0001 - 1.0, 10, tip + 1)).difference(
        box(-10, land - 2, 10, land))


def tooth_5m(pld, c=0.0, extra_depth=0.0):
    """Diente HTD 5M aproximado: altura 2,06, punta circular R1,50 centrada
    a 0,56 de la cara de apoyo, radios de raíz 0,43."""
    ht, R = 2.06, 1.50
    land = pld
    cy = land + ht - R
    circ = Point(0, cy).buffer(R + c, resolution=64)
    if extra_depth > 0:
        circ = unary_union([circ, affinity.translate(circ, 0, extra_depth),
                            box(-(R + c), cy, R + c, cy + extra_depth)])
    body = unary_union([circ, box(-10, land - 3, 10, land)])
    body = body.buffer(0.43, join_style=1).buffer(-0.43, join_style=1)
    return body.difference(box(-10, land - 3, 10, land))


PROFILES = {
    "XL": dict(p=5.08, pld=0.254, hs=2.30, ht=1.27, tooth=tooth_xl,
               c_tool=0.06, depth_tool=0.25, min_teeth=10, belt_w=17.0),
    "5M": dict(p=5.00, pld=0.5715, hs=3.80, ht=2.06, tooth=tooth_5m,
               c_tool=0.06, depth_tool=0.12, min_teeth=14, belt_w=15.0),
}


def pulley_section(prof, N):
    p, pld = prof["p"], prof["pld"]
    Rp = N * p / (2 * math.pi)
    Ro = Rp - pld
    tool = prof["tooth"](pld, c=prof["c_tool"], extra_depth=prof["depth_tool"])
    # cremallera: línea primitiva tangente a Rp, diente apuntando al centro.
    # en coordenadas de la polea:  y = Rp - d,  x = u
    tool_xy = affinity.scale(tool, 1, -1, origin=(0, 0))
    tool_xy = affinity.translate(tool_xy, 0, Rp)
    cuts = []
    phimax = 2 * math.pi / N * 0.9
    for phi in np.linspace(-phimax, phimax, 241):
        t = affinity.translate(tool_xy, -Rp * phi, 0)
        t = affinity.rotate(t, -phi, origin=(0, 0), use_radians=True)
        cuts.append(t)
    groove = shapely.union_all([c.buffer(0) for c in cuts], grid_size=1e-5)
    disk = Point(0, 0).buffer(Ro, resolution=256)
    sec = disk
    for k in range(N):
        # hueco k centrado en ángulo 90° + k·360/N  (el generado está en +Y)
        sec = sec.difference(affinity.rotate(groove, k * 360 / N, origin=(0, 0)))
    sec = affinity.rotate(sec, -90, origin=(0, 0))     # hueco 0 en +X (0°)
    sec = sec.simplify(0.002)
    return sec, Rp, Ro


def drilled_section(prof, N, D, pcd):
    """Huecos hechos con broca: N agujeros Ø D en una circunferencia Ø pcd,
    taladrados en una barra más gruesa que luego se tornea al exterior.
    El hueco 0 queda en 0° (igual que el perfil generado)."""
    Rp = N * prof["p"] / (2 * math.pi)
    Ro = Rp - prof["pld"]
    sec = Point(0, 0).buffer(Ro, resolution=256)
    hole = Point(pcd / 2, 0).buffer(D / 2, resolution=64)
    for k in range(N):
        sec = sec.difference(affinity.rotate(hole, k * 360 / N, origin=(0, 0)))
    return sec, Rp, Ro


def belt_polygon_local(prof, n_teeth, s0):
    """Correa recta en coordenadas (s, d)."""
    p, pld, hs, ht = prof["p"], prof["pld"], prof["hs"], prof["ht"]
    back = pld - (hs - ht)        # dorso: hs es el espesor total (dientes incluidos)
    tooth = prof["tooth"](pld)
    parts = [box(s0, back, s0 + n_teeth * p, pld)]
    for k in range(n_teeth):
        sc = s0 + (k + 0.5) * p
        parts.append(affinity.translate(tooth, sc, 0))
    poly = unary_union(parts).intersection(box(s0, back - 1, s0 + n_teeth * p, pld + ht + 1))
    return poly


def wrap_map(Rp, th_a, th_b):
    sa, sb = Rp * th_a, Rp * th_b

    def f(s, d):
        if s < sa:
            th = th_a
            P = np.array([Rp * math.cos(th), Rp * math.sin(th)])
            T = np.array([-math.sin(th), math.cos(th)])
            n = np.array([math.cos(th), math.sin(th)])
            return P + (s - sa) * T - d * n
        if s > sb:
            th = th_b
            P = np.array([Rp * math.cos(th), Rp * math.sin(th)])
            T = np.array([-math.sin(th), math.cos(th)])
            n = np.array([math.cos(th), math.sin(th)])
            return P + (s - sb) * T - d * n
        th = s / Rp
        r = Rp - d
        return np.array([r * math.cos(th), r * math.sin(th)])
    return f


def map_polygon(poly, f, seg=0.04):
    poly = poly.segmentize(seg)
    ext = [tuple(f(x, y)) for x, y in poly.exterior.coords]
    return Polygon(ext).buffer(0)


def wrapped_belt(prof, N, span=22.0):
    p = prof["p"]
    Rp = N * p / (2 * math.pi)
    # abrazamiento centrado en -90° (abajo); ramales suben hacia la otra polea
    th_mid = -math.pi / 2
    th_a = th_mid - math.radians(WRAP) / 2
    th_b = th_mid + math.radians(WRAP) / 2
    f = wrap_map(Rp, th_a, th_b)
    # dientes de correa centrados en s = k·p  ↔  huecos en θ = k·360/N
    s_start = Rp * th_a - span
    k0 = math.floor(s_start / p)
    s0 = (k0 - 0.5) * p
    s_end = Rp * th_b + span
    n = int(math.ceil((s_end - s0) / p))
    local = belt_polygon_local(prof, n, s0)
    belt = map_polygon(local, f)
    centers = [s0 + (k + 0.5) * p for k in range(n)]
    engaged = [c for c in centers if Rp * th_a <= c <= Rp * th_b]
    return belt, Rp, th_a, th_b, len(engaged)


def mesh_check(sec, belt):
    inter = sec.intersection(belt).area
    gap = sec.distance(belt) if inter < 1e-6 else 0.0
    return inter, gap


# ----------------------------------------------------------------------------
# Sólido 3D
# ----------------------------------------------------------------------------
def solid_from_section(sec, screw):
    pts = list(sec.exterior.coords)[:-1]
    wp = cq.Workplane("XY").polyline(pts).close().extrude(WIDTH)
    bore = cq.Workplane("XY").circle(BORE / 2).extrude(WIDTH)
    body = wp.cut(bore)
    # chaflanes del agujero 0.3
    body = body.faces("<Z or >Z").edges(cq.selectors.RadiusNthSelector(0)).chamfer(0.3)
    d_tap = screw["tap"]
    for ang, z in zip(screw["angles"], SCREW_Z):
        a = math.radians(ang)
        direction = cq.Vector(math.cos(a), math.sin(a), 0)
        cyl = cq.Solid.makeCylinder(d_tap / 2, 10, cq.Vector(0, 0, z), direction)
        body = body.cut(cq.Workplane().add(cyl))
    return body


def screw_solid(screw, ang, z, shaft_flat=0.0):
    """Prisionero (tornillo sin cabeza) apoyado sobre el eje (r = 2 - flat)."""
    a = math.radians(ang)
    direction = cq.Vector(math.cos(a), math.sin(a), 0)
    r0 = BORE / 2 - shaft_flat
    start = cq.Vector(r0 * math.cos(a), r0 * math.sin(a), z)
    return cq.Solid.makeCylinder(screw["d"] / 2, screw["L"], start, direction), r0 + screw["L"]


def tess(shape, tol=0.01):
    v, t = shape.tessellate(tol, 0.2)
    return [round(c, 3) for p in v for c in (p.x, p.y, p.z)], [i for tri in t for i in tri]


def poly_coords(poly):
    geoms = getattr(poly, "geoms", [poly])
    out = []
    for g in geoms:
        out.append({"ext": [[round(x, 4), round(y, 4)] for x, y in g.exterior.coords],
                    "holes": [[[round(x, 4), round(y, 4)] for x, y in h.coords] for h in g.interiors]})
    return out


def belt_solid(belt, z0, w):
    geoms = getattr(belt, "geoms", [belt])
    g = max(geoms, key=lambda q: q.area)
    pts = list(g.exterior.coords)[:-1]
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(w)


VARIANTS = [
    # para mecanizar en torno y fresa: 7 agujeros Ø3,0 en circunferencia Ø11,00
    dict(name="XL_7T_M2x2_90_taladrada", prof="XL", N=7, drilled=(3.0, 11.0),
         angles=[-122.04, -32.04], flat=0.5,
         screw=dict(name="M2x2", d=2.0, tap=1.6, L=2.0, ch=0.21)),
    # eje real: planos de 0,5 mm a 90°, prisioneros a 90° (ver polea_90.py)
    dict(name="XL_7T_M2x2_90", prof="XL", N=7, angles=[-122.04, -32.04], flat=0.5,
         screw=dict(name="M2x2", d=2.0, tap=1.6, L=2.0, ch=0.21)),
    dict(name="XL_7T_M2x2", prof="XL", N=7, screw=dict(name="M2x2", d=2.0, tap=1.6, L=2.0, ch=0.21)),
    dict(name="XL_7T_M3x3", prof="XL", N=7, screw=dict(name="M3x3", d=3.0, tap=2.5, L=3.0, ch=0.30)),
    dict(name="5M_7T_M2x2", prof="5M", N=7, screw=dict(name="M2x2", d=2.0, tap=1.6, L=2.0, ch=0.21)),
    # 8 dientes: paso 45°, 120° = 2,67 pasos -> 3 pasos = 135° (centro de diente)
    dict(name="XL_8T_M3x3", prof="XL", N=8, sep=3, screw=dict(name="M3x3", d=3.0, tap=2.5, L=3.0, ch=0.30)),
    dict(name="XL_8T_M2x2", prof="XL", N=8, sep=3, screw=dict(name="M2x2", d=2.0, tap=1.6, L=2.0, ch=0.21)),
]
SEP_PITCHES = 2      # separación entre prisioneros en pasos: 2 -> 102,86°, 3 -> 154,29°


def belt_ring(prof, N):
    """Correa envolviendo 360°: un diente asentado en cada hueco (chequeo
    conservador: cualquier hueco puede estar bajo la correa)."""
    p = prof["p"]
    Rp = N * p / (2 * math.pi)
    f = wrap_map(Rp, -math.pi - 1, math.pi + 1)
    local = belt_polygon_local(prof, N + 3, -(N // 2 + 1.5) * p)
    local = local.intersection(box(-math.pi * Rp, -10, math.pi * Rp, 10))
    return map_polygon(local, f)


def screw_rect(screw, ang, flat, L=None):
    """Prisionero visto en el plano de su eje, con el chaflán de la punta."""
    L = screw["L"] if L is None else L
    r0 = BORE / 2 - flat
    h, c = screw["d"] / 2, screw.get("ch", 0.0)
    rect = Polygon([(r0, -h), (r0 + L - c, -h), (r0 + L, -h + c),
                    (r0 + L, h - c), (r0 + L - c, h), (r0, h)])
    return affinity.rotate(rect, ang, origin=(0, 0))


def screw_clash(ring, screw, ang, flat, L=None):
    """> 0: cuánto se mete el prisionero dentro de la correa (mm).
    < 0: holgura hasta la correa."""
    rect = screw_rect(screw, ang, flat, L)
    inter = rect.intersection(ring)
    if inter.is_empty or inter.area < 1e-4:
        return -rect.distance(ring)
    edge = ring.boundary
    pts = np.vstack([np.array(q.exterior.coords) for q in getattr(inter, "geoms", [inter])])
    return max(edge.distance(Point(x, y)) for x, y in pts)


def thread_len(sec, ang, d):
    """Longitud roscada efectiva: mínimo sobre 3 generatrices del agujero."""
    out = []
    a = math.radians(ang)
    for off in (-d / 2 * 0.7, 0, d / 2 * 0.7):
        ox, oy = -math.sin(a) * off, math.cos(a) * off
        ray = LineString([(ox, oy), (ox + 12 * math.cos(a), oy + 12 * math.sin(a))])
        seg = sec.difference(Point(0, 0).buffer(BORE / 2, resolution=128)).intersection(ray)
        gs = [g for g in getattr(seg, "geoms", [seg]) if g.length > 0]
        # tramo continuo que arranca en el agujero del eje
        gs.sort(key=lambda g: Point(0, 0).distance(g))
        out.append(gs[0].length if gs else 0.0)
    return min(out)


def backlash(sec, ring, Ro):
    """Juego angular (°) entre correa y polea: girar la correa hasta tocar."""
    teeth = ring.intersection(Point(0, 0).buffer(Ro - 0.03, resolution=256))

    def hits(t):
        return sec.intersection(affinity.rotate(teeth, t, origin=(0, 0))).area > 1e-5
    res = []
    for sgn in (1, -1):
        lo, hi = 0.0, 15.0
        for _ in range(30):
            mid = (lo + hi) / 2
            (hi, lo) = (mid, lo) if hits(sgn * mid) else (hi, mid)
        res.append(lo)
    return sum(res)


def mid_tooth_width(sec, Ro, r_root, N):
    rm = (Ro + r_root) / 2
    ring = Point(0, 0).buffer(rm + 0.01, resolution=512).difference(
        Point(0, 0).buffer(rm - 0.01, resolution=512))
    return sec.intersection(ring).area / 0.02 / N


def main():
    import os
    os.makedirs(OUT, exist_ok=True)
    data = {"width": WIDTH, "bore": BORE, "screwZ": SCREW_Z, "wrap": WRAP, "variants": []}
    cache = {}
    for v in VARIANTS:
        prof = PROFILES[v["prof"]]
        N = v["N"]
        pitch_ang = 360 / N
        key = (v["prof"], N, v.get("drilled"))
        if key not in cache:
            if v.get("drilled"):
                sec, Rp, Ro = drilled_section(prof, N, *v["drilled"])
            else:
                sec, Rp, Ro = pulley_section(prof, N)
            ring = belt_ring(prof, N)
            belt, _, th_a, th_b, n_eng = wrapped_belt(prof, N)
            cache[key] = (sec, Rp, Ro, ring, belt, th_a, th_b, n_eng)
        sec, Rp, Ro, ring, belt, th_a, th_b, n_eng = cache[key]
        r_root = Point(0, 0).distance(LineString(sec.exterior.coords))
        sc = v["screw"]

        # Prisioneros en el CENTRO DE UN DIENTE (más rosca y la punta queda
        # dentro del diente, lejos de la correa), separados un número entero
        # de pasos. Se ubican dentro del arco abrazado para el visor.
        if "angles" in v:
            angs = list(v["angles"])
            sc["sep"] = angs[1] - angs[0]
        else:
            sep = v.get("sep", SEP_PITCHES)
            a1 = -pitch_ang / 2 - sep * pitch_ang
            angs = [a1, a1 + sep * pitch_ang]
            sc["sep"] = sep * pitch_ang
        sc["angles"] = angs
        flat_v = v.get("flat", 0.0)

        clash = {}
        for flat in (0.0, 0.5, 0.75, 1.0):
            clash[str(flat)] = round(float(max(screw_clash(ring, sc, a, flat) for a in angs)), 3)
        # largo máximo de prisionero que no toca la correa (eje redondo)
        Lmax = 0.0
        for L in np.arange(0.5, sc["L"] + 0.001, 0.05):
            if max(screw_clash(ring, sc, a, 0.0, L) for a in angs) <= 0.0:
                Lmax = L
        thr = [round(thread_len(sec, a, sc["tap"]), 2) for a in angs]
        inter, gap = mesh_check(sec, belt)
        bl = backlash(sec, ring, Ro)
        tw = mid_tooth_width(sec, Ro, r_root, N)
        r_belt_tip = Rp - prof["pld"] - prof["ht"]

        body = solid_from_section(sec, sc)
        cq.exporters.export(body, f"{OUT}/polea_{v['name']}.step")
        cq.exporters.export(body, f"{OUT}/polea_{v['name']}.stl", tolerance=0.005, angularTolerance=0.1)
        bw = min(prof["belt_w"], WIDTH)
        bsol = belt_solid(belt, (WIDTH - bw) / 2, bw)
        cq.exporters.export(bsol, f"{OUT}/correa_{v['prof']}_170grados.stl", tolerance=0.01)

        pv, pi = tess(body.val(), 0.008)
        bv, bi = tess(bsol.val(), 0.02)
        screws = []
        for a, z in zip(angs, SCREW_Z):
            s, _ = screw_solid(sc, a, z, flat_v)
            sv, si = tess(s, 0.01)
            screws.append({"v": sv, "i": si})

        info = dict(
            name=v["name"], prof=v["prof"], N=N, pitch=prof["p"], drilled=v.get("drilled"),
            Dp=round(2 * Rp, 3), De=round(2 * Ro, 3), Droot=round(2 * r_root, 3),
            wall=round(r_root - BORE / 2, 3), belt_tip_r=round(r_belt_tip, 3),
            tooth_mid_w=round(tw, 2), backlash_deg=round(bl, 2),
            backlash_mm=round(math.radians(bl) * Rp, 3),
            screw=sc, thread_len=thr, clash=clash, Lmax=round(float(Lmax), 2),
            screw_top_r=round(BORE / 2 + sc["L"], 2),
            teeth_in_mesh=n_eng, wrap_teeth=round(WRAP / pitch_ang, 2),
            interference_mm2=round(inter, 4), min_teeth=prof["min_teeth"],
            belt_w=bw, hs=prof["hs"], pld=prof["pld"], ht=prof["ht"],
            section=poly_coords(sec), belt=poly_coords(belt),
            screw_rects=[poly_coords(screw_rect(sc, a, flat_v)) for a in angs],
            shaft_flat=flat_v,
            clash_polys=[poly_coords(q) for q in
                         (screw_rect(sc, a, flat_v).intersection(belt) for a in angs)
                         if not q.is_empty and q.area > 1e-4],
            th_a=th_a, th_b=th_b,
            mesh=dict(pulley={"v": pv, "i": pi}, belt={"v": bv, "i": bi}, screws=screws),
        )
        data["variants"].append(info)
        print(v["name"], {k: info[k] for k in ("Dp", "De", "Droot", "wall", "belt_tip_r",
              "tooth_mid_w", "backlash_deg", "backlash_mm", "thread_len", "clash", "Lmax",
              "teeth_in_mesh", "interference_mm2")}, [round(a, 2) for a in angs],
              len(pi) // 3, len(bi) // 3)
    with open(f"{OUT}/datos.json", "w") as fh:
        json.dump(data, fh, separators=(",", ":"))


if __name__ == "__main__":
    main()
