"""Memoria de cálculo de probabilidades (P1–P4) y diagrama por subsistemas del diseño A3.

Lee modelo_fmea_A3.json, exportado del modelo FMEA del informe interactivo
(../probabilidad-fallos.html) corrido con un solo C_F (TREC con cf=470 y sin la
fila de dos híbridos). Cada fila trae: pieza, modo, mecanismo, efecto (P1–P4, L = latente
que solo cuenta combinado, N = sin efecto), familia, λ usada, fracción del modo,
condicional, fórmula y probabilidad.

Escribe:
  figuras/bloques_placa.png       diagrama de bloques de la placa por subsistema
  figuras/arbol_p1.png            árbol de fallas de P1
  figuras/pareto_p3.png           aportes principales a P3
  figuras/prob_subsistema.png     P3 y latentes por subsistema
  tablas_prob.tex                 tablas de la memoria de cálculo (se incluye en el informe)
"""
import json, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, "figuras")
d = json.load(open(os.path.join(HERE, "modelo_fmea_A3.json")))
rows, fams, src = d["rows"], d["fams"], d["src"]
rows = [r for r in rows if not (r["ref"] == "Cadena R_T" and "Puente de 0" in r["modo"])]
for r in rows:
    if r["ref"] == "Cadena R_T":
        r["ref"] = "R_T (variante)"; r["modo"] = "Resistor de la otra variante (pieza equivocada)"
        r["mec"] = "Tobera con el valor de garganta o al revés; el banco compara T medido con la etiqueta."
tot = {e: sum(r["p"] for r in rows if r["ef"] == e) for e in ("P1", "P2", "P3", "P4")}
plt.rcParams.update({"font.size": 11, "legend.fontsize": 9, "font.family": "DejaVu Sans"})
BLK = {"ent": "Entrada y bloqueo de carga", "alm": "Almacenamiento", "cnt": "Control (alimentación, temporizador, armado)",
       "drv": "Llaves y su manejo", "ini": "Interfaz del iniciador (placa)", "fab": "Fabricación", "calc": "Calculado (combinaciones, energía)"}

def tex(s):
    s = str(s)
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$"), ("~", r"\textasciitilde{}")):
        s = s.replace(a, b)
    return s

SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
def sci_u(p):
    e = math.floor(math.log10(p)); m = p / 10 ** e
    return f"{m:.1f}".replace(".", ",") + "·10" + str(e).translate(SUP)
def sci(p):
    if p == 0: return "0"
    e = math.floor(math.log10(p)); m = p / 10 ** e
    return f"{m:.1f}".replace(".", ",") + r"·10$^{" + str(e) + "}$"

def one_in(p):
    n = 1 / p
    if n >= 1e6: return f"1 en {n/1e6:.0f} millones" if n >= 1e7 else f"1 en {n/1e6:.1f} millones".replace(".", ",")
    if n >= 1e3: return f"1 en {n/1e3:.0f} mil"
    return f"1 en {n:.0f}"

# ------------------------------------------------------------- diagrama por subsistemas
fig, ax = plt.subplots(figsize=(11, 6.6)); ax.axis("off"); ax.set_xlim(-1, 101); ax.set_ylim(-1, 57)
def box(x, y, w, h, title, body, col):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35", fc=col, ec="#333", lw=0.9))
    nl = title.count("\n")
    ax.text(x + w / 2, y + h - 1.2, title, ha="center", va="top", fontsize=10.5, weight="bold")
    ax.text(x + w / 2, y + h - 4.6 - 2.4 * nl, body, ha="center", va="top", fontsize=9.5)
def arrow(x0, y0, x1, y1, lab="", col="#333", dy=0.8, ls="-"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=1.1, color=col, linestyle=ls))
    if lab and x0 == x1:
        ax.text(x0 + 0.8, (y0 + y1) / 2, lab, ha="left", va="center", fontsize=9.5, color=col, style="italic")
    elif lab:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, lab, ha="center", fontsize=9.5, color=col, style="italic")
