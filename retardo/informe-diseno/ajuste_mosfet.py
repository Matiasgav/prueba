"""Ajuste del modelo VDMOS de ngspice (MOSFET de potencia con conducción subumbral) a las hojas de datos de Alpha & Omega:
AO3400A rev. 3.1 (jul. 2023) y AO3401A rev. 3.1 (dic. 2023), a 25 °C.

Puntos del ajuste (típicos):
  - V_GS(th) a 250 µA con V_DS = V_GS (tabla de características eléctricas);
  - R_DS(on) de la tabla y de la figura 5 (R_DS(on) contra V_GS), leídos a ojo (±1 mΩ);
  - I_D de la figura 1 (región de saturación), leídos a ojo (±0,5 A);
  - pendiente subumbral: la hoja no la da; se impone n = 1,5 (≈ 89 mV/década), supuesto, mediante un punto 0,2 V debajo de
    V_GS(th); ksubthres queda como parámetro del ajuste. En el Monte Carlo se varía la pendiente.
Cada evaluación corre ngspice en modo .op con una instancia por punto, así el ajuste usa las mismas ecuaciones que la simulación.
El cuerpo (diodo) se ajusta aparte a la figura 6 (I_S contra V_SD) en simulacion_B.py.
"""
import json, os, re, subprocess, tempfile
import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
NGSPICE = os.environ.get("NGSPICE", "ngspice")

DATOS = {
    "AO3400A": dict(
        tipo="N", vth=1.05,
        rds=[(10, 5.7, 18.0e-3), (4.5, 5.0, 19.0e-3), (2.5, 3.0, 24.0e-3),            # tabla, típicos
             (2.5, 5.7, 27.0e-3), (3.0, 5.7, 23.0e-3), (4.0, 5.7, 20.5e-3), (6.0, 5.7, 18.7e-3)],   # figura 5
        isat=[(2.0, 1.0, 10.5), (2.0, 3.0, 12.0), (2.0, 5.0, 14.0), (2.5, 3.0, 29.5)]),  # figura 1
    "AO3401A": dict(
        tipo="P", vth=0.9,
        rds=[(10, 4.0, 41e-3), (4.5, 3.5, 47e-3), (2.5, 2.5, 60e-3),
             (3.0, 4.0, 52e-3), (4.0, 4.0, 46e-3), (6.0, 4.0, 42e-3)],
        isat=[(2.0, 1.0, 5.5), (2.0, 5.0, 6.7), (2.5, 4.0, 15.5)]),
    # PJSEMI PJM2309PSA rev. 1.1 (ene. 2019), A3B.19: V_GS(th) 1,5–3 V sin típico → 2,25 V (punto medio; la curva de
    # transferencia de la página 3 empieza a conducir hacia 2,3–2,5 V); R_DS(on) de la figura «On-Resistance vs. Drain
    # Current and Gate Voltage»; I_D de «Output Characteristics» (V_GS = 3 V y 4 V), leídos a ojo.
    "PJM2309PSA": dict(
        tipo="P", vth=2.25,
        rds=[(10, 1.0, 0.195), (10, 2.0, 0.198), (10, 4.0, 0.21), (4.5, 1.0, 0.39), (4.5, 2.0, 0.40), (4.5, 4.0, 0.45)],
        isat=[(3.0, 4.0, 0.8), (4.0, 2.0, 3.9), (4.0, 4.0, 4.4), (4.0, 5.0, 4.6)]),
}
N_SUB = 1.5

def modelo(nombre, tipo, x):
    vto, kp, lam, rd, theta, mtri, ks = x
    pol = "nchan" if tipo == "N" else "pchan"
    vto_s = vto if tipo == "N" else -vto
    return (f".model {nombre} VDMOS({pol} Vto={vto_s:.5f} Kp={kp:.5g} Lambda={lam:.5g} Rd={rd:.5g} Rs={rd:.5g} "
            f"Theta={theta:.5g} mtriode={mtri:.5g} ksubthres={ks:.5f} Is=1e-14)")

def puntos(d):
    P = [("vth", d["vth"], d["vth"], 250e-6), ("sub", d["vth"] - 0.2, d["vth"] - 0.2, 250e-6 * 10 ** (-0.2 / (N_SUB * 0.025852 * np.log(10))))]
    P += [("rds", vgs, I * R, I) for vgs, I, R in d["rds"]]
    P += [("isat", vgs, vds, I) for vgs, vds, I in d["isat"]]
    return P

