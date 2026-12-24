"""Cálculos del retardo autoalimentado, revisión B (A3B). Escribe resultados_B.json y figuras/B_*.png.

Revisión B = A3 con las correcciones de la auditoría y de la revisión propia (ver informe, anexo A):
  * DONE del TPL5010-Q1 con un RC desde VDD (R_DN 1 MΩ, C_DN 4,7 µF): un único flanco en el primer
    intervalo. Con DONE a masa (A3) el primer WAKE puede no salir (SNAS679 §8.3.1 y figuras 8–9).
  * R_T recalculado para que el primer WAKE (t_R_EXT + t_RSTn + t_IP) caiga en 30 s y 50 s.
  * Retardo de habilitación discreto (A3B.6): C_H 10 µF y R_H a la gate de Q5 AO3400A; reemplaza a U3 TPS3808.
  * Versión V3 (A3B.10): Q5 es un par en serie Q5A–Q5B con las gates juntas; R_H pasa a 1,3 MΩ (ver bloque Q5).
  * Importación por courier sin despachante (V1): gestión 100 USD por envío (usuario; guía DHL 2026: 63 USD + 3 % de tributos).
  * U4 TPL5010DDCR (SNAS651A), sin calificación automotriz; C_F EEHZK1E471P (versión estándar).
  * Sensado del umbral de carga desde los nodos de alterna por un BAV70: el TL431 no queda
    alimentado desde C_F después del pulso (en A3 sí, por el diodo de cuerpo de Q_in).
  * Gate de Q1: R7 100 kΩ G–S ∥ DZ 10 V, R8 10 kΩ serie (corte a V_CF más bajo).
  * Presupuesto térmico con 55 °C de excursión; tensión de corte de Q1 con R_DS(on) especificado.

Fuentes (numeración del informe): TPL5010 SNAS651A [snas651] y TPL5010-Q1 SNAS679 [snas679];
TL431 [tl431]; AO3401A / AO3400A [ao3401, ao3400]; MB10S onsemi [mb10s]; BAV70 onsemi [bav70];
catálogo Panasonic ZK ABA0000C1229 [zk]. Valores supuestos marcados como "supuesto".
"""
import json, os
import numpy as np
from scipy.stats import beta
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from datos_placa import COMPONENTES, resumen

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figuras")
plt.rcParams.update({"font.size": 11, "legend.fontsize": 9, "axes.titlesize": 11, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
C_T, C_G, C_A, C_N = "#1f6f8b", "#b0502a", "#6b4fa0", "#666666"
R = {}
def save(name):
    plt.tight_layout(); plt.savefig(os.path.join(FIG, name), dpi=200); plt.close()
def cp(k, n, conf=0.95):
    """Intervalo de Clopper–Pearson bilateral; para k = 0 devuelve la cota superior unilateral."""
    a = 1 - conf
    if k == 0:
        return 0.0, float(1 - a ** (1 / n))
    return float(beta.ppf(a / 2, k, n - k + 1)), float(beta.ppf(1 - a / 2, k + 1, n - k))

# ============================================================ 1. tiempos (TPL5010-Q1)
a, b, c = 0.1972, -19.3450, 692.1201          # SNAS679 tabla 2, rango 10 < T ≤ 100 s
def T_of_R(Rohm):
    x = Rohm / 100.0
    return (a * x * x + b * x + c) / 100.0
def R_of_T(T):
    return 100 * (-b + np.sqrt(b * b - 4 * a * (c - 100 * T))) / (2 * a)
E192 = [100,101,102,104,105,106,107,109,110,111,113,114,115,117,118,120,121,123,124,126,127,129,130,132,133,135,137,138,
        140,142,143,145,147,149,150,152,154,156,158,160,162,164,165,167,169,172,174,176,178,180,182,184,187,189,191,193,
        196,198,200,203,205,208,210,213,215,218,221,223,226,229,232,234,237,240,243,246,249,252,255,258,261,264,267,271,
        274,277,280,284,287,291,294,298,301,305,309,312,316,320,324,328,332,336,340,344,348,352,357,361,365,370,374,379,
        383,388,392,397,402,407,412,417,422,427,432,437,442,448,453,459,464,470,475,481,487,493,499,505,511,517,523,530,
        536,542,549,556,562,569,576,583,590,597,604,612,619,626,634,642,649,657,665,673,681,690,698,706,715,723,732,741,
        750,759,768,777,787,796,806,816,825,835,845,856,866,876,887,898,909,920,931,942,953,965,976,988]
assert len(E192) == 192
E192_k = np.array([v * 100 for v in E192] + [v * 1000 for v in E192])     # 10,0 kΩ … 98,8 kΩ
# Arranque (SNAS679 figura 9): el primer WAKE sale al final del primer intervalo, que empieza después de
# leer R_EXT (t_R_EXT = 100 ms) y del pulso de RSTn (t_RSTn = 320 ms). Son valores típicos sin mín./máx.;
# se les da ±10 % (supuesto). t_VDD: desde el inicio del pulso hasta que VDD supera 1,8 V (2–20 ms, estimado).
off_nom, off_lo, off_hi = 0.010 + 0.42, 0.002 + 0.9 * 0.42, 0.020 + 1.1 * 0.42
var = {"V30": 30.0, "V50": 50.0}
tiempos = {}
for k, T in var.items():
    Tip = T - off_nom
    Ri = float(R_of_T(Tip)); Rs = float(E192_k[np.argmin(abs(E192_k - Ri))])
    x = Rs / 100; sens = (2 * a * x * x + b * x) / (a * x * x + b * x + c)
    tiempos[k] = {"T_objetivo_s": T, "T_IP_objetivo_s": round(Tip, 3), "R_ideal_ohm": round(Ri, 1),
                  "R_E192_ohm": Rs, "T_IP_con_R_s": round(T_of_R(Rs), 3),
                  "primer_WAKE_nominal_s": round(T_of_R(Rs) + off_nom, 3), "sensibilidad_dT_dR": round(sens, 3),
                  "R_A3_ohm": {"V30": 16.8e3, "V50": 20.5e3}[k],
                  "primer_WAKE_A3_si_saliera_s": round(T_of_R({"V30": 16.8e3, "V50": 20.5e3}[k]) + off_nom, 2)}
R["tiempos"] = tiempos
budget = {}
for k, T in var.items():
    s = tiempos[k]["sensibilidad_dT_dR"]
    e = {"oscilador a 25 °C, VDD 2,5 V (garantizado, ±0,5 %)": 0.5,
         "ajuste del intervalo (típico, ±0,6 %)": 0.6,
         "VDD 3,3 V frente a 2,5 V de la prueba (figuras 4–5, típico)": 0.5,
         "temperatura: 400 ppm/°C × 55 °C (máximo de SNAS651A)": 400e-6 * 55 * 100,
         "envejecimiento (0,24 %, típico)": 0.24,
         "R_T 0,1 % × sensibilidad": 0.1 * s,
         "TCR de R_T 25 ppm/°C × 55 °C × sensibilidad": 25e-6 * 55 * 100 * s,
         "redondeo E192 (determinístico)": abs(tiempos[k]["primer_WAKE_nominal_s"] - T) / T * 100,
         "arranque t_VDD + t_R_EXT + t_RSTn (±10 %, supuesto)": max(off_hi - off_nom, off_nom - off_lo) / T * 100}
    tot = sum(e.values()); rss = float(np.sqrt(sum(v * v for v in e.values())))
    budget[k] = {"items_pct": {kk: round(v, 3) for kk, v in e.items()}, "peor_caso_pct": round(tot, 2),
                 "rss_pct": round(rss, 2), "peor_caso_s": round(T * tot / 100, 2), "rss_s": round(T * rss / 100, 2),
                 "rango_peor_caso_s": [round(T * (1 - tot / 100), 2), round(T * (1 + tot / 100), 2)]}
R["presupuesto_tiempo"] = budget

# Retardo de habilitación discreto (reemplaza a U3 TPS3808 desde A3B.6): C_H de VDD a la gate de Q5 (AO3400A),
# R_H de la gate a masa. Al subir VDD la gate sigue a VDD por C_H; después decae con τ = R_H·C_H.
# Q5 mantiene HAB (gate de Q2) a masa mientras V_G ≥ V_th + 0,15 V; libera cuando V_G ≤ V_th − 0,10 V.
#   V_th AO3400A: 0,65–1,45 V a 25 °C (hoja de datos, V_DS = V_GS, 250 µA); deriva −3 mV/°C (supuesto), uso −20…+35 °C.
#   +0,15 V: Q5 hunde 0,3 mA (WAKE de 3,3 V por R12 + R9 = 11 kΩ) con V_DS < 0,5 V (supuesto, a verificar).
#   Par en serie (V3): la gate de Q5A está referida a N_S5, que queda a V_DS de Q5B sobre masa. Se toma V_DS(Q5B) ≤ 0,15 V
#   con 0,3 mA (supuesto, a verificar en banco: Q5B tiene 0,30 V de sobre-excitación); entonces V_hold sube 0,15 V y la suma
#   de las dos V_DS sigue < 0,5 V. La liberación la fija el primero que corta: con el V_th más bajo de los dos, es la de antes.
#   Con R_H 1,2 MΩ el mínimo daría 3,87 s (< 4 s); con 1,3 MΩ, 4,19 s, y la liberación máxima 27,0 s (< 28,5 s del primer WAKE).
#   −0,10 V: Q5 conduce menos de 80 µA y no impide que WAKE suba la gate de Q2 a más de 2,5 V (supuesto).
#   VDD: 3,201–3,399 V (HT7533-1).
#   C_H 10 µF 25 V X5R 1206: ±10 % tolerancia, ±5 % temperatura en el rango de uso, −5…−20 % de polarización a 3,3 V,
#   0…−10 % de envejecimiento en 3 años (supuestos de catálogo); R_H 1 %. Corriente de gate de Q5 despreciable
#   (supuesto: ≤ 20 nA a 3,3 V por gate, 2 gates: 52 mV sobre 1,3 MΩ; la hoja de datos da ≤ 100 nA a ±12 V).
RH, CH = 1.3e6, 10e-6
V_DSB = 0.15   # V_DS de Q5B con 0,3 mA (supuesto, a verificar)
tauH = RH * CH
VDDr = (3.201, 3.399)
Vth25 = (0.65, 1.45)
Vth_frio = Vth25[1] + 0.003 * 45
Vth_cal = Vth25[0] - 0.003 * 10
V_hold, V_rel = Vth_frio + 0.15 + V_DSB, Vth_cal - 0.10
fH_lo = 0.99 * 0.90 * 0.95 * 0.80 * 0.90
fH_hi = 1.01 * 1.10 * 1.05 * 0.95
tH_min = tauH * fH_lo * np.log(VDDr[0] / V_hold)
tH_rel_max = tauH * fH_hi * np.log(VDDr[1] / V_rel)
tH_nom = tauH * np.log(3.3 / 1.05)
# Prueba de fábrica (25 °C, pieza nueva): tiempo hasta que HAB sube con WAKE simulado (V_G ≈ V_th − 0,05 V).
f_fab = (0.99 * 0.90 * 0.80, 1.01 * 1.10 * 0.95)
t_fab = (tauH * f_fab[0] * np.log(3.3 / (Vth25[1] - 0.05)), tauH * f_fab[1] * np.log(3.3 / (Vth25[0] - 0.05)))
crit_fab = (7.6, 24.0)
# Comprobación del criterio: placa en el límite de 7,0 s con V_th máximo → mínimo en el uso; límite de 22 s con V_th mínimo
tau_7 = crit_fab[0] / np.log(3.3 / (Vth25[1] - 0.05))
hold_7 = tau_7 * 0.95 * 0.90 * np.log(VDDr[0] / V_hold)
tau_22 = crit_fab[1] / np.log(3.3 / (Vth25[0] - 0.05))
rel_22 = tau_22 * 1.05 * np.log(VDDr[1] / V_rel)
R["Q5"] = {"R_H_ohm": RH, "V_DS_Q5B_V": V_DSB, "par_en_serie": True, "C_H_uF": 10, "tau_s": tauH, "liberacion_nominal_s": round(tH_nom, 2),
           "factor_tau": [round(fH_lo, 3), round(fH_hi, 3)], "V_hold_V": round(V_hold, 3), "V_rel_V": round(V_rel, 3),
           "mantiene_min_s": round(tH_min, 2), "libera_max_s": round(tH_rel_max, 2),
           "margen_sobre_t_lim_s": round(tH_min - 4.0, 2),
           "fabrica_esperado_s": [round(t_fab[0], 2), round(t_fab[1], 2)], "criterio_fabrica_s": list(crit_fab),
           "en_uso_si_fabrica_7s": round(hold_7, 2), "en_uso_si_fabrica_22s": round(rel_22, 2),
           "carga_C_H_uC": round(CH * 3.3 * 1e6, 1), "caida_VCF_por_C_H_V": round(CH * 3.3 / 470e-6, 3),
           "requisitos": {"t_lim_s": 4.0, "primer_accionamiento_min_s": None},
           "U3_A3B5": {"TPS3808G01": "1,12 USD en LCSC (24/12/2026)", "rango_s": [4.10, 16.63]}}
R["Q5"]["requisitos"]["primer_accionamiento_min_s"] = budget["V30"]["rango_peor_caso_s"][0]
td_lo, td_hi = tH_min, tH_rel_max

# DONE: RC desde VDD. La entrada DONE lee alto sobre 0,7·VDD y bajo debajo de 0,3·VDD (tabla 7.5).
# El cruce real está entre esos dos niveles: t = τ·ln(1/(1−u)), u = 0,3 … 0,7.
RDN, CDN = 1.0e6, 4.7e-6
tau_lo = RDN * 0.99 * CDN * 0.9 * 0.70 * 0.95     # −10 % tolerancia, −30 % polarización a 3,3 V en 16 V 0805, −5 % temp.
tau_hi = RDN * 1.01 * CDN * 1.1 * 0.95 * 1.05      # +10 %, −5 % polarización mínima, +5 % temp.
t_dn = [tau_lo * np.log(1 / 0.7), tau_hi * np.log(1 / 0.3)]
R["DONE"] = {"R_DN_ohm": RDN, "C_DN_uF": 4.7, "tau_s": [round(tau_lo, 2), round(tau_hi, 2)],
             "flanco_s": [round(t_dn[0], 2), round(t_dn[1], 2)],
             "ventana_valida_s": [round(off_hi, 2), round(min(T_of_R(tiempos['V30']['R_E192_ohm']), 25.0), 1)],
             "carga_C_DN_uC": round(4.7 * 3.3, 1),
             "caida_VCF_por_C_DN_V": round(4.7e-6 * 3.3 / 470e-6, 3),
             "corriente_DONE_10nA_caida_V": round(10e-9 * RDN, 3),
             "nota": "La hoja de datos no da la corriente de entrada de DONE; con 1 MΩ, 100 nA de fuga bajarían el nivel final 0,1 V."}

# figura: secuencia de arranque y ventanas
fig, ax = plt.subplots(figsize=(7.2, 3.2))
rows = [("Pulso de línea 12 V (300 ms)", 0, 0.3, C_N),
        ("t_R_EXT + t_RSTn (0,42 s típ.)", 0.01, 0.43, "#999999"),
        (f"Flanco de DONE ({t_dn[0]:.1f}–{t_dn[1]:.1f} s)".replace(".", ","), t_dn[0], t_dn[1], C_A),
        (f"Q5A–Q5B liberan HAB ({td_lo:.1f}–{td_hi:.1f} s)".replace(".", ","), td_lo, td_hi, "#b3261e"),
        ("Primer WAKE V30 (peor caso)", *budget["V30"]["rango_peor_caso_s"], C_T),
        ("Primer WAKE V50 (peor caso)", *budget["V50"]["rango_peor_caso_s"], C_G)]
for i, (lab, t0, t1, col) in enumerate(rows):
    ax.barh(i, max(t1 - t0, 0.5), left=t0, color=col, alpha=0.85)
    ax.text(max(t1, t0 + 0.5) + 0.8, i, lab, va="center", fontsize=9)
for T, col in ((30, C_T), (50, C_G)):
    ax.axvspan(T - 5, T + 5, color=col, alpha=0.08)
ax.axvline(4, color="k", lw=0.8, ls="--"); ax.text(4.3, 5.6, "t_lím = 4 s", fontsize=8)
ax.set_yticks([]); ax.invert_yaxis(); ax.set_xlim(-1, 80); ax.set_xlabel("tiempo desde el inicio del pulso (s)")
ax.set_title("Revisión B: orden de eventos con tolerancias (bandas: ventanas ±5 s)")
save("B_secuencia.png")

# ============================================================ 2. consumo en reposo (desde C_F, después del pulso)
cons = [  # nombre, típico µA, máximo µA (None = sin máximo útil en hoja de datos), origen
    ("U2 HT7533-1 (I_SS)", 2.5, 4.0, "Holtek HT75xx-1 rev. 2.30: sin carga, 25 °C"),
    ("R_bleed 10 MΩ a 11–12,2 V", 1.1, 1.23, "ley de Ohm, ±1 %"),
    ("D5 zener 4,7 V a 3,3 V", 0.1, 1.0, "criterio de compra: I_R ≤ 1 µA a 3,6 V"),
    ("Q1 + Q2 en serie (I_DSS)", 0.01, 1.0, "AO3401A/AO3400A: 1 µA a 30 V, 25 °C"),
    ("Q4 (I_DSS, V_DS = V_CF)", 0.01, 1.0, "AO3400A: 1 µA a 30 V, 25 °C"),
    ("U_in TL431 apagado (I_off)", 0.1, 1.0, "TL431: I_off 0,1 típ., 1 µA máx. a 36 V"),
    ("D1: diodos superiores en inversa → BAV70 → divisor", 0.01, 10.0, "MB10S: 5 µA por diodo a 1000 V; a 11 V, sin dato"),
    ("U4 TPL5010", 0.035, 0.05, "SNAS651A, modo de operación"),
    ("C_H 10 µF: resistencia de aislamiento a 3,3 V", 0.001, 0.07, "MLCC ≥ 50 MΩ para 10 µF (supuesto de catálogo)"),
    ("D2 BAS116H, D6 BAV70 (inversa)", 0.001, 0.01, "pA a nA; despreciable"),
]
typ = sum(x[1] for x in cons); mx = sum(x[2] for x in cons)
mx_sin_puente = mx - 10.0 + 0.5
R["consumo_uA"] = {"items": [{"pieza": n, "tipico": t, "maximo": m, "origen": o} for n, t, m, o in cons],
                   "tipico_total": round(typ, 2), "maximo_total_hoja_de_datos": round(mx, 2),
                   "maximo_con_puente_0_5uA": round(mx_sin_puente, 2),
                   "C_F": "sin máximo aplicable: el catálogo da ≤ 0,01·C·V = 117,5 µA a 25 V después de 2 min, y avisa una corriente de recuperación mayor al primer uso tras almacenamiento",
                   "A3_camino_omitido": "En A3 el TL431 y su divisor quedaban alimentados desde C_F por el diodo de cuerpo de Q_in: ~32 µA del divisor + ~1,4 mA del TL431 mientras V_CF > 8,4 V."}
# A3: back-feed
R["A3_retroalimentacion"] = {"divisor_uA_a_11V": round(11 / 337e3 * 1e6, 1), "TL431_mA": round((11 - 2.5) / 6.6e3 * 1e3, 2),
                             "V_CF_de_apagado_V": round(2.495 * 337 / 100, 2),
                             "tiempo_para_caer_de_11_a_8_4_V_s": round(470e-6 * (11 - 8.41) / ((11 - 2.5) / 6.6e3 + 32e-6), 2)}

# ============================================================ 3. energía
CF = 470e-6
def i2t(Vf, C, Rt, Vcut):
    return np.maximum(Vf ** 2 - Vcut ** 2, 0) * C / (2 * Rt) * 1e3     # A²·ms
# Corte: Q1 tiene R_DS(on) especificado hasta V_GS = −2,5 V (≤ 85 mΩ). V_GS = −V_CF·100/(100+10).
Vcut_spec = 2.5 * 110 / 100
Vcut_typ = 1.6
Ce_w = CF * 0.8 * 0.9                    # −20 % de tolerancia y −10 % por frío y envejecimiento (supuesto)
V0_w = 10.8 - 2 * 0.65                   # pulso mínimo 10,8 V y dos diodos del puente a baja corriente
Rw = 2.0 + 0.085 + 0.048 + 0.08 + 0.02 + 0.10    # elemento calefactor máx. + Q1 + Q2 + pistas/juntas + C_F ESR + reserva
waits = {"V30": 35.0, "V50": 55.0}
def Imax_adm(req, t, Vcut=Vcut_spec, C=Ce_w, V0=V0_w, Rt=Rw):
    Vf = np.sqrt(req * 1e-3 * 2 * Rt / C + Vcut ** 2)
    return (V0 - Vf) * C / t
adm = {k: {f"{req}": round(float(Imax_adm(req, t)) * 1e6, 1) for req in (2.0, 3.0, 3.7)} for k, t in waits.items()}
wc = {}
for k, t in waits.items():
    for I in (typ * 1e-6, mx_sin_puente * 1e-6, 20e-6):
        Vf = V0_w - I * t / Ce_w
        wc[f"{k}_{I*1e6:.1f}uA"] = {"t_s": t, "Vf": round(Vf, 2), "I2t_corte_spec": round(float(i2t(Vf, Ce_w, Rw, Vcut_spec)), 2),
                                     "I2t_corte_1_6": round(float(i2t(Vf, Ce_w, Rw, 1.6)), 2)}
nom = {}
for k, T in var.items():
    V0 = 12 - 2 * 0.55; Vf = V0 - typ * 1e-6 * T / CF
    nom[k] = {"Vf": round(Vf, 2), "I2t_1_5ohm": round(float(i2t(Vf, CF, 1.5 + 0.15, Vcut_typ)), 1),
              "I2t_2ohm": round(float(i2t(Vf, CF, 2.0 + 0.15, Vcut_typ)), 1)}
R["energia"] = {"V0_peor_V": V0_w, "Ce_peor_uF": round(Ce_w * 1e6), "R_peor_ohm": round(Rw, 3),
                "V_corte_spec_V": round(Vcut_spec, 2), "corriente_admisible_uA": adm, "peor_caso": wc, "nominal": nom,
                "prueba_usuario": {"C_uF": 470, "V": 6.0, "E_mJ": round(0.5 * 470e-6 * 36 * 1e3, 2),
                                   "I2t_descarga_completa_A2ms": round(36 * 470e-6 / (2 * 2.3) * 1e3, 2),
                                   "I2t_hasta_2_75V_A2ms": round(float(i2t(6.0, 470e-6, 2.3, Vcut_spec)), 2)},
                "E_max_mJ": {"VCF_V": 11.9, "nominal": round(0.5 * CF * 11.9 ** 2 * 1e3, 1), "C_mas_20": round(0.5 * CF * 1.2 * 11.9 ** 2 * 1e3, 1)},
                "aceptacion_VCF": "V_CF ≥ V_línea − 1,3 V al final del pulso (9,5 V con 10,8 V)"}
# rango de retardos de la aplicación (30–60 s según la profundidad): R_T, primer WAKE y energía en el peor caso
rango = []
for T in (30, 35, 40, 45, 50, 55, 60):
    Ri = float(R_of_T(T - off_nom)); Rs = float(E192_k[np.argmin(abs(E192_k - Ri))]); tw = T + 5.0
    Vf = V0_w - mx_sin_puente * 1e-6 * tw / Ce_w
    rango.append({"T_s": T, "R_E192_ohm": Rs, "primer_WAKE_nominal_s": round(T_of_R(Rs) + off_nom, 2), "espera_peor_s": tw,
                  "I_adm_uA": {f"{q}": round(float(Imax_adm(q, tw)) * 1e6, 1) for q in (2.0, 3.0, 3.7)},
                  "I2t_peor_consumo_max_A2ms": round(float(i2t(Vf, Ce_w, Rw, Vcut_spec)), 2)})
R["rango_aplicacion"] = rango
# figura: corriente de reposo admisible
Is = np.linspace(0, 40e-6, 200)
plt.figure(figsize=(6.6, 3.4))
for k, col in (("V30", C_T), ("V50", C_G)):
    Vf = V0_w - Is * waits[k] / Ce_w
    plt.plot(Is * 1e6, i2t(Vf, Ce_w, Rw, Vcut_spec), color=col, label=f"{k}, espera {waits[k]:.0f} s")
for req, ls in ((2.0, ":"), (3.7, "--")):
    plt.axhline(req, color="k", lw=0.8, ls=ls)
    plt.text(39.5, req + 0.25, f"{req:.1f} A²·ms".replace(".", ","), ha="right", fontsize=9)
plt.axvspan(typ, mx_sin_puente, color=C_N, alpha=0.12)
plt.text((typ + mx_sin_puente) / 2, 0.6, "piezas sin C_F:\ntípico–máximo", ha="center", fontsize=8)
plt.xlabel("corriente total de reposo desde C_F (µA)"); plt.ylabel("I²t peor caso (A²·ms)")
plt.title("Peor caso (10,8 V, 338 µF, 2,33 Ω, corte 2,75 V) según el consumo")
plt.ylim(0, 16); plt.legend(loc="upper right"); save("B_admisible.png")

# Monte Carlo
rng = np.random.default_rng(11); N = 1_000_000
Vp = rng.uniform(10.8, 13.2, N); V0 = Vp - 2 * rng.uniform(0.45, 0.65, N)
C = CF * rng.uniform(0.8, 1.2, N) * rng.uniform(0.9, 1.0, N)
Ist = rng.uniform(typ, mx_sin_puente, N) * 1e-6
Rt = rng.uniform(1.0, 2.0, N) + rng.uniform(0.04, 0.085, N) + rng.uniform(0.02, 0.048, N) + rng.uniform(0.02, 0.10, N)
Vc = rng.uniform(Vcut_typ, Vcut_spec, N)
Tt = {"V30": rng.uniform(25, 35, N), "V50": rng.uniform(45, 55, N)}
reqs = [2.0, 3.0, 3.7, 5.0]
mc = {}
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.1))
for k, col in (("V30", C_T), ("V50", C_G)):
    E = i2t(V0 - Ist * Tt[k] / C, C, Rt, Vc)
    d = {"mediana": round(float(np.median(E)), 2), "p0_1": round(float(np.percentile(E, 0.1)), 2), "min": round(float(E.min()), 2)}
    for r in reqs:
        kk = int(np.sum(E < r)); lo, hi = cp(kk, N)
        sup1 = float(beta.ppf(0.95, kk + 1, N - kk)) if kk > 0 else float(1 - 0.05 ** (1 / N))
        d[f"P_menor_{r}"] = {"casos": kk, "estimado": kk / N, "IC95_bilateral": [lo, hi], "cota_sup_unilateral_95": sup1}
    mc[k] = d
    ax[0].hist(E, bins=200, density=True, color=col, alpha=0.55, label=f"{k}: mediana {np.median(E):.1f}".replace(".", ","))