cE, cA, cC, cD, cI = "#eef3f6", "#f7efe3", "#eceaf6", "#e8f2ea", "#f8e3e1"
box(0.5, 38, 15, 14, "1 · Entrada", "F1 PTC 0,1 A\nR_s 4,7 Ω\nD3 TVS 600 W\nD1 puente MB10S", cE)
box(20, 38, 15, 14, "2 · Bloqueo\nde carga", "Q_in AO3401A\nU_in TL431\ncarga solo con\npulso ≥ 9,5 V", cE)
box(39.5, 38, 15, 14, "3 · Almacena-\nmiento", "C_F 470 µF híbrido\nR_bleed 10 MΩ\n(τ ≈ 1,3 h)", cA)
box(39.5, 18, 15, 14, "4 · Alimentación\ndel control", "D2 BAS116H\nC_loc 10 µF\nU2 HT7533S 3,3 V\nD5, C4, C5", cC)
box(59, 18, 15, 14, "5 · Temporizador", "U4 TPL5010-Q1\nR_T 16,8 / 20,5 kΩ\n30 / 50 s ± 3,7 %\nWAKE 20 ms", cC)
box(59, 0.5, 15, 14, "6 · Armado", "U3 TPS3808 + C7\n(5,6–20,6 s)\nlazo J5 + R_L 100 Ω\nR6, C9 al gate", cC)
box(78.5, 38, 15, 14, "7a · Llave\nlado alto", "Q1 AO3401A\nQ4 AO3400A\nR7, R8, DZ 10 V\nR10, R11, C8", cD)
box(78.5, 0.5, 15, 14, "7b · Llave\nlado bajo", "Q2 AO3400A\nR9, R12\n(gate = ARM)", cD)
box(78.5, 19.5, 15, 11, "Iniciador (J4)", "puente 1–2 Ω\nen la caja", cI)
ax.text(0.5, 54.2, "IN A / IN B: 12 V, 300 ms   ·   FIRE_A / FIRE_B = pulso WAKE del temporizador", fontsize=10, ha="left")
arrow(16, 45, 19.8, 45, "")
arrow(35.5, 45, 39.3, 45, "")
arrow(55, 45, 78.3, 45, "V_CF (energía)", col="#b0502a")
arrow(47, 37.8, 47, 32.2, "V_CF", dy=0)
arrow(55, 25, 58.8, 25, "3,3 V")
arrow(66.5, 17.8, 66.5, 14.7, "VDD", dy=0)
arrow(74.2, 28, 78.3, 41, ""); ax.text(75.6, 35.2, "FIRE_A", ha="right", fontsize=9, style="italic", color="#333")
arrow(74.2, 22, 78.3, 10, ""); ax.text(77.3, 16.0, "FIRE_B", fontsize=9, style="italic", color="#333")
arrow(74.2, 7.5, 78.3, 7.5, "ARM", dy=0.8)
arrow(86, 37.8, 86, 30.7, "", col="#b0502a"); arrow(86, 19.3, 86, 14.7, "", col="#b0502a")
ax.text(86.8, 34, "Q1 → J4", fontsize=9.5, color="#b0502a"); ax.text(86.8, 16.0, "J4 → Q2 → GND", fontsize=9.5, color="#b0502a")
ax.text(37, 6.5, "LAZO J5 (tobera):\nentero → ARM a masa\ncortado por la llama → ARM libre", fontsize=9.5, color="#b3261e", ha="center")
ax.plot([47.5, 58.8], [4, 4], "--", color="#b3261e", lw=1)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "bloques_placa.png"), dpi=220); plt.close()

# ------------------------------------------------------------- árbol de fallas P1
p1 = [r for r in rows if r["ef"] == "P1"]
fig, ax = plt.subplots(figsize=(9, 3.8)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 41)
def gate(x, y, txt, kind, col="#fff"):
    ax.add_patch(FancyBboxPatch((x - 11.5, y - 5), 23, 10, boxstyle="round,pad=0.3", fc=col, ec="#333", lw=0.8))
    ax.text(x, y, txt, ha="center", va="center", fontsize=10)
    if kind: ax.text(x, y - 7.3, kind, ha="center", fontsize=10, weight="bold", color="#6b4fa0")
gate(50, 35, f"P1: activa antes de t1\n{sci_u(sum(r['p'] for r in p1))}", "O", "#f8e3e1")
xs = [12, 37, 63, 88]
for x, r in zip(xs, sorted(p1, key=lambda r: -r["p"])):
    ax.plot([50, x], [30, 25], color="#555", lw=0.8)
    import textwrap
    txt = f"{r['ref']}\n" + "\n".join(textwrap.wrap(r['modo'], 26)[:2]) + "\n" + sci_u(r['p'])
    gate(x, 20, txt, "Y" if ("+" in r["ref"]) else "")