def evaluar(d, x):
    P = puntos(d); s = -1 if d["tipo"] == "P" else 1
    L = ["* ajuste", modelo("MX", d["tipo"], x)]
    for i, (_, vgs, vds, _) in enumerate(P):
        L += [f"Vg{i} g{i} 0 {s * vgs}", f"Vd{i} d{i} 0 {s * vds}", f"M{i} d{i} g{i} 0 MX"]
    L += [".control", "op"] + [f"print i(Vd{i})" for i in range(len(P))] + [".endc", ".end"]
    with tempfile.TemporaryDirectory() as t:
        open(os.path.join(t, "a.cir"), "w").write("\n".join(L) + "\n")
        r = subprocess.run([NGSPICE, "-b", "a.cir"], cwd=t, capture_output=True, text=True)
    I = [abs(float(v)) for v in re.findall(r"i\(vd\d+\) = ([-+0-9.eE]+)", r.stdout)]
    assert len(I) == len(P), r.stdout[-500:]
    return P, np.array(I)

def residuos(d, x):
    P, I = evaluar(d, x)
    r = []
    for (k, vgs, vds, It), Im in zip(P, I):
        if k in ("vth", "sub"):
            r.append(np.log(Im / It) / 0.05)
        elif k == "rds":
            r.append((vds / Im - vds / It) / 0.5e-3)
        else:
            r.append((Im - It) / 0.5)
    return np.array(r)

def ajustar(nombre):
    d = DATOS[nombre]
    # arranque: grilla en V_to y ksubthres (la conducción subumbral es muy no lineal), luego mínimos cuadrados
    best = None
    for vto in np.arange(d["vth"] - 0.1, d["vth"] + 0.5, 0.05):
        for ks in (0.05, 0.06, 0.07, 0.08, 0.09):
            x = [vto, 100.0 if d["tipo"] == "N" else 40.0, 0.05, 0.004, 1.0, 1.5, ks]
            c = float(np.sum(residuos(d, x) ** 2))
            if best is None or c < best[0]:
                best = (c, x)
    lo = [0.2, 1.0, 0.0, 1e-4, 0.0, 0.2, 0.01]; hi = [2.5, 2000.0, 0.3, 0.03, 5.0, 8.0, 0.2]
    if d["vth"] > 2:             # PJM2309PSA (A3B.19): V_th y R_DS(on) mayores; límites ampliados solo para esa parte
        hi[0], hi[3] = 3.5, 0.15
    sol = least_squares(lambda x: residuos(d, x), best[1], bounds=(lo, hi), x_scale=[0.05, 20, 0.02, 0.002, 0.3, 0.3, 0.01],
                        diff_step=1e-2, max_nfev=3000)
    P, I = evaluar(d, sol.x)
    chk = []
    for (k, vgs, vds, It), Im in zip(P, I):
        chk.append(dict(punto=k, VGS=vgs, VDS=round(vds, 5), I_hoja=It, I_modelo=float(Im),
                        R_hoja_mohm=round(vds / It * 1e3, 2) if k == "rds" else None,
                        R_modelo_mohm=round(vds / Im * 1e3, 2) if k == "rds" else None))
    return dict(Vto=float(sol.x[0]), Kp=float(sol.x[1]), Lambda=float(sol.x[2]), Rd=float(sol.x[3]), Theta=float(sol.x[4]),
                mtriode=float(sol.x[5]), ksubthres=float(sol.x[6]), tipo=d["tipo"], verificacion=chk)

if __name__ == "__main__":
    # solo las partes que no están en el archivo (A3B.19): los ajustes ya usados en simulaciones registradas no se tocan
    R = json.load(open(os.path.join(HERE, "ajuste_mosfet.json"))) if os.path.exists(os.path.join(HERE, "ajuste_mosfet.json")) else {}
    R.update({k: ajustar(k) for k in DATOS if k not in R})
    json.dump(R, open(os.path.join(HERE, "ajuste_mosfet.json"), "w"), indent=1, ensure_ascii=False)
    for k, v in R.items():
        print(k, {a: round(b, 5) for a, b in v.items() if isinstance(b, float)})
        for c in v["verificacion"]:
            print("   ", c["punto"], c["VGS"], c["VDS"], f"{c['I_hoja']:.4g}", f"{c['I_modelo']:.4g}", c["R_hoja_mohm"], c["R_modelo_mohm"])
