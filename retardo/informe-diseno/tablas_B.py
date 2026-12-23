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
     r"\caption{Lista de materiales y conexiones de la revisión B (de \texttt{datos\_placa.py}). Juntas: totales y críticas para P3. USD a 1000 u; «sup» = sin cotización.}\label{tab:bom}\\",
     r"\toprule Ref. & Descripción & Encaps. & Cant. & USD & Juntas & Crít. & Conexiones\\\midrule\endfirsthead",
     r"\toprule Ref. & Descripción & Encaps. & Cant. & USD & Juntas & Crít. & Conexiones\\\midrule\endhead"]
for x in COMPONENTES:
    usd = c(x["usd"], 4) + (" sup" if x["usd_src"] == "sup" else "")
    o.append(f"{tex(x['ref'])} & {tex(x['desc'])} & {tex(x['pkg'])} & {x['cant']} & {usd} & {x['juntas']}{'*' if x['mano'] else ''} & {x['crit']} & {tex(x['red'])}\\\\")
p = R["placa"]
o.append(r"\midrule \multicolumn{4}{l}{Total (* = a mano)} & " + c(R["materiales_usd"], 4) + f" & {p['juntas_smd']}+{p['juntas_mano']}* & {p['criticas_smd']}+{p['criticas_mano']}* & \\\\")
o.append(r"\bottomrule\end{longtable}}")
open(os.path.join(HERE, "tab_B_bom.tex"), "w").write("\n".join(o))
o = [r"{\small\begin{tabular}{>{\raggedright}p{6.2cm}rr>{\raggedright\arraybackslash}p{5.2cm}}", r"\toprule Consumo desde $C_F$ & Típ. µA & Máx. µA & Origen\\\midrule"]
CITA = {"U3": "tps3808ds", "U2": "ht7533", "Q1 + Q2": "aos,ao3401ds", "Q4": "aos", "U\\_in": "tl431", "U_in": "tl431",
        "D1": "mb10s", "U4": "snas679", "D2": "bas116,bav70"}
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
desp = {n: (350 / int(n) if int(n) >= 1000 else 0.0) for n in Ns}
out.append("Derechos (19~\\% sobre CIF) & " + " & ".join(f2(C[n]["impuestos_despacho"] - desp[n]) for n in Ns) + r"\\")
out.append("Despachante (350~USD por envío) & " + " & ".join(f2(desp[n]) if desp[n] else "—" for n in Ns) + r"\\\midrule")
out.append(r"\textbf{Puesta} & " + " & ".join(r"\textbf{" + f2(C[n]["puesta"]) + "}" for n in Ns) + r"\\")
out.append("Puesta sin despachante & " + " & ".join(f2(C[n]["puesta"] - desp[n]) for n in Ns) + r"\\")
out.append("Por placa buena, 3~\\% de rechazo final & " + " & ".join(f2(C[n]["puesta"] / 0.97) for n in Ns) + r"\\")
out.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_costo.tex"), "w").write("\n".join(out))