ax.text(50, 3.5, "Q1 + Q2: suma de modos latentes de cada llave (cortos, gates flotantes) y producto de ambas.\n"
               "U4 + U3: salida del temporizador en corto al nivel activo Y enclavamiento inoperante (× 0,01).\n"
               "El lazo de armado agrega una tercera condición antes del encendido del motor (no cuantificada).",
        ha="center", fontsize=10)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "arbol_p1.png"), dpi=220); plt.close()

# ------------------------------------------------------------- Pareto P3
p3 = sorted([r for r in rows if r["ef"] == "P3"], key=lambda r: -r["p"])
top = p3[:15]; resto = sum(r["p"] for r in p3[15:])
fig, ax = plt.subplots(figsize=(8.5, 5.4))
labs = [f"{r['ref']} · {r['modo'][:46]}" for r in top] + [f"resto ({len(p3)-15} filas)"]
vals = [r["p"] for r in top] + [resto]
ax.barh(range(len(vals)), vals, color="#1f6f8b"); ax.set_yticks(range(len(vals))); ax.set_yticklabels(labs, fontsize=10)
ax.invert_yaxis(); ax.set_xlabel("probabilidad por uso")
cum = 0
for i, v in enumerate(vals):
    cum += v; ax.text(v, i, f"  {100*v/tot['P3']:.0f} %", va="center", fontsize=10)
ax.set_title(f"P3 = {sci_u(tot['P3'])} ({one_in(tot['P3'])}): aportes principales", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "pareto_p3.png"), dpi=220); plt.close()

# ------------------------------------------------------------- por subsistema
agg = {}
for r in rows:
    if r["ef"] in ("P1", "P2", "P3", "P4", "L"):
        agg.setdefault(r["blk"], {}).setdefault(r["ef"], 0.0); agg[r["blk"]][r["ef"]] += r["p"]
blks = [b for b in ("ent", "alm", "cnt", "drv", "ini", "fab", "calc") if b in agg]
blks_fig = [b for b in blks if b != "calc"]
fig, ax = plt.subplots(figsize=(8, 3.8))
import numpy as np
x = np.arange(len(blks_fig)); w = 0.27
for k, (ef, col, lab) in enumerate((("P3", "#1f6f8b", "P3 no activa"), ("L", "#b0502a", "latentes (solo combinados → P1)"),
                                    ("P2", "#6b4fa0", "P2 temprano"))):
    v = [agg[b].get(ef, 0) or 1e-12 for b in blks_fig]
    ax.bar(x + (k - 1) * w, v, w, color=col, label=lab)
ax.set_yscale("log"); ax.set_ylim(1e-10, 1e-2); ax.set_xticks(x)
SH = {"ent": "Entrada", "alm": "Almacen.", "cnt": "Control", "drv": "Llaves", "ini": "Interfaz\niniciador", "fab": "Fabricación", "calc": "Combinaciones"}
ax.set_xticklabels([SH[b] for b in blks_fig], fontsize=10)
ax.legend(fontsize=9); ax.set_ylabel("probabilidad por uso"); ax.set_title("Aporte por subsistema (modelo FMEA, A3)", fontsize=11)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "prob_subsistema.png"), dpi=220); plt.close()