ax[0].set_xlabel("I²t entregado (A²·ms)"); ax[0].set_ylabel("densidad"); ax[0].legend(fontsize=9)
ax[0].axvline(3.7, color="k", lw=0.8, ls="--")
# sensibilidad: corriente de C_F agregada
extra = np.array([0, 5, 10, 15, 20, 30]) * 1e-6
for k, col in (("V30", C_T), ("V50", C_G)):
    pp = []
    for I in extra:
        E = i2t(V0 - (Ist + I) * Tt[k] / C, C, Rt, Vc); pp.append(max(float(np.mean(E < 3.7)), 0.5 / N))
    ax[1].semilogy(extra * 1e6, pp, "o-", color=col, label=k)
ax[1].set_xlabel("fuga adicional de C_F (µA)"); ax[1].set_ylabel("P(I²t < 3,7 A²·ms)"); ax[1].legend(fontsize=9)
ax[1].set_ylim(1e-7, 1)
fig.suptitle("Monte Carlo de 10⁶ casos (consumo de piezas típico–máximo; fuga de C_F aparte)", fontsize=11)
save("B_montecarlo.png")
R["montecarlo"] = {"N": N, "semilla": 11, "resultados": mc,
                   "nota": "0 casos en 10⁶ → cota superior unilateral 95 % = 3,0 × 10⁻⁶ (Clopper–Pearson)."}

