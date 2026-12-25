"""Tablas LaTeX de la revisión B generadas desde datos_placa.py y resultados_B.json (sin redondeos a mano)."""
import json, os
from datos_placa import COMPONENTES
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "resultados_B.json")))
def tex(s):
    s = str(s)
    for a, b in (("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"), ("→", r"$\to$"), ("–", "--"), ("∥", r"$\parallel$")):
        s = s.replace(a, b)
    return s
def c(v, d=2):
    return f"{v:.{d}f}".replace(".", ",")
o = [r"{\scriptsize\setlength{\tabcolsep}{3pt}\begin{longtable}{>{\raggedright}p{1.1cm}>{\raggedright}p{5.0cm}>{\raggedright}p{1.4cm}rrrr>{\raggedright\arraybackslash}p{3.6cm}}",
     r"\caption{Antecedente: lista de materiales y conexiones de V3, configuración \texttt{cf1381d5} (de \texttt{datos\_placa.py}). Juntas: totales y críticas para P3. USD a 1000 u. Sin marca: verificado en LCSC el 24/12/2026 (código, fabricante, encapsulado y precio); «A3»: heredado de A3 sin re-verificar; «sup»: sin cotización.}\label{tab:bom}\\",
     r"\toprule Ref. & Descripción & Encaps. & Cant. & USD & Juntas & Crít. & Conexiones\\\midrule\endfirsthead",
     r"\toprule Ref. & Descripción & Encaps. & Cant. & USD & Juntas & Crít. & Conexiones\\\midrule\endhead"]
for x in COMPONENTES:
    usd = c(x["usd"], 4) + {"sup": " sup", "A3": " A3"}.get(x["usd_src"], "")
    o.append(f"{tex(x['ref'])} & {tex(x['desc'])} & {tex(x['pkg'])} & {x['cant']} & {usd} & {x['juntas']}{'*' if x['mano'] else ''} & {x['crit']} & {tex(x['red'])}\\\\")
p = R["placa"]
o.append(r"\midrule \multicolumn{4}{l}{Total (* = a mano)} & " + c(R["materiales_usd"], 4) + f" & {p['juntas_smd']}+{p['juntas_mano']}* & {p['criticas_smd']}+{p['criticas_mano']}* & \\\\")
o.append(r"\bottomrule\end{longtable}}")
open(os.path.join(HERE, "tab_B_bom.tex"), "w").write("\n".join(o))
o = [r"{\small\begin{tabular}{>{\raggedright}p{6.2cm}rr>{\raggedright\arraybackslash}p{5.2cm}}", r"\toprule Consumo desde $C_F$ & Típ. µA & Máx. µA & Origen\\\midrule"]
CITA = {"U2": "ht7533", "Q1 + Q2": "ao3401soa,aods", "Q4": "aods", "U\\_in": "tl431", "U_in": "tl431",
        "D1": "mb10s", "U4": "snas651", "D2": "bas116,bav70"}
for it in R["consumo_uA"]["items"]:
    k = next((v for p, v in CITA.items() if it["pieza"].startswith(p)), None)
    ci = f" \\cite{{{k}}}" if k else ""
    o.append(f"{tex(it['pieza'])} & {c(it['tipico'],3)} & {c(it['maximo'],2)} & {tex(it['origen'])}{ci}\\\\")
cu = R["consumo_uA"]
o.append(r"\midrule Total & " + c(cu["tipico_total"]) + " & " + c(cu["maximo_total_hoja_de_datos"]) + r" & con la cota del puente a 1000 V\\")
o.append(r"Total con el puente acotado a 0,5 µA (criterio de banco) & & " + c(cu["maximo_con_puente_0_5uA"]) + r" & usado en el peor caso\\")
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_consumo.tex"), "w").write("\n".join(o))
o = [r"{\small\begin{tabular}{>{\raggedright}p{9.6cm}rr}", r"\toprule Término (\%) & V30 & V50\\\midrule"]
bt, bg = R["presupuesto_tiempo"]["V30"], R["presupuesto_tiempo"]["V50"]
for k in bt["items_pct"]:
    o.append(f"{tex(k)} & {c(bt['items_pct'][k])} & {c(bg['items_pct'][k])}\\\\")
o.append(r"\midrule Suma (peor caso) & " + c(bt["peor_caso_pct"]) + " & " + c(bg["peor_caso_pct"]) + r"\\")
o.append(r"Raíz de suma de cuadrados & " + c(bt["rss_pct"]) + " & " + c(bg["rss_pct"]) + r"\\")
o.append(r"Primer WAKE, peor caso (s) & " + "–".join(c(v, 1) for v in bt["rango_peor_caso_s"]) + " & " + "–".join(c(v, 1) for v in bg["rango_peor_caso_s"]) + r"\\")
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_tiempo.tex"), "w").write("\n".join(o).replace("–", "--"))
print("ok")

# ---- costo por placa, desde resultados_B.json (columnas que suman el total)
C = R["costo_por_cantidad"]
Ns = ["10", "100", "1000", "5000"]
def f2(x): return f"{x:.3f}".replace(".", ",")
filas = [("Materiales (con 3~\\% de merma)", "materiales"), ("Ensamblado", "ensamblado"), ("PCB y varios", "pcb_varios"),
         ("Comisión 2~\\% sobre lo anterior", "comision_2"), ("Flete", "flete")]