# ------------------------------------------------------------- referencias y tablas LaTeX
EXTRA = [  # clave, texto, url
 ("snas651", "Texas Instruments, TPL5010: temporizador de 35 nA con función watchdog, hoja de datos SNAS651 (ecuación de R_EXT, coeficientes 10–100 s)", "https://www.ti.com/lit/ds/symlink/tpl5010.pdf"),
 ("snas679", "Texas Instruments, TPL5010-Q1, hoja de datos SNAS679 (WAKE arranca en bajo, sección 8.3.1)", "https://www.ti.com/lit/ds/symlink/tpl5010-q1.pdf"),
 ("ao3401ds", "Alpha & Omega Semiconductor, hoja de datos AO3401A (P-MOS, V_GS máx. ±12 V)", "https://www.aosmd.com/res/datasheets/AO3401A.pdf"),
 ("mb10s", "Puente rectificador MB10S, hoja de datos (LCSC C2488): caída directa por diodo", "https://www.lcsc.com/product-detail/C2488.html"),
 ("bas116", "Nexperia BAS116H, diodo de baja fuga (LCSC C74210)", "https://www.lcsc.com/product-detail/C74210.html"),
 ("ht7533", "Holtek HT7533S-TD, LDO de bajo consumo (LCSC C22466410)", "https://www.lcsc.com/product-detail/C22466410.html"),
 ("zk", "Panasonic EEHZK1E471V, capacitor híbrido 470 µF 25 V, serie ZK, AEC-Q200 (LCSC C454344, precio a 1000 u)", "https://www.lcsc.com/product-detail/image/EEHZK1E471V_C454344.html"),
 ("zkp", "Panasonic EEHZK1E471P, misma serie, versión de menor precio (LCSC C242138)", "https://www.lcsc.com/product-image/C242138.html"),
 ("zl680", "Panasonic EEH-ZL1E681V, híbrido 680 µF 25 V, AEC-Q200, 135 °C (DigiKey)", "https://www.digikey.ca/en/products/detail/panasonic-electronic-components/EEH-ZL1E681V/22494094"),
 ("ukl", "Nichicon, serie KL de baja fuga (0,002·C·V), hoja de datos UKL", "https://datasheetspdf.com/datasheet/UKL0J472KHD.html"),
 ("chemicon", "Nippon Chemi-Con, Technical Notes de capacitores electrolíticos de aluminio (fuga, almacenamiento sin tensión)", "https://www.chemi-con.co.jp/products/relatedfiles/capacitor/catalog/al-technote-e.pdf"),
 ("l9678", "STMicroelectronics L9678P, integrado de airbag: reserva de energía cargada a 23 o 33 V", "https://www.st.com/en/automotive-analog-and-power/l9678p.html"),
 ("l9679", "STMicroelectronics L9679P: control y diagnóstico del capacitor de reserva (capacidad y ESR)", "https://www.st.com/en/automotive-analog-and-power/l9679p.html"),
 ("tpic", "Texas Instruments TPIC71004-Q1, driver de iniciadores de airbag: 1,2 A o 1,75 A mínimo", "https://ti.com/lit/gpn/TPIC71004-Q1"),
 ("pat1", "Patente US 5.204.547: sistema de airbag con capacitor electrolítico de reserva", "https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5204547"),
 ("pat2", "Patente US 5.995.891: sistema de retención con circuito de reserva de energía", "https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5995891"),
 ("jlc", "JLCPCB, precio del armado (preparación, alimentadores, soldaduras, mínimo por placa)", "https://jlcpcb.com/help/article/pcb-assembly-price"),
 ("jlcfaq", "JLCPCB, preguntas frecuentes de armado (paneles, separación)", "https://jlcpcb.com/help/article/PCB-Assembly-FAQs"),
 ("iec", "IEC 60068-2-6, -2-27 y -2-31: ensayos ambientales de vibración, choque y caída", ""),
 ("docdis", "Documento de diseño del sistema (sistema-retardo-autoalimentado.md): requisitos, supuestos de importación (×1,19) y precios LCSC al 04/11/2026", ""),
 ("prueba", "Ensayo propio (12/2026): el iniciador funcionó con 470 µF cargado a 6 V", ""),
 ("informe", "Informe interactivo probabilidad-fallos.html (este proyecto): modelo FMEA completo, revisión de hojas de datos y auditoría", ""),
]
NOREF = {"sup": "supuesto", "mc": "cálculo"}
def cites(keys):
    k = [x for x in dict.fromkeys(keys) if x and x not in NOREF]
    t = [NOREF[x] for x in dict.fromkeys(keys) if x in NOREF]
    return (r"\cite{" + ",".join(k) + "}" if k else "") + (" " if k and t else "") + ", ".join(t)
usados_src = []
for r in rows:
    for k in ([r.get("fsrc"), r.get("psrc")] + (fams[r["fam"]]["src"] if r["fam"] else [])):
        if k and k not in NOREF and k not in usados_src: usados_src.append(k)
for k in ("harris", "nasa", "rac", "tpl5110ds", "tpl5111", "tps3808ds", "aods", "leak", "tev", "mil23659"):
    if k not in usados_src: usados_src.append(k)
bib = [r"\begin{thebibliography}{99}"]
for k in usados_src:
    v = src[k]; bib.append(r"\bibitem{" + k + "} " + tex(v["n"]) + (r". \url{" + v["u"] + "}" if v["u"] else "."))
for k, t, u in EXTRA:
    bib.append(r"\bibitem{" + k + "} " + tex(t) + (r". \url{" + u + "}" if u else "."))
bib.append(r"\end{thebibliography}")
open(os.path.join(HERE, "referencias.tex"), "w", encoding="utf-8").write("\n".join(bib))