# ============================================================ 4. carga por Q_in (lineal)
# Mientras V_CF es bajo, la caída en R_s + F1 baja el nodo de sensado y el TL431 regula: Q_in trabaja en zona lineal.
# Corriente ≈ (V_línea − V_umbral_línea)/R_serie. Peor caso para el tiempo: 10,8 V, umbral 10,2 V, R_serie 4,7 + 15 Ω.
Rser = {"min": 4.7 + 2.5, "max": 4.7 + 15.0}         # F1: PTC 1206 de 0,1 A, 2,5–15 Ω (rango típico de catálogo, supuesto)
# Umbral de línea: V = V_REF·(1 + R_U1/R_U2) + I_REF·R_U1 + V_F(D6) + V_F(D1).
# TL431B: V_REF 2,495 V ±0,5 % a 25 °C, ±17 mV adicionales en temperatura (supuesto conservador de la desviación);
# I_REF 2 µA típ., 4 µA máx. + 1,2 µA de desviación en temperatura (SLVS543S). Divisor 24,9 k / 10,0 k al 1 %.
# Caídas de diodo a corriente de sensado (≈ 0,3 mA): 0,75–1,15 V entre los dos, −20 a +60 °C (supuesto).
RU1, RU2 = 24.9e3, 10.0e3
def Vth_of(vref, r1, r2, iref, vf):
    return vref * (1 + r1 / r2) + iref * r1 + vf
