#!/usr/bin/env python3
"""
Variante para eje Ø4 con dos planos de 0,5 mm a 90° (uno bajo cada
prisionero). Prisioneros M2x2 a 90°, z = 4,5 y 14,5, agujero redondo Ø4.

Con 7 dientes, 90° = 1,75 pasos: los dos prisioneros no pueden quedar
centrados en un diente. Se barre la posición del par y se elige la que
da más rosca al peor de los dos.
"""
import math
import numpy as np
import cadquery as cq
import generar_polea as g

OUT = "cad"
FLAT = 0.5
SEP = 90.0
SC = dict(name="M2x2", d=2.0, tap=1.6, L=2.0, ch=0.21)


def main():
    prof = g.PROFILES["XL"]
    N = 7
    P = 360 / N
    sec, Rp, Ro = g.pulley_section(prof, N)
    ring = g.belt_ring(prof, N)
    best = None
    for a1 in np.arange(0, P, 0.25):
        angs = (a1, a1 + SEP)
        thr = min(g.thread_len(sec, a, SC["tap"]) for a in angs)
        clash = max(g.screw_clash(ring, SC, a, FLAT) for a in angs)
        if clash < 0 and (best is None or thr > best[0]):
            best = (thr, a1, clash)
    thr, a1, clash = best
    # rotar un número entero de pasos para que ambos queden en el arco abrazado
    a1 -= 3 * P
    angs = [a1, a1 + SEP]
    SC["angles"] = angs
    off = [((a - P / 2) % P) if ((a - P / 2) % P) < P / 2 else ((a - P / 2) % P) - P for a in angs]
    print(f"ángulos {angs[0]:.2f}° y {angs[1]:.2f}°; desfase respecto del centro de diente "
          f"{off[0]:+.2f}° / {off[1]:+.2f}°")
    print(f"rosca útil (peor) {thr:.2f} mm; punta apoyada en el plano vs correa {clash:+.2f} mm")
    for f in (0.0, 0.5):
        print(f"  plano {f}: luz/choque {max(g.screw_clash(ring, SC, a, f) for a in angs):+.2f} mm")
    body = g.solid_from_section(sec, SC)
    cq.exporters.export(body, f"{OUT}/polea_XL_7T_M2x2_90grados.step")
    cq.exporters.export(body, f"{OUT}/polea_XL_7T_M2x2_90grados.stl", tolerance=0.005, angularTolerance=0.1)


if __name__ == "__main__":
    main()
