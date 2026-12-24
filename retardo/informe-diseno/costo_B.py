"""Modelo de precio por placa puesta en Argentina (el mismo que usa calculo_B.py).

mat: materiales USD por placa sin merma; j: juntas SMD por placa; feed: tipos de pieza SMD;
broker: despachante USD por envío (desde 1000 u). Las constantes son las de A3 (JLCPCB, flete, derechos 19 %).
"""
import numpy as np

def precio(N, mat, j, feed, broker=350):
    panels = int(np.ceil(N / 30)); parts = mat * N * 1.03 + (15 if N <= 100 else 0)
    setup, sten, fe = 25.6, 8.2, feed * 1.53
    jo = j * N * 0.0016; misc = 5 if N <= 100 else 15
    pcb = {10: 8, 100: 20, 1000: 60, 5000: 250}[N]; flete = {10: 35, 100: 45, 1000: 70, 5000: 150}[N]
    proc = setup + fe + jo; minimo = max(0, 0.48 * panels - proc)
    fob = (parts + setup + sten + fe + jo + misc + pcb + minimo) * 1.02; cif = fob + flete
    land = cif * 1.19 + (broker if N >= 1000 else 0)
    return {"materiales": parts / N, "ensamblado": (setup + sten + fe + jo + minimo) / N, "pcb_varios": (pcb + misc) / N,
            "comision_2": (fob - fob / 1.02) / N,
            "flete": flete / N, "impuestos_despacho": (land - cif) / N, "puesta": land / N}