Vth = {"min": round(Vth_of(2.495 * 0.995 - 0.017, RU1 * 0.99, RU2 * 1.01, 0.0, 0.75), 3),
       "nom": round(Vth_of(2.495, RU1, RU2, 2e-6, 0.95), 3),
       "max": round(Vth_of(2.495 * 1.005 + 0.017, RU1 * 1.01, RU2 * 0.99, 5.2e-6, 1.15), 3)}
Vth_A3div = round(Vth_of(2.495 * 1.005 + 0.017, 249e3 * 1.01, 100e3 * 0.99, 5.2e-6, 1.15), 3)   # divisor 249 k/100 k con I_REF
I_lin_min = (10.8 - Vth["max"]) / Rser["max"]
t_carga_max = CF * 1.2 * (10.8 - 1.3) / I_lin_min
I_lin_max = (13.2 - Vth["min"]) / Rser["min"]
E_Qin = 0.5 * CF * 1.2 * Vth["max"] ** 2
R["carga"] = {"umbral_linea_V": Vth, "umbral_max_con_divisor_249k_V": Vth_A3div,
              "I_REF_error_max_V": round(5.2e-6 * RU1 * 1.01, 3), "R_serie_ohm": Rser, "I_lineal_min_A": round(I_lin_min, 3),
              "t_carga_peor_s": round(t_carga_max, 3), "I_lineal_max_A": round(I_lin_max, 2),
              "P_Qin_pico_W": round(Vth["nom"] * I_lin_max, 2), "E_Qin_mJ": round(E_Qin * 1e3, 1),
              "nota": "Peor caso de tiempo (10,8 V, umbral máximo calculado, 19,7 Ω): fase lineal más 5τ, dentro de 300 ms. Potencia pico en Q_in contra figuras 9–10 de AO3401A."}