out = [r"{\small\begin{tabular}{lrrrr}", r"\toprule & 10 u & 100 u & 1000 u & 5000 u\\\midrule"]
for lab, k in filas:
    out.append(lab + " & " + " & ".join(f2(C[n][k]) for n in Ns) + r"\\")
GEST = R["gestion_courier_usd"]                 # el mismo valor que usa calculo_B.py (100 USD por envío)
desp = {n: (GEST / int(n) if int(n) >= 1000 else 0.0) for n in Ns}
out.append("Derechos (19~\\% sobre CIF) & " + " & ".join(f2(C[n]["impuestos_despacho"] - desp[n]) for n in Ns) + r"\\")
out.append(f"Gestión del courier ({GEST:.0f}~USD por envío, desde 1000~u) & " + " & ".join(f2(desp[n]) if desp[n] else "—" for n in Ns) + r"\\\midrule")
out.append(r"\textbf{Puesta} & " + " & ".join(r"\textbf{" + f2(C[n]["puesta"]) + "}" for n in Ns) + r"\\")
out.append("Puesta sin gestión del courier & " + " & ".join(f2(C[n]["puesta"] - desp[n]) for n in Ns) + r"\\")
out.append("Por placa buena, 3~\\% de rechazo final & " + " & ".join(f2(C[n]["puesta"] / 0.97) for n in Ns) + r"\\")
out.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_costo.tex"), "w").write("\n".join(out))

# ---- objetivo de diseño: estado de las cinco magnitudes y umbral de conveniencia de mejoras
PB = json.load(open(os.path.join(HERE, "resultados_prob_B.json")))
def sci2(x):
    m, e = f"{x:.1e}".split("e")
    return f"${m.replace('.', '{,}')}\\cdot10^{{{int(e)}}}$"
T = PB["tot"]
o = [r"{\small\begin{tabular}{>{\raggedright}p{3.0cm}lll>{\raggedright\arraybackslash}p{3.4cm}}",
     r"\toprule Magnitud & Revisión B (geo) & Rango (lo–hi) & A3 (geo) & Qué la domina\\\midrule"]
DOM = {"P1": "U4 con salida en corto y retardo Q5 inoperante", "P2": "precisión degradada de U4 (tasa por analogía)",
       "P3": f"juntas de soldadura ({PB['juntas_frac_P3']*100:.0f}~\\%)", "P4": "precisión degradada de U4 (tasa por analogía)"}
o.append(r"Costo por placa, 1000~u & " + f"{C['1000']['puesta']:.2f}".replace(".", ",") + r"~USD & — & — & derechos y materiales\\")
for k in ("P1", "P2", "P3", "P4"):
    o.append(f"{k} & {sci2(T['geo'][k])} & {sci2(T['lo'][k])}–{sci2(T['hi'][k])} & {sci2(PB['A3_tot']['geo'][k])} & {DOM[k]}\\\\")
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_objetivo.tex"), "w").write("\n".join(o))

M = PB["mejoras"]
KS = (1e3, 1e4, 1e5)
o = [r"{\small\begin{tabular}{>{\raggedright}p{6.4cm}r" + "r" * len(KS) + "}",
     r"\toprule & & \multicolumn{" + str(len(KS)) + r"}{c}{Costo máximo que se justifica, USD por placa}\\",
     r"Mejora (acumulada) & $\Delta P_3$ & " + " & ".join(f"$k_3$ = {int(k):,}".replace(",", ".") for k in KS) + r"\\\midrule"]
for (lab, _, p3), (_, _, p3prev) in zip(M[1:4], M[0:3]):
    d = p3prev - p3
    o.append(f"{tex(lab)} & {sci2(d)} & " + " & ".join(f"{d*k:.3f}".replace(".", ",") for k in KS) + r"\\")
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_conviene.tex"), "w").write("\n".join(o))

# ---- rango de retardos de la aplicación (30–60 s)
RA = R["rango_aplicacion"]
o = [r"{\small\setlength{\tabcolsep}{4pt}\begin{tabular}{rrrrrrr}",
     r"\toprule Retardo & $R_T$ (E192) & Primer WAKE & Espera peor & \multicolumn{2}{c}{Corriente admisible (µA)} & $I^2t$ peor caso\\",
     r"objetivo (s) & (kΩ) & nominal (s) & caso (s) & 2~\Asms & 3,7~\Asms & con " + c(R["consumo_uA"]["maximo_con_puente_0_5uA"], 1) + r"~µA (\Asms)\\\midrule"]
for r_ in RA:
    o.append(f"{r_['T_s']} & {r_['R_E192_ohm']/1e3:.1f} & {r_['primer_WAKE_nominal_s']:.2f} & {r_['espera_peor_s']:.0f} & "
             f"{r_['I_adm_uA']['2.0']:.1f} & {r_['I_adm_uA']['3.7']:.1f} & {r_['I2t_peor_consumo_max_A2ms']:.2f}\\\\".replace(".", ","))
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_rango.tex"), "w").write("\n".join(o))
