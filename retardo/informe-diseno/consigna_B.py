"""Consigna C1 de tensión de entrada (CONSIGNAS.md, usuario 25/12/2026): umbral de subtensión calculado.

U_SUB es la tensión de línea que, en el peor caso, deja en C_F la energía mínima al final del tiempo máximo de espera.
Mismas ecuaciones de peor caso que disenos_B (sección «Energía» del informe):
    I²t = (V_f² − V_corte²) · C_e / (2 R_w),   V_f = V_0 − I_consumo · t / C_e
de donde V_0 = sqrt(2 R_w I²t / C_e + V_corte²) + I_consumo · t / C_e, y la línea es V_0 más la caída de dos diodos del
puente al final de la carga (0,69 V cada uno a −20 °C, valor de la simulación eléctrica con el modelo ajustado a la
figura 5 de la hoja MB10S [mb10sf]).
Datos: C_e (peor caso), V_corte de resultados_B.json; R_w y consumo máximo de disenos_B.json para el diseño pedido.
Escribe consigna_B.json y tab_B_usub.tex. No requiere ngspice.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIS = sys.argv[1] if len(sys.argv) > 1 else "N5"
V_DIODO = 0.69          # V por diodo del puente al final de la carga, −20 °C (simulacion_B, sección «Resultados»)
E_MIN = (2.0, 3.0, 3.7)  # A²·ms: rango supuesto de la energía que corta el hilo sumergido (no medida)
T_MAX = (35.0, 55.0, 65.0)  # s: fin de la ventana de V30, V50 y del retardo máximo del rango (60 s + 5 s)

RB = json.load(open(os.path.join(HERE, "resultados_B.json")))["energia"]
D = json.load(open(os.path.join(HERE, "disenos_B.json")))[DIS]
Ce = RB["Ce_peor_uF"] * 1e-6; Vc = RB["V_corte_spec_V"]; Rw = D["Rw_ohm"]; I = D["consumo_max_uA"] * 1e-6

def v0(E, t):
    return (2 * Rw * E * 1e-3 / Ce + Vc ** 2) ** 0.5 + I * t / Ce

out = dict(diseno=DIS, Ce_F=Ce, V_corte_V=Vc, Rw_ohm=Rw, consumo_A=I, V_diodo_V=V_DIODO,
           U_SUB={f"{E}": {f"{t:g}": dict(V_CF=v0(E, t), linea=v0(E, t) + 2 * V_DIODO) for t in T_MAX} for E in E_MIN},
           umbral_actual_V=[9.23, 10.22])
# Consigna C1.2 (usuario, 25/12/2026): «El valor de subtensión debe ser fijo». Un único U_SUB para toda la placa y todas
# las variantes: el del peor caso del rango, tiempo máximo 65 s y energía 3,7 A²·ms (el máximo del rango supuesto,
# mientras el corte sumergido no esté medido).
out["U_SUB_fijo"] = dict(E_A2ms=max(E_MIN), t_s=max(T_MAX), linea_V=v0(max(E_MIN), max(T_MAX)) + 2 * V_DIODO)
# Mismo cálculo con dos C_F en paralelo (2 × RST470): C_e al doble; R_w y consumo los del diseño (la ESR en paralelo
# baja y R_w real es menor, así que el valor es conservador). Estimación: 2 × RST470 no es un diseño de disenos_B.
Ce2 = 2 * Ce
out["U_SUB_fijo_2xC"] = dict(C_e_F=Ce2, linea_V=(2 * Rw * max(E_MIN) * 1e-3 / Ce2 + Vc ** 2) ** 0.5 + I * max(T_MAX) / Ce2 + 2 * V_DIODO)
json.dump(out, open(os.path.join(HERE, "consigna_B.json"), "w"), indent=1, ensure_ascii=False)

c = lambda x: f"{x:.2f}".replace(".", ",")
o = [r"\begin{tabular}{@{}lccc@{}}",
     r"\toprule Energía mínima & \multicolumn{3}{c}{U\_SUB: línea mínima (V) para el peor caso al final de} \\",
     r"(\Asms) & 35~s (V30) & 55~s (V50) & 65~s (60~s + 5)\\\midrule"]
for E in E_MIN:
    o.append(f"{c(E).rstrip('0').rstrip(',')} & " + " & ".join(c(out['U_SUB'][f'{E}'][f'{t:g}']['linea']) for t in T_MAX) + r"\\")
o.append(r"\midrule\multicolumn{4}{@{}l}{\textbf{U\_SUB fijo} (3,7~\Asms, 65~s): " + c(out["U_SUB_fijo"]["linea_V"]) + r"~V con un RST470; " + c(out["U_SUB_fijo_2xC"]["linea_V"]) + r"~V con 2 × RST470 (estimación)}\\")
o.append(r"\bottomrule\end{tabular}")
open(os.path.join(HERE, "tab_B_usub.tex"), "w").write("\n".join(o) + "\n")
print("\n".join(o))

# A3B.19: U_SUB fijo de cada diseño del rediseño, con su C_e, R_w y consumo (disenos_B.json), contra el umbral simulado
# (simulacion_c1_B.json: U_bloq mínimo entre 24 sorteos de Monte Carlo y la esquina de umbral bajo del escenario 5). C1.2 cumple si U_bloq_min ≥ U_SUB.
DD = json.load(open(os.path.join(HERE, "disenos_B.json")))
fc1 = os.path.join(HERE, "simulacion_c1_B.json")
SC = json.load(open(fc1))["disenos"] if os.path.exists(fc1) else {}
out["c1"] = {}
o = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{@{}lrrrrrrl@{}}",
     r"\toprule Diseño & $C_e$ peor (µF) & $R_w$ ($\Omega$) & Consumo (µA) & U\_SUB fijo (V) & U\_bloq mín. (V) & Margen (V) & C1.2\\\midrule"]
for k in ("N6", "N7", "N8", "N9", "N10"):
    if k not in DD: continue
    d = DD[k]; ce = d["Ce_peor_uF"] * 1e-6; rw = d["Rw_ohm"]; ic = d["consumo_max_uA"] * 1e-6
    us = (2 * rw * max(E_MIN) * 1e-3 / ce + Vc ** 2) ** 0.5 + ic * max(T_MAX) / ce + 2 * V_DIODO
    ub = SC.get(k, {}).get("resumen", {}).get("U_bloq_min")
    ze = SC.get(k, {}).get("zona", {}).get("U_bloq_esquina")      # escenario 5: esquina de umbral bajo
    if ub is not None and ze is not None:
        ub = min(ub, ze)
    out["c1"][k] = dict(C_e_F=ce, Rw_ohm=rw, consumo_A=ic, U_SUB_V=us, U_bloq_min_V=ub, cumple=(ub is not None and ub >= us))
    o.append(f"{k} & {ce * 1e6:.0f} & {c(rw)} & {c(ic * 1e6)} & {c(us)} & " + (f"{c(ub)} & {c(ub - us)} & " + ("cumple" if ub >= us else "no cumple") if ub else "— & — & sin simulación") + r"\\")
# alternativa R_UH (descartada): fuga resistiva V_CF/(R_UH + R_U1∥R_U2) durante la espera. Con consumo constante I y fuga
# resistiva R, V(t) = (V0 + I·R)·exp(−t/(R·C)) − I·R: V0 = (V_fin + I·R)·exp(t/(R·C)) − I·R.
import math
out["c1_RUH"] = {}
if "N8" in DD:
    d = DD["N8"]; ce = d["Ce_peor_uF"] * 1e-6; rw = d["Rw_ohm"]; ic = d["consumo_max_uA"] * 1e-6
    vf = (2 * rw * max(E_MIN) * 1e-3 / ce + Vc ** 2) ** 0.5
    for RM in (1.0, 4.7, 10.0):
        Rl = RM * 1e6 + 35.7e3 * 10e3 / 45.7e3
        v0 = (vf + ic * Rl) * math.exp(max(T_MAX) / (Rl * ce)) - ic * Rl
        us = v0 + 2 * V_DIODO
        out["c1_RUH"][f"{RM:g}"] = dict(U_SUB_V=us, fuga_inicial_uA=v0 / Rl * 1e6)
        o.append(f"N8 + R\\_UH {f'{RM:g}'.replace('.', ',')}~M$\\Omega$* & {ce * 1e6:.0f} & {c(rw)} & {c(ic * 1e6)} + {c(v0 / Rl * 1e6)} & {c(us)} & "
                 f"{c(out['c1']['N8']['U_bloq_min_V'])} & {c(out['c1']['N8']['U_bloq_min_V'] - us)} & " + ("cumple" if out['c1']['N8']['U_bloq_min_V'] >= us else "no cumple") + r"\\")
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_usub_c1.tex"), "w").write("\n".join(o) + "\n")
json.dump(out, open(os.path.join(HERE, "consigna_B.json"), "w"), indent=1, ensure_ascii=False)