# ============================================================ 5. lista de materiales y costo
from datos_placa import tipo_pieza as tipo
smd = [c for c in COMPONENTES if not c["mano"]]
tipos = sorted({tipo(c) for c in smd})
res = resumen()
mat = res["materiales_usd"]
from costo_B import precio
BROKER = 100   # gestión del courier por envío (V1; usuario, respaldado por la guía DHL 2026)
costos = {N: precio(N, mat, res["juntas_smd"], len(tipos), broker=BROKER) for N in (10, 100, 1000, 5000)}
costos_con_desp = {N: precio(N, mat, res["juntas_smd"], len(tipos), broker=350)["puesta"] for N in (1000, 5000)}
costos_dhl = {k: precio(1000, mat, res["juntas_smd"], len(tipos), broker=b)["puesta"] for k, b in (("rutina_78", 78), ("formal_198", 198), ("formal_fisica_343", 343))}
R["bom"] = [{k: c[k] for k in ("ref", "desc", "lcsc", "cant", "usd", "usd_src", "pkg", "juntas", "crit", "mano")} for c in COMPONENTES]
R["placa"] = dict(res, tipos_smd=len(tipos))
R["materiales_usd"] = round(mat, 4)
R["costo_por_cantidad"] = {N: {k: round(v, 6) for k, v in c_.items()} for N, c_ in costos.items()}
for N, c_ in costos.items():
    assert abs(sum(v for k, v in c_.items() if k != "puesta") - c_["puesta"]) < 1e-9, N
