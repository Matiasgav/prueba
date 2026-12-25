"""Tablas LaTeX de la consigna C1 (A3B.19) desde simulacion_c1_B.json: máximos de cada pieza contra su hoja, umbrales de sub y
sobretensión por Monte Carlo, tiempos de subida y rampa lenta. Cada veredicto lo decide este script con el número."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "simulacion_c1_B.json")))
DIS = list(R["disenos"])
c = lambda x, n=2: f"{x:.{n}f}".replace(".", ",")
NOM = {"VKA_TL431": r"$V_{KA}$ TL431", "VCE_Qc": r"$V_{CE}$ Q\_c", "VCE_Qov": r"$V_{CE}$ Q\_ov", "VEB_Qc": r"$V_{EB}$ inversa Q\_c",
       "VDS_Qin": r"$V_{DS}$ Q\_in", "VGS_Qin": r"$V_{GS}$ Q\_in", "V_CF": r"$V_{CF}$", "V_LOC": r"$V$ de $C_{loc}$ (U2)",
       "VR_D6": r"$V_R$ D6", "V_F1": r"$V$ de F1"}
def tx(t): return t.replace("_", r"\_").replace("%", r"\%")

# 1. máximos contra hoja (peor de las tres esquinas y las dos polaridades)
o = [r"{\scriptsize\setlength{\tabcolsep}{2.5pt}\begin{longtable}{@{}llrrrr>{\raggedright\arraybackslash}p{3.0cm}>{\raggedright\arraybackslash}p{1.9cm}@{}}",
     r"\caption{Consigna C1.1: máximos simulados con la línea sostenida de 0 a 40~V (paso 2~V, las dos polaridades, esquinas típica, fría y caliente; "
     r"\texttt{simulacion\_c1\_B.json}). «Permanente»: valor 2~ms antes del final de 1~s sostenido (criterio de C1.1); «transitorio»: máximo en todo el "
     r"registro, incluido el encendido. El veredicto lo decide \texttt{simulacion\_c1\_tablas\_B.py}.}\label{tab:c1_max}\\",
     r"\toprule Diseño & Magnitud & Perm. (V) & Trans. (V) & Límite (V) & Línea (V) & Límite de hoja & C1.1\\\midrule\endhead"]
for k in DIS:
    mx = R["disenos"][k]["maximos"]
    for lim, xs in mx.items():
        if lim not in NOM: continue
        perm = max(x.get("permanente", x["max"]) for x in xs); tr = max(x["max"] for x in xs)
        en = max(xs, key=lambda x: x.get("permanente", x["max"]))["perm_en_V" if "perm_en_V" in xs[0] else "en_V"]
        L = xs[0]["limite"]
        ver = ("cumple" if perm <= L else r"\textbf{no cumple}") + ("" if tr <= L else r"; transitorio sobre límite")
        o.append(f"{k} & {NOM[lim]} & {c(perm)} & {c(tr)} & {c(L, 0)} & {c(en, 0)} & {tx(R['limites'][lim][1])} & {ver}\\\\")
    t5 = max(x["ms"] for x in mx.get("VEB_Qc_t_sobre_5V", [{"ms": 0}]))
    pq = mx["Qin_potencia"]; w = max(pq, key=lambda x: x["pq_max_W"])
    o.append(f"{k} & \\multicolumn{{7}}{{l}}{{\\emph{{$V_{{EB}}$ inversa de Q\\_c sobre 5~V: {c(t5)}~ms como máximo (encendido). "
             f"Q\\_in: pico {c(w['pq_max_W'], 1)}~W, {c(max(x['e_max_mJ'] for x in pq), 1)}~mJ, {c(max(x['t_sobre_1W_ms'] for x in pq), 1)}~ms sobre 1~W.}}}}\\\\")
    o.append(r"\midrule")
o[-1] = r"\bottomrule"
o.append(r"\end{longtable}}")
open(os.path.join(HERE, "tab_B_c1_max.tex"), "w").write("\n".join(o) + "\n")

# 2. umbrales (Monte Carlo)
o = [r"{\scriptsize\setlength{\tabcolsep}{3pt}\begin{tabular}{@{}lrrrrrrr@{}}",
     r"\toprule Diseño & Sorteos & U\_bloq (V) & U\_op (V) & Banda parc. (V) & U\_SOB\_op (V) & U\_SOB\_bloq (V) & Rango oper. (V)\\\midrule"]
for k in DIS:
    s = R["disenos"][k]["resumen"]
    z = R["disenos"][k].get("zona", {}); opm = max(s["U_op_max"], z.get("U_op_esquina") or 0)
    o.append(f"{k} & {s['n']} & {c(s['U_bloq_min'])}–{c(s['U_bloq_max'])} & {c(s['U_op_min'])}–{c(s['U_op_max'])} & ≤ {c(s['ancho_sub_max'])} & "
             f"{c(s['U_SOB_op_min'])}–{c(s['U_SOB_op_max'])} & {c(s['U_SOB_bloq_min'])}–{c(s['U_SOB_bloq_max'])} & {c(opm)}–{c(s['U_SOB_op_min'])}\\\\")
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_c1_umbral.tex"), "w").write("\n".join(o) + "\n")

# 2b. zona de umbral en las esquinas extremas (escenario 5)
o = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{@{}lrrr>{\raggedright\arraybackslash}p{5.0cm}@{}}",
     r"\toprule Diseño & U\_bloq esq. baja (V) & U\_op esq. alta (V) & N.º líneas & Líneas con arranque parcial (V)\\\midrule"]
zz = [(k, R["disenos"][k].get("zona")) for k in DIS] + [(r"N8 + R\_UH 1~M$\Omega$*", R.get("N8_RUH_zona"))] + \
     [(f"N8 + R\\_UH {k.replace('.', ',')}~M$\\Omega$*", v) for k, v in R.get("N8_RUH_altas", {}).items()]
for k, z in zz:
    if not z: continue
    pl = z["lineas_parcial_con_arranque"]
    o.append(f"{k} & {c(z['U_bloq_esquina'])} & {c(z['U_op_esquina'])} & {len(pl)} & " + ("; ".join(c(v) for v in pl) if pl else "ninguna") + r"\\")
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_c1_zona.tex"), "w").write("\n".join(o) + "\n")

# 3. tiempo de subida y rampa lenta
trs = sorted({x["tr_ms"] for k in DIS for x in R["disenos"][k]["subida"]})
o = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{@{}ll" + "r" * len(trs) + r"@{}}",
     r"\toprule Diseño & Línea final & " + " & ".join(f"{t:g}~ms" for t in trs) + r"\\\midrule"]
for k in DIS:
    for V in (25.0, 40.0):
        row = []
        for t in trs:
            x = next((y for y in R["disenos"][k]["subida"] if y["tr_ms"] == t and y["V"] == V), None)
            if x is None: row.append("—"); continue
            v = x["vcf_max"] or 0
            row.append((r"\textbf{" + c(v, 1) + "}" + ("*" if x["tpor"] else "")) if v > 0.5 else c(v, 1))
        o.append(f"{k if V == 25 else ''} & {V:g}~V & " + " & ".join(row) + r"\\")
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_c1_subida.tex"), "w").write("\n".join(o) + "\n")
o = [r"{\footnotesize\begin{tabular}{@{}lrrrr@{}}", r"\toprule Diseño & Rampa & $V_{CF}$ máx. (V) & $V_{CF}$ final (V) & Arranque de U4 (s)\\\midrule"]
for k in DIS:
    for nm, x in R["disenos"][k]["rampa"].items():
        o.append(f"{k} & {'0→40~V en 20~s' if nm == 'subida' else '0→40→0~V en 40~s'} & {c(x['vcf_max'])} & {c(x['vcf_fin'])} & "
                 + (c(x['tpor']) if x.get('tpor') else "no arranca") + r"\\")
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_c1_rampa.tex"), "w").write("\n".join(o).replace("→", r"$\to$") + "\n")
print("tablas C1:", DIS)

# 4. C1.4: uso completo en los bordes del rango operativo (simulacion_B.json, mismos escenarios de la sección de simulación)
SB = json.load(open(os.path.join(HERE, "simulacion_B.json")))
o = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{@{}lrrrrrrrr@{}}",
     r"\toprule & \multicolumn{4}{c}{Borde inferior (U\_op + 50~mV)} & \multicolumn{4}{c}{Borde superior (U\_SOB\_op − 0,1~V)}\\"
     r"\cmidrule(lr){2-5}\cmidrule(lr){6-9} Diseño & Línea (V) & $V_{CF}$ mín. (V) & Accion. (s) & \Itt{} mín. V30/V50 & Línea (V) & $V_{CF}$ mín. (V) & Accion. (s) & \Itt{} mín. V30/V50\\\midrule"]
for k in DIS:
    r = SB["resumen"][k]; cel = []
    for s in ("carga_10_8V_uso", "carga_sob_uso"):
        xs = r[s]; v30 = [x for x in xs if x["var"] == "V30"]; v50 = [x for x in xs if x["var"] == "V50"]
        ts = [x["tact"] for x in xs if x["tact"]]
        ok = all(x["tact"] and abs(x["tact"] - (30 if x["var"] == "V30" else 50)) <= 5 for x in xs)
        cel.append(f"{c(xs[0]['Vp'])} & {c(min(x['vcf_fin'] for x in xs))} & {c(min(ts), 1)}–{c(max(ts), 1)}{'' if ok else ' (fuera)'} & "
                   f"{c(min(x['i2t'] for x in v30), 1)} / {c(min(x['i2t'] for x in v50), 1)}")
    o.append(f"{k} & " + " & ".join(cel) + r"\\")
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_c1_uso.tex"), "w").write("\n".join(o) + "\n")
