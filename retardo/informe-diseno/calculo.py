"""Cálculos y gráficas del informe de diseño del retardo autoalimentado, versión A3.

Versión A3: un solo capacitor híbrido de 470 µF 25 V, enclavamiento de armado U3 (TPS3808),
lazo de armado que corta la llama de la tobera, temporizador TPL5010-Q1 con un resistor por
variante (tobera 30 s, garganta 50 s), zener de 10 V en el gate de Q1, R_bleed de 10 MΩ.

Calcula:
  1. Tiempos: resistor del TPL5010 (ecuación de la hoja de datos SNAS651, rango 10–100 s),
     presupuesto de error y retardo de U3.
  2. Energía: caída de tensión en la espera, peor caso dentro de especificación,
     forma de onda de la descarga y Monte Carlo de 10^6 casos del I²t entregado.
  3. Consumo en reposo (presupuesto típico y máximo).
  4. Confiabilidad P1–P4: valores del modelo FMEA del informe interactivo
     (../probabilidad-fallos.html), corrido con un solo C_F (ver model_a3.json).
  5. Costo por cantidad con el modelo de precio del informe (JLCPCB, LCSC, importación).

Datos de entrada: hojas de datos (TPL5010-Q1, TPS3808, AO3400A/AO3401A, MB10S, Panasonic
híbrido ZK), tarifas JLCPCB publicadas y la prueba del usuario (iniciador disparado con
470 µF cargado a 6 V). Los valores supuestos están marcados en resultados.json.
Escribe figuras/*.png y resultados.json.
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figuras")
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.size": 11, "legend.fontsize": 9, "axes.titlesize": 11, "axes.grid": True, "grid.alpha": 0.3, "figure.dpi": 150,
                     "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
C_T, C_G, C_A, C_N = "#1f6f8b", "#b0502a", "#6b4fa0", "#666666"
R = {}

def save(name):
    plt.tight_layout(); plt.savefig(os.path.join(FIG, name), dpi=200); plt.close()

# ---------------------------------------------------------------- 1. tiempos
a, b, c = 0.1972, -19.3450, 692.1201          # SNAS651, tabla de coeficientes 10–100 s
def T_of_R(Rohm):
    x = Rohm / 100.0
    return (a * x * x + b * x + c) / 100.0
def R_of_T(T):
    return 100 * (-b + np.sqrt(b * b - 4 * a * (c - 100 * T))) / (2 * a)
var = {"tobera": (30, 16.8e3), "garganta": (50, 20.5e3)}
sens = {}
for k, (T, Rs) in var.items():
    x = Rs / 100
    sens[k] = (2 * a * x * x + b * x) / (a * x * x + b * x + c)   # dT/T por dR/R
R["tiempos"] = {k: {"T_objetivo_s": T, "R_ideal_ohm": round(float(R_of_T(T))), "R_elegido_ohm": Rs,
                    "T_con_R_elegido_s": round(T_of_R(Rs), 2), "sensibilidad_dT_dR": round(sens[k], 2)}
                for k, (T, Rs) in var.items()}
err = {"oscilador a 25 °C (garantizado)": 0.5, "ajuste de intervalo (típico)": 0.6,
       "resistor 0,1 %": None, "TCR 25 ppm/°C × 45 °C": None,
       "deriva térmica 400 ppm/°C × 45 °C (máx. típico)": 1.8, "envejecimiento (típico)": 0.24}
budget = {}
for k in var:
    e = dict(err); e["resistor 0,1 %"] = 0.1 * sens[k]; e["TCR 25 ppm/°C × 45 °C"] = 0.1125 * sens[k]
    tot = sum(e.values()); rss = float(np.sqrt(sum(v * v for v in e.values())))
    budget[k] = {"items_pct": {kk: round(v, 2) for kk, v in e.items()}, "peor_caso_pct": round(tot, 2),
                 "rss_pct": round(rss, 2), "peor_caso_s": round(var[k][0] * tot / 100, 2)}
R["presupuesto_tiempo"] = budget
R["U3"] = {"C7_uF": 2.2, "retardo_nominal_s": round(2200 / 175 + 0.0005, 2), "rango_s": [5.6, 20.6],
           "nota": "C_T(nF)/175 + 0,5 ms con ±42 % del integrado y ±20 % de C7; documentado hasta 10 s (supuesto extrapolado)"}

# figura: T vs R
rr = np.linspace(14e3, 23e3, 300)
plt.figure(figsize=(6.4, 3.4))
plt.plot(rr / 1e3, T_of_R(rr), color=C_N)
for k, col in (("tobera", C_T), ("garganta", C_G)):
    T, Rs = var[k]
    tol = budget[k]["peor_caso_s"]
    plt.axhspan(T - 5, T + 5, color=col, alpha=0.08)
    plt.errorbar(Rs / 1e3, T_of_R(Rs), yerr=tol, fmt="o", color=col, capsize=4,
                 label=f"{k}: R_T = {Rs/1e3:.1f} kΩ → {T_of_R(Rs):.1f} s ± {tol:.1f} s")
plt.xlabel("R_T (kΩ)"); plt.ylabel("Intervalo T (s)")
plt.title("TPL5010-Q1: intervalo según R_T (bandas: ventana ±5 s)")
plt.legend(loc="upper left", fontsize=9); save("tiempo_RT.png")

# ---------------------------------------------------------------- 2. consumo en reposo
cons = [  # nombre, típico µA, máximo µA
    ("U3 TPS3808", 2.4, 5.0), ("U2 HT7533S", 2.0, 3.0), ("R_bleed 10 MΩ", 1.1, 1.2),
    ("D5 zener baja fuga", 0.1, 1.0), ("Puente, llaves, Q_in", 0.1, 2.0), ("U4 TPL5010-Q1", 0.035, 0.05),
    ("C_F propia (11 V)", 1.0, None)]
typ = sum(x[1] for x in cons); mx_sin_cf = sum(x[2] for x in cons if x[2])
R["consumo_uA"] = {"items": [{"pieza": n, "tipico": t, "maximo": m} for n, t, m in cons],
                   "tipico_total": round(typ, 2), "maximo_sin_C_F": round(mx_sin_cf, 2),
                   "criterio_banco_total": 12.0,
                   "nota": "La fuga propia del híbrido no tiene máximo útil en hoja de datos a 11 V; se acota con el banco (total ≤ 12 µA)."}
plt.figure(figsize=(6.4, 3.0))
names = [x[0] for x in cons]; tv = [x[1] for x in cons]; mv = [x[2] if x[2] else 0 for x in cons]
y = np.arange(len(names))
plt.barh(y + 0.2, tv, 0.4, color=C_T, label=f"típico (total {typ:.1f} µA)")
plt.barh(y - 0.2, mv, 0.4, color=C_G, label=f"máximo (total {mx_sin_cf:.1f} µA sin C_F)")
plt.yticks(y, names); plt.xlabel("µA desde C_F durante la espera"); plt.gca().invert_yaxis()
plt.legend(fontsize=9, loc="lower right"); plt.title("Consumo en reposo (criterio de banco: total ≤ 12 µA)")
save("consumo.png")

# ---------------------------------------------------------------- 3. energía
CF = 470e-6
def i2t(Vf, C, Rt, Vcut):
    return np.maximum(Vf ** 2 - Vcut ** 2, 0) * C / (2 * Rt) * 1e3   # A²·ms
# peor caso determinista
Ce_w = CF * 0.8 * 0.9; V0_w = 10.8 - 2 * 0.65; Rw = 2.0 + 0.09 + 0.06 + 0.08 + 0.02 + 0.10  # +0,10 llaves en caliente/contactos
wc = {}
for k, t in (("tobera", 35 + 5), ("garganta", 50 + 5)):
    for I in (12e-6, 17e-6):
        Vf = V0_w - I * t / Ce_w
        wc[f"{k}_{int(I*1e6)}uA"] = {"t_s": t, "Vf": round(Vf, 2), "I2t_zener": round(float(i2t(Vf, Ce_w, Rw, 1.6)), 2),
                                      "I2t_divisor": round(float(i2t(Vf, Ce_w, Rw, 3.17)), 2)}
nom = {}
for k, t in (("tobera", 30), ("garganta", 50)):
    V0 = 12 - 2 * 0.55; Vf = V0 - 6e-6 * t / CF
    nom[k] = {"Vf": round(Vf, 2), "I2t_puente_1_5ohm": round(float(i2t(Vf, CF, 1.5 + 0.15, 1.3)), 1),
              "I2t_puente_2ohm": round(float(i2t(Vf, CF, 2.0 + 0.15, 1.3)), 1)}
R["energia"] = {"C_F_uF": 470, "peor_caso": wc, "nominal": nom, "R_peor_ohm": round(Rw, 2),
                "prueba_usuario": {"C_uF": 470, "V": 6.0, "E_mJ": round(0.5 * 470e-6 * 36 * 1e3, 2),
                                   "I2t_estimado_A2ms": round(36 * 470e-6 / (2 * 2.3) * 1e3, 2),
                                   "nota": "Funcionó con ese valor: es un techo del all-fire, no el umbral (R del lazo supuesta 2,3 Ω)."}}

# figura: caída de tensión en la espera
t = np.linspace(0, 60, 300)
plt.figure(figsize=(6.4, 3.4))
for I, ls in ((4e-6, "-"), (8e-6, "--"), (12e-6, "-."), (17e-6, ":")):
    plt.plot(t, V0_w - I * t / Ce_w, ls, color=C_N, label=f"{I*1e6:.0f} µA")
plt.plot(t, (12 - 1.1) - 6e-6 * t / CF, color=C_A, label="nominal (12 V, 6 µA, 470 µF)")
plt.axvspan(25, 35, color=C_T, alpha=0.12); plt.axvspan(45, 55, color=C_G, alpha=0.12)
plt.text(30, 4.3, "tobera\n25–35 s", ha="center", color=C_T, fontsize=9)
plt.text(50, 4.3, "garganta\n45–55 s", ha="center", color=C_G, fontsize=9)
plt.ylim(4, 11.5); plt.xlabel("tiempo desde el pulso (s)"); plt.ylabel("V_CF (V)")
plt.title("Tensión de C_F en la espera (peor caso: pulso 10,8 V, 338 µF)")
plt.legend(fontsize=9, ncol=2, loc="lower left"); save("caida_espera.png")

# figura: descarga
tt = np.linspace(0, 8e-3, 800)
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0))
for lab, Vf, C_, Rt, Vc, col in (("nominal tobera", nom["tobera"]["Vf"], CF, 2.15, 1.3, C_T),
                                  ("peor caso garganta", wc["garganta_12uA"]["Vf"], Ce_w, Rw, 1.6, C_G)):
    tau = Rt * C_
    v = Vf * np.exp(-tt / tau); i = np.where(v > Vc, v / Rt, 0)
    cum = np.cumsum(i ** 2) * (tt[1] - tt[0]) * 1e3
    ax[0].plot(tt * 1e3, i, color=col, label=f"{lab} (τ = {tau*1e3:.2f} ms)".replace(".", ","))
    ax[1].plot(tt * 1e3, cum, color=col, label=f"{lab}: {cum[-1]:.1f} A²·ms".replace(".", ","))
ax[0].set_xlabel("ms"); ax[0].set_ylabel("corriente en el puente (A)"); ax[0].legend(fontsize=9)
ax[1].set_xlabel("ms"); ax[1].set_ylabel("I²t acumulado (A²·ms)"); ax[1].legend(fontsize=9, loc="center right")
ax[1].axhline(3.68, color="k", lw=0.8, ls="--"); ax[1].text(7.9, 3.45, "tu prueba ≈ 3,7 A²·ms", ha="right", va="top", fontsize=9)
fig.suptitle("Descarga sobre el iniciador (el pulso WAKE de 20 ms dura ~20 τ)", fontsize=11)
save("descarga.png")

# Monte Carlo
rng = np.random.default_rng(11); N = 1_000_000
reqs = np.round(np.arange(0.5, 8.01, 0.25), 2)
mc = {}
Vp = rng.uniform(10.8, 13.2, N); V0 = Vp - 2 * rng.uniform(0.45, 0.65, N)
C = CF * rng.normal(1, 0.2 / 3, N) * rng.uniform(0.88, 1.0, N)
Ist = rng.uniform(4e-6, 12e-6, N)
Rt = rng.uniform(1, 2, N) + rng.uniform(0.04, 0.09, N) + rng.uniform(0.03, 0.06, N) + rng.uniform(0.02, 0.08, N) + 0.02
Vc = rng.uniform(1.0, 1.6, N); uv = Vp < rng.uniform(9.25, 9.75, N)
Tt = {"tobera": rng.uniform(25, 35, N), "garganta": rng.uniform(45, 55, N)}
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.1))
for k, col in (("tobera", C_T), ("garganta", C_G)):
    Vf = V0 - Ist * Tt[k] / C
    E = i2t(Vf, C, Rt, Vc)
    p = [float(np.mean((E < r) | uv)) for r in reqs]
    mc[k] = {"mediana": round(float(np.median(E)), 2), "p0_1": round(float(np.percentile(E, 0.1)), 2),
             "min": round(float(E.min()), 2), "P_menor": dict(zip([float(r) for r in reqs], p)),
             "P_bloqueo_carga": float(np.mean(uv))}
    ax[0].hist(E, bins=200, density=True, color=col, alpha=0.55, label=f"{k}: mediana {np.median(E):.1f}")
    ax[1].semilogy(reqs, np.maximum(p, 1e-7), color=col, label=k)
ax[0].set_xlabel("I²t entregado (A²·ms)"); ax[0].set_ylabel("densidad"); ax[0].legend(fontsize=9)
ax[1].axhline(1e-6, color="k", lw=0.6, ls=":"); ax[1].set_ylim(1e-7, 1)
ax[1].set_xlabel("all-fire del iniciador (A²·ms)"); ax[1].set_ylabel("P(no alcanza)")
ax[1].axvline(3.68, color="k", lw=0.8, ls="--"); ax[1].text(3.75, 2e-7, "prueba 6 V", fontsize=9)
ax[1].legend(fontsize=9, loc="upper left")
fig.suptitle("Monte Carlo de 10⁶ casos (470 µF, consumo 4–12 µA, zener en Q1)", fontsize=11)
save("montecarlo.png")
R["montecarlo"] = mc

# figura: peor caso según C_F y consumo
Cs = [330, 470, 680, 1000]
plt.figure(figsize=(6.4, 3.2))
for I, col in ((6e-6, C_T), (12e-6, C_A), (17e-6, C_G)):
    vals = []
    for Cn in Cs:
        Ce = Cn * 1e-6 * 0.72; Vf = V0_w - I * 55 / Ce; vals.append(float(i2t(Vf, Ce, Rw, 1.6)))
    plt.plot(Cs, vals, "o-", color=col, label=f"{I*1e6:.0f} µA en reposo")
plt.axhline(2 * 1.6, color="k", lw=0.7, ls="--"); plt.text(1000, 3.0, "2 × 1,6 A²·ms (umbral si funciona a ~4 V)", ha="right", va="top", fontsize=9)
plt.axvline(470, color=C_N, lw=0.6); plt.xlabel("C_F nominal (µF)"); plt.ylabel("I²t peor caso, garganta 55 s (A²·ms)")
plt.title("Peor caso dentro de especificación según capacidad y consumo")
plt.legend(fontsize=9, loc="upper left"); save("peor_caso_C.png")

# ---------------------------------------------------------------- 4. confiabilidad
m = json.load(open(os.path.join(HERE, "model_a3.json")))
alt0 = {"P1": 2.0e-5, "P2": 4.4e-6, "P3": 6.2e-5, "P4": 4.3e-6}   # informe interactivo, alternativa 0
R["confiabilidad"] = {"sin_medidas": alt0, "A_2x330": m["A_actual"]["tot"], "A3": m["A3"]["tot"],
                      "A3_bajo": m["A3"]["lo"], "A3_alto": m["A3"]["hi"],
                      "top": {P: m["A3"]["top"][P][:6] for P in ("P1", "P2", "P3", "P4")}}
plt.figure(figsize=(6.4, 3.3))
Ps = ["P1", "P2", "P3", "P4"]; x = np.arange(4)
plt.bar(x - 0.27, [alt0[p] for p in Ps], 0.27, color=C_N, label="sin medidas")
plt.bar(x, [m["A_actual"]["tot"][p] for p in Ps], 0.27, color=C_T, label="A (2 × 330 µF)")
a3 = [m["A3"]["tot"][p] for p in Ps]; lo = [m["A3"]["lo"][p] for p in Ps]; hi = [m["A3"]["hi"][p] for p in Ps]
plt.bar(x + 0.27, a3, 0.27, color=C_G, label="A3 (470 µF + lazo)",
        yerr=[np.array(a3) - lo, np.array(hi) - a3], capsize=3)
plt.yscale("log"); plt.xticks(x, ["P1 antes de t1", "P2 temprano", "P3 no activa", "P4 tarde"])
plt.ylabel("probabilidad por uso"); plt.legend(fontsize=9)
plt.title("Modelo FMEA (3 años controlados). El lazo no está cuantificado")
save("confiabilidad.png")

# ---------------------------------------------------------------- 5. BOM y costo
bom = [  # ref, descripción, LCSC, cant., USD c/u
    ("U4", "TPL5010QDDCRQ1, temporizador AEC-Q100 (WAKE)", "C1847955", 1, 0.52),
    ("U3", "TPS3808G01DBVR, armado por tiempo", "C19653", 1, 0.11),
    ("U2", "HT7533S, LDO 3,3 V", "C22466410", 1, 0.021),
    ("Q1", "AO3401A, P-MOS lado alto", "C15127", 1, 0.045),
    ("Q2, Q4", "AO3400A, N-MOS lado bajo y manejo de Q1", "C20917", 2, 0.043),
    ("Q_in, U_in", "AO3401A + TL431: bloqueo de carga < 9,5 V", "C15127 / a elegir", 1, 0.075),
    ("D1", "MB10S, puente (polaridad indistinta)", "C2488", 1, 0.018),
    ("D2", "BAS116H, fuga de pA", "C74210", 1, 0.0212),
    ("D3", "SMBJ15CA, TVS bidireccional 600 W", "a elegir", 1, 0.035),
    ("D5", "Zener 4,7 V de baja fuga", "a elegir", 1, 0.011),
    ("DZ", "Zener 10 V, gate–source de Q1", "a elegir", 1, 0.011),
    ("C_F", "Híbrido Panasonic EEHZK1E471V, 470 µF 25 V, AEC-Q200", "C454344", 1, 0.52),
    ("C_loc", "10 µF 25 V", "C15850", 1, 0.017),
    ("C4", "1 µF", "C52923", 1, 0.003),
    ("C7", "2,2 µF X7R (retardo de U3)", "a elegir", 1, 0.008),
    ("C5, C_U4", "100 nF", "C1525", 2, 0.002),
    ("C8, C9", "4,7 nF (C_GS)", "básica", 2, 0.002),
    ("R_s", "4,7 Ω anti-pulso", "a elegir", 1, 0.01),
    ("F1", "PTC reponible 30 V, I_hold ~0,1 A", "a elegir", 1, 0.04),
    ("R_T", "16,8 kΩ (tobera) o 20,5 kΩ (garganta), 0,1 %, 25 ppm/°C", "a elegir", 1, 0.008),
    ("R_L", "100 Ω, serie del lazo", "básica", 1, 0.0012),
    ("Resistores", "R_bleed 10 MΩ, R6–R12, R_D2, umbral de carga (4)", "varios", 13, 0.0012),
]
mat = sum(q * p for *_, q, p in bom)
def precio(N, mat, j=83, feed=28):
    panels = int(np.ceil(N / 30)); parts = mat * N * 1.03 + (15 if N <= 100 else 0)
    setup, sten, fe = 25.6, 8.2, feed * 1.53
    jo = j * N * 0.0016; misc = 5 if N <= 100 else 15
    pcb = {10: 8, 100: 20, 1000: 60, 5000: 250}[N]; flete = {10: 35, 100: 45, 1000: 70, 5000: 150}[N]
    proc = setup + fe + jo; minimo = max(0, 0.48 * panels - proc)
    fob0 = parts + setup + sten + fe + jo + misc + pcb + minimo; fob = fob0 * 1.02; cif = fob + flete
    land = cif * 1.19 + (350 if N >= 1000 else 0)
    return {"materiales": parts / N, "armado": (setup + sten + fe + jo + minimo) / N, "pcb_varios": (pcb + misc) / N,
            "fob": fob / N, "flete": flete / N, "impuestos_despacho": (land - cif) / N, "puesta": land / N}
costos = {N: precio(N, mat) for N in (10, 100, 1000, 5000)}
R["bom"] = [{"ref": r, "desc": d, "lcsc": l, "cant": q, "usd": p} for r, d, l, q, p in bom]
R["materiales_usd"] = round(mat, 3)
R["costo_por_cantidad"] = {N: {k: round(v, 2) for k, v in c_.items()} for N, c_ in costos.items()}
plt.figure(figsize=(7.2, 3.2))
Ns = [100, 1000, 5000]; bottom = np.zeros(3)
for key, lab, col in (("materiales", "materiales", C_T), ("armado", "armado JLCPCB", C_A),
                      ("pcb_varios", "PCB y varios", C_N), ("flete", "flete", "#999999"),
                      ("impuestos_despacho", "derechos y despacho", C_G)):
    v = np.array([costos[n][key] for n in Ns]); plt.bar([str(n) for n in Ns], v, bottom=bottom, color=col, label=lab); bottom += v
for i, n in enumerate(Ns):
    plt.text(i, bottom[i] + 0.05, f"{costos[n]['puesta']:.2f} USD".replace(".", ","), ha="center", fontsize=9)
plt.ylabel("USD por placa puesta en Argentina"); plt.xlabel("cantidad del pedido")
plt.title("Costo por placa (10 unidades: ~%.0f USD, fuera de escala)" % costos[10]["puesta"])
plt.ylim(0, 4.6); plt.legend(fontsize=9, loc="upper left", bbox_to_anchor=(1.01, 1)); save("costo.png")

# ---------------------------------------------------------------- figuras de sistema
fig, ax = plt.subplots(figsize=(7.2, 3.0))
rows = [("Pulso 12 V (300 ms)", 0, 0.3, C_N), ("Carga de C_F (~20 ms)", 0, 0.05, C_A),
        ("Activador del motor / encendido", 0, 1.0, "#999999"), ("Lazo cortado por la llama (a ensayar)", 0.5, 2.0, "#b3261e"),
        ("U3: armado (5,6–20,6 s)", 5.6, 20.6, C_A), ("Ventana tobera 25–35 s", 25, 35, C_T),
        ("Ventana garganta 45–55 s", 45, 55, C_G)]
for i, (lab, t0, t1, col) in enumerate(rows):
    ax.barh(i, t1 - t0 if t1 - t0 > 0.4 else 0.4, left=t0, color=col, alpha=0.8)
    ax.text(max(t1, t0 + 0.4) + 0.6, i, lab, va="center", fontsize=9)
ax.axvline(30, color=C_T, lw=1); ax.axvline(50, color=C_G, lw=1)
ax.set_yticks([]); ax.invert_yaxis(); ax.set_xlim(-1, 75); ax.set_xlabel("tiempo desde el pulso de activación (s)")
ax.set_title("Secuencia: t0 pulso · t1 motor · t3 armado (U3 y lazo) · t4 disparo")
save("secuencia.png")

fig, ax = plt.subplots(figsize=(7.2, 3.0)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 40)
def box(x, y, w, h, t, col):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=col, ec="k", lw=0.8, alpha=0.9))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=9)
box(1, 15, 13, 10, "Línea de\nactivación\n12 V, 300 ms", "#eeeeee")
box(26, 29, 20, 8, "Activador del motor", "#dddddd")
box(26, 15, 20, 9, "Placa A3 — tobera\nR_T 16,8 kΩ (30 s)", "#d6e9f0")
box(26, 1, 20, 9, "Placa A3 — garganta\nR_T 20,5 kΩ (50 s)", "#f3ddd2")
box(62, 15, 16, 9, "Iniciador\ntobera", "#ffffff"); box(62, 1, 16, 9, "Iniciador\ngarganta", "#ffffff")
box(84, 22, 14, 12, "Llama de la\ntobera corta\nlos lazos", "#f6d5d5")
for y in (33, 19.5, 5.5):
    ax.annotate("", xy=(25.5, y), xytext=(14.5, 20), arrowprops=dict(arrowstyle="->", lw=0.9))
ax.annotate("", xy=(61.5, 19.5), xytext=(46.5, 19.5), arrowprops=dict(arrowstyle="->", lw=0.9))
ax.annotate("", xy=(61.5, 5.5), xytext=(46.5, 5.5), arrowprops=dict(arrowstyle="->", lw=0.9))
ax.plot([46.5, 55, 55, 84], [22, 22, 28, 28], "--", color="#b3261e", lw=0.9)
ax.plot([46.5, 57, 57, 84], [8, 8, 26, 26], "--", color="#b3261e", lw=0.9)
ax.text(55, 30, "lazo J5", color="#b3261e", fontsize=9)
ax.text(10, 36, "Cada placa: su capacitor, su temporizador, su armado (U3 + lazo) y sus dos llaves", fontsize=9)
save("sistema.png")

json.dump(R, open(os.path.join(HERE, "resultados.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({"tiempos": R["tiempos"], "peor": wc, "nom": nom, "mc": {k: {kk: v for kk, v in d.items() if kk != "P_menor"} for k, d in mc.items()},
                  "mat": R["materiales_usd"], "costos": R["costo_por_cantidad"], "budget": {k: (v["peor_caso_pct"], v["peor_caso_s"]) for k, v in budget.items()}}, indent=1, ensure_ascii=False))
for k in mc: print(k, {r: mc[k]["P_menor"][r] for r in (2.0, 3.0, 3.5, 4.0, 5.0)})