R["costo_con_despachante"] = {N: round(v, 3) for N, v in costos_con_desp.items()}
R["costo_1000_segun_tramite_DHL"] = {k: round(v, 3) for k, v in costos_dhl.items()}
R["gestion_courier_usd"] = BROKER
# rechazo en la prueba al 100 %: costo por placa buena
R["costo_por_placa_buena_1000"] = {f"{r}": round(costos[1000]["puesta"] / (1 - r), 3) for r in (0.0, 0.01, 0.03, 0.05)}

json.dump(R, open(os.path.join(HERE, "resultados_B.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({"tiempos": R["tiempos"], "budget": {k: (v["peor_caso_pct"], v["rango_peor_caso_s"]) for k, v in budget.items()},
                  "Q5": R["Q5"], "DONE": R["DONE"], "cons": (typ, mx, mx_sin_puente), "adm": adm, "wc": wc, "nom": nom,
                  "mc": {k: {kk: (v if not isinstance(v, dict) else (v["casos"], v["cota_sup_unilateral_95"])) for kk, v in d.items()} for k, d in mc.items()},
                  "carga": R["carga"], "A3fb": R["A3_retroalimentacion"], "mat": mat, "placa": R["placa"],
                  "costo": {N: v["puesta"] for N, v in R["costo_por_cantidad"].items()}, "condesp": R["costo_con_despachante"], "dhl": R["costo_1000_segun_tramite_DHL"]},
                 indent=1, ensure_ascii=False))