out = []
out.append(r"{\small\begin{longtable}{>{\raggedright}p{5.2cm}rrr>{\raggedright\arraybackslash}p{3.2cm}}")
out.append(r"\caption{Tasas de falla por familia, en FIT (fallas por $10^9$ h). Central = media geométrica de bajo y alto.}\label{tab:fams}\\\toprule")
out.append(r"Familia & Bajo & Alto & Central & Fuentes\\\midrule\endfirsthead\toprule Familia & Bajo & Alto & Central & Fuentes\\\midrule\endhead")
usados = sorted({r["fam"] for r in rows if r["fam"]})
def num(x, n): return (f"{x:.{n}g}").replace(".", ",")
for k in usados:
    f = fams[k]; c = math.sqrt(f["lo"] * f["hi"])
    out.append(f"{tex(f['nombre'])} & {num(f['lo'],3)} & {num(f['hi'],3)} & {num(c,3)} & {cites(f['src'])}\\\\")
out.append(r"\bottomrule\end{longtable}}")
open(os.path.join(HERE, "tab_fams.tex"), "w", encoding="utf-8").write("\n".join(out))

out = []
def tabla(ef, titulo, label):
    rr = sorted([r for r in rows if r["ef"] == ef], key=lambda r: -r["p"])
    total = sum(r["p"] for r in rr) if ef != "L" else None
    out.append(r"{\scriptsize\begin{longtable}{>{\raggedright}p{2.2cm}>{\raggedright}p{4.0cm}>{\raggedright}p{4.6cm}r r>{\raggedright\arraybackslash}p{1.5cm}}")
    out.append(r"\caption{" + titulo + r"}\label{" + label + r"}\\\toprule")
    hdr = r"Pieza & Modo & Cálculo & P & \% & Ref.\\\midrule"
    out.append(hdr + r"\endfirsthead\toprule " + hdr + r"\endhead")
    for r in rr:
        pct = f"{100*r['p']/total:.1f}".replace(".", ",") if total else "—"
        keys = [r.get("fsrc"), r.get("psrc")] + (fams[r["fam"]]["src"] if r["fam"] else [])
        out.append(f"{tex(r['ref'])} & {tex(r['modo'])} & {tex(r['f'])} & {sci(r['p'])} & {pct} & {cites(keys)}\\\\")
    if total:
        out.append(r"\midrule\multicolumn{3}{l}{\textbf{Total " + ef + r"}} & \textbf{" + sci(total) + r"} & 100 & \\")
    out.append(r"\bottomrule\end{longtable}}")
tabla("P1", "Memoria de cálculo de P1 (activa antes de t1).", "tab:p1")
tabla("L", "Modos latentes: no disparan solos; se combinan en P1 (fila Q1 + Q2).", "tab:lat")
tabla("P2", "Memoria de cálculo de P2 (activa temprano).", "tab:p2")
tabla("P3", "Memoria de cálculo de P3 (no activa).", "tab:p3")
tabla("P4", "Memoria de cálculo de P4 (activa tarde).", "tab:p4")
open(os.path.join(HERE, "tab_memoria.tex"), "w", encoding="utf-8").write("\n".join(out))

out = [r"\begin{table}[H]\centering\small\caption{Probabilidad por subsistema (suma de las filas de cada bloque).}\label{tab:subsis}\begin{tabular}{lcccc}\toprule",
       r"Subsistema & P1 & P2 & P3 & Latentes\\\midrule"]
for b in blks:
    a = agg[b]
    out.append(f"{tex(BLK[b])} & " + " & ".join(sci(a[e]) if a.get(e) else "—" for e in ("P1", "P2", "P3", "L")) + r"\\")
out.append(r"\midrule Total & " + " & ".join(sci(tot[e]) for e in ("P1", "P2", "P3")) + r" & \\\bottomrule\end{tabular}\end{table}")
open(os.path.join(HERE, "tab_subsis.tex"), "w", encoding="utf-8").write("\n".join(out))

ej = next(r for r in rows if r["ref"] == "C_F" and r["modo"].startswith("Abierto"))
res = {"horas": d["horas"], "tot": tot, "ejemplo_CF_abierto": ej,
       "por_subsistema": agg, "filas": len(rows)}
json.dump(res, open(os.path.join(HERE, "resultados_prob.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({"tot": tot, "ej": ej}, ensure_ascii=False, indent=1))
