"""Figuras y tablas de la simulación eléctrica (sección «Simulación eléctrica» del informe).

Lee simulacion_B.json, simulacion_B_casos.jsonl, simulacion_B_formas.json (salidas de simulacion_B.py),
ajuste_mosfet.json y mlcc_samsung.json. No corre ngspice. Escribe figuras/fig_sim_*.png y tab_B_sim_*.tex.
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figuras")
plt.rcParams.update({"font.size": 10, "legend.fontsize": 8, "axes.titlesize": 10, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
C_T, C_G, C_A, C_N = "#1f6f8b", "#b0502a", "#6b4fa0", "#666666"      # paleta de las demás figuras del informe
S = json.load(open(os.path.join(HERE, "simulacion_B.json")))
F = json.load(open(os.path.join(HERE, "simulacion_B_formas.json")))
MF = json.load(open(os.path.join(HERE, "ajuste_mosfet.json")))
SEM = json.load(open(os.path.join(HERE, "mlcc_samsung.json")))
CASOS = {}
for ln in open(os.path.join(HERE, "simulacion_B_casos.jsonl"), encoding="utf-8"):
    d = json.loads(ln); CASOS[d["clave"]] = d["res"]          # la última corrida de cada clave
DIS = ["V3", "A", "A′", "B", "C", "D", "N2", "N5"]
TV = {"V30": 30.0, "V50": 50.0}

def c(x, n=2):
    return "—" if x is None else f"{x:.{n}f}".replace(".", ",")

def save(name):
    plt.tight_layout(); plt.savefig(os.path.join(FIG, name), dpi=200); plt.close()

# ---------------------------------------------------------------- figura 1: formas de onda del caso nominal de V3
f1, z, f2 = F["fase1"], F["zoom"], F["fase2"]
fig, ax = plt.subplots(2, 2, figsize=(12.5, 6.4)); ax = ax.ravel()
t = np.array(f1["t"]) * 1e3
ax[0].plot(t, f1["vcf"], color=C_T, lw=1.5, label="$V_{CF}$")
ax[0].plot(t, f1["vdd"], color=C_A, lw=1.5, label="VDD")
ax[0].set_xlim(0, 60); ax[0].set_xlabel("t (ms)"); ax[0].set_ylabel("V")
ax[0].legend(loc="lower right"); ax[0].set_title("(a) carga con 12 V, 25 °C")
ax[1].plot(t, np.array(f1["iline"]) * 1e3, color=C_G, lw=0.5)
ax[1].set_xlim(0, 60); ax[1].set_xlabel("t (ms)"); ax[1].set_ylabel("mA"); ax[1].set_title("(b) corriente de línea (la banda es la oscilación de (c))")
tz = (np.array(z["t"]) - z["t"][0]) * 1e6
ax[2].plot(tz, z["vr"], color=C_T, lw=1.2, label="$V_R$")
ax[2].plot(tz, z["gq"], color=C_G, lw=1.2, label="gate de Q_in")
ax[2].set_xlabel("t − 5 ms (µs)"); ax[2].set_ylabel("V"); ax[2].legend(loc="lower right")
ax[2].set_title("(c) lazo TL431–Q_in durante la carga")
t2 = np.array(f2["t"]) - F["tw"]
ax[3].plot(t2 * 1e3, f2["vcf"], color=C_T, lw=1.5, label="$V_{CF}$ (V)")
ax[3].plot(t2 * 1e3, f2["iheat"], color=C_G, lw=1.5, label="corriente del elemento (A)")
ax[3].plot(t2 * 1e3, f2["wake"], color=C_N, lw=1.0, ls="--", label="WAKE (V)")
ax[3].set_xlim(-10, 120); ax[3].set_xlabel(f"t − {F['tw']:.3f} s (ms)".replace(".", ",")); ax[3].legend(loc="upper right")
ax[3].set_title("(d) accionamiento (V30)")
save("fig_sim_formas.png")

# ---------------------------------------------------------------- figura 2: validación de modelos
fig, ax = plt.subplots(1, 3, figsize=(12.5, 3.6))
for nom, col in (("AO3400A", C_T), ("AO3401A", C_G)):
    v = [x for x in MF[nom]["verificacion"] if x["punto"] == "rds"]
    ax[0].plot([x["VGS"] for x in v], [x["R_hoja_mohm"] for x in v], "o", color=col, ms=6, label=f"{nom} hoja")
    ax[0].plot([x["VGS"] for x in v], [x["R_modelo_mohm"] for x in v], "x", color=col, ms=8, mew=2, label=f"{nom} modelo")
ax[0].set_xlabel("|V_GS| (V)"); ax[0].set_ylabel("R_DS(on) (mΩ)"); ax[0].legend(); ax[0].set_title("(a) MOSFET, 25 °C")
cv = np.array(S["tl431"]["curva"])
ax[1].semilogx(cv[:, 0], cv[:, 1], color=C_T, lw=1.5, label="modelo")
ax[1].plot([cv[0, 0], 1.2e6], [55, 0], "o", color=C_G, ms=7, label="hoja: 55 dB (baja frec.); 0 dB a 1,2 MHz")
ax[1].set_xlabel("f (Hz)"); ax[1].set_ylabel("ganancia (dB)"); ax[1].legend(); ax[1].set_title("(b) TL431, circuito de la fig. 6-11")
cols = [C_T, C_G, C_A, C_N]
for (parte, d), col in zip(SEM.items(), cols):
    x, y = np.array(d["DCBias"]).T
    fit = S["mlcc_ajuste"][parte]; xx = np.linspace(0, x.max(), 200)
    ax[2].plot(x, 100 + y, "o", color=col, ms=3)
    ax[2].plot(xx, 100 * (fit["a"] + (1 - fit["a"]) / (1 + (xx / fit["v0"]) ** 2)), color=col, lw=1.3, label=parte)
ax[2].set_xlabel("V (V)"); ax[2].set_ylabel("C / C₀ (%)"); ax[2].legend(fontsize=7); ax[2].set_title("(c) MLCC: puntos Samsung, línea ajuste")
save("fig_sim_modelos.png")

# ---------------------------------------------------------------- figura 3: Monte Carlo por diseño
fig, ax = plt.subplots(1, 2, figsize=(12.5, 3.8))
for i, dis in enumerate(DIS):
    for var, mk in (("V30", "o"), ("V50", "s")):
        xs = [x for k, v in CASOS.items() if k.startswith(f"mc|{dis}|") for x in v if x.get("var") == var]
        ta = [x["tact"] - TV[var] for x in xs if x.get("tact") is not None]
        e = [x["i2t"] for x in xs if x.get("i2t") is not None]
        jit = np.random.default_rng(i).uniform(-0.15, 0.15, len(ta))
        ax[0].plot(i + (0.2 if var == "V50" else -0.2) + jit, ta, mk, ms=4, color=C_T if var == "V30" else C_G, alpha=0.7,
                   label=var if i == 0 else None)
        ax[1].plot(i + (0.2 if var == "V50" else -0.2) + jit[:len(e)], e, mk, ms=4, color=C_T if var == "V30" else C_G,
                   alpha=0.7, label=var if i == 0 else None)
for a in ax:
    a.set_xticks(range(len(DIS))); a.set_xticklabels(DIS)
ax[0].axhspan(-5, 5, color=C_N, alpha=0.08); ax[0].set_ylabel("accionamiento − T (s)"); ax[0].legend()
ax[0].set_title("(a) instante de accionamiento; banda gris: ventana ±5 s")
ax[1].axhline(3.0, color="k", lw=0.8, ls="--"); ax[1].axhline(2.0, color="k", lw=0.8, ls=":")
ax[1].set_ylabel("I²t en el elemento (A²·ms)"); ax[1].legend(); ax[1].set_title("(b) energía; líneas 2 y 3 A²·ms")
save("fig_sim_mc.png")

# ---------------------------------------------------------------- tablas
R = S["resumen"]; BI = S["biseccion"]
o = [r"\begin{tabular}{@{}l" + "r" * len(DIS) + "@{}}", r"\toprule Escenario (criterio) & " + " & ".join(d.replace("′", "$'$") for d in DIS) + r"\\\midrule"]
def fila(nombre, f):
    o.append(nombre + " & " + " & ".join(f(R[d], BI[d]) for d in DIS) + r"\\")
def nomv(r, var, k, n=2):
    v = [x.get(k) for x in r["nominal"] if x["var"] == var and x["pol"] == 1]
    return c(v[0], n) if v else "—"
o.append(r"Código de configuración & " + " & ".join(r"{\scriptsize\texttt{" + S["configuracion"][d] + "}}" for d in DIS) + r"\\")
o.append(r"Registro verificado (nominal repetido) & " + " & ".join("sí" if S["verificacion_registro"][d]["coincide"] else "no" for d in DIS) + r"\\\midrule")
fila(r"Nominal: $V_{CF}$ al fin del pulso (V)", lambda r, b: nomv(r, "V30", "vcf_fin"))
fila(r"Nominal V30: accionamiento (s)", lambda r, b: nomv(r, "V30", "tact"))
fila(r"Nominal V50: accionamiento (s)", lambda r, b: nomv(r, "V50", "tact"))
fila(r"Nominal V50: $I^2t$ (\Asms)", lambda r, b: nomv(r, "V50", "i2t", 1))
fila(r"Polaridad invertida: igual al nominal", lambda r, b: "sí" if all(
    abs((x.get("tact") or 0) - (y.get("tact") or 0)) < 0.01 for x in r["nominal"] for y in r["nominal"] if x["var"] == y["var"]) else "no")
fila(r"MC: sorteos (cada uno con V30 y V50)", lambda r, b: str(r["mc"]["V30"]["n"]))
fila(r"MC: resultados en la ventana / total", lambda r, b: f"{sum(r['mc'][v]['clases'].get('ventana', 0) for v in ('V30', 'V50'))}/{sum(r['mc'][v]['n'] for v in ('V30', 'V50'))}")
fila(r"MC: accionamiento − WAKE (ms, máx.)", lambda r, b: c(max(r["mc"][v]["retardo_tact_menos_wake_ms"][1] for v in ("V30", "V50")) if all(r["mc"][v]["retardo_tact_menos_wake_ms"] for v in ("V30", "V50")) else None, 1))
fila(r"MC: $I^2t$ mínimo V50 (\Asms)", lambda r, b: c(r["mc"]["V50"]["i2t_min"], 1))
fila(r"MC: $V_{CF}$ mínimo al fin del pulso (V)", lambda r, b: c(r["mc"]["V30"]["vcf_fin_min"]))
fila(r"MC: VDD mínimo durante el WAKE (V)", lambda r, b: c(min(r["mc"][v]["vdd_w_min"] for v in ("V30", "V50")) if all(r["mc"][v]["vdd_w_min"] is not None for v in ("V30", "V50")) else None))
fila(r"MC: DONE válido / total", lambda r, b: f"{sum(r['mc'][v]['done_ok'] for v in ('V30', 'V50'))}/{sum(r['mc'][v]['n'] for v in ('V30', 'V50'))}")
fila(r"9,0~V: $V_{CF}$ máx. (V) ($<1$)", lambda r, b: c(r["no_carga_9V"]["vcf_max"], 3))
fila(r"9,0~V: arranques de U4 (0)", lambda r, b: str(r["no_carga_9V"]["arranques_U4"]))
fila(r"10,8~V: $V_{CF}$ mín. (V) ($\ge 9{,}5$)", lambda r, b: c(r["carga_10_8V"]["vcf_fin_min"]))
fila(r"J5 cerrado: accionamientos (0)", lambda r, b: f"{r['j5_cerrado']['accionamientos']}/{r['j5_cerrado']['n']}")
fila(r"WAKE alto, J5 a 2~s: primer accionamiento (s) ($\ge 4$)", lambda r, b: c(min((t for t in r["wake_forzado"]["tact"] if t is not None), default=None), 1))
fila(r"Fuga de $C_F$ que baja V50 a 3~\Asms{} (µA)", lambda r, b: c(b["fuga_critica"]["limite_cumple"], 0) + "–" + c(b["fuga_critica"]["limite_no_cumple"], 0))
fila(r"Pulso mínimo a 10,8~V para 9,5~V (ms)", lambda r, b: c(b["pulso_minimo"]["limite_no_cumple"] * 1e3, 0) + "–" + c(b["pulso_minimo"]["limite_cumple"] * 1e3, 0))
o.append(r"\bottomrule\end{tabular}")
open(os.path.join(HERE, "tab_B_sim_res.tex"), "w").write("\n".join(o) + "\n")
print("\n".join(o))

# ---------------------------------------------------------------- comparación de diseños: probabilidades como «1 en x»
DB = json.load(open(os.path.join(HERE, "disenos_B.json")))
def unoen(p):
    x = 1 / p
    if x >= 1e6:
        return f"1 en {float(f'{x / 1e6:.3g}'):g} millones".replace(".", ",")
    v = int(float(f"{x:.3g}"))
    return "1 en " + f"{v:,}".replace(",", "\\,")
orden = sorted(DIS, key=lambda d: DB[d]["costo_aceptada"])
o = [r"\begin{tabular}{@{}lrllllrccc@{}}",
     r"\toprule Diseño & Aceptada & P1 & P2 & P3 & P4 & $J$ & Bloqueo & Protección & Habilitación\\",
     r" & (USD) & antes de 4~s & antes de la ventana & no acciona & después & (USD) & de carga & de entrada & (Q5)\\\midrule"]
for d in orden:
    v = DB[d]; refs = {c["ref"] for c in v["bom"]}
    bloq = "U_in" in refs; prot = "F1" in refs and "D3" in refs; hab = bool({"Q5", "Q5A"} & refs)
    o.append(" & ".join([d.replace("′", "$'$"), c(v["costo_aceptada"])] + [unoen(v["P"][e]) for e in ("P1", "P2", "P3", "P4")]
                        + [c(v["esperado_usuario"]), "sí" if bloq else "no", "sí" if prot else "no", "sí" if hab else "no"]) + r"\\")
o.append(r"\bottomrule\end{tabular}")
open(os.path.join(HERE, "tab_B_comparacion.tex"), "w").write("\n".join(o) + "\n")
print("\n".join(o))

# ---- resumen de N5 (vigente, A3B.17) y de N2 (alternativa): cada número sale de disenos_B.json, resultados_B.json y simulacion_B.json;
#      cada veredicto se decide aquí con el número, no a mano
RB_ = json.load(open(os.path.join(HERE, "resultados_B.json")))["energia"]
def i2t_peor(V0, dis):
    """Peor caso de las ecuaciones de disenos_B (338 µF efectivos, consumo máximo 55 s, corte 2,75 V, R_w con ESR) con otro V0."""
    Ce = RB_["Ce_peor_uF"] * 1e-6; Vf = V0 - DB[dis]["consumo_max_uA"] * 1e-6 * 55 / Ce
    return max(Vf ** 2 - RB_["V_corte_spec_V"] ** 2, 0) * Ce / (2 * DB[dis]["Rw_ohm"]) * 1e3
def sci_(x):
    m, e = f"{x:.1e}".split("e"); return f"${m.replace('.', '{,}')}\\cdot10^{{{int(e)}}}$"
def resumen(dk, extra_riesgo=""):
    n = DB[dk]; s = S["resumen"][dk]; bi = S["biseccion"][dk]
    ven = sum(s['mc'][v]['clases'].get('ventana', 0) for v in ('V30', 'V50')); tot = sum(s['mc'][v]['n'] for v in ('V30', 'V50'))
    ver = lambda ok: r"\textbf{cumple en simulación}" if ok else r"\textbf{no cumple en simulación}"
    ip = i2t_peor(s['carga_10_8V']['vcf_fin_min'], dk)
    o = [r"{\small\begin{tabular}{>{\raggedright}p{4.4cm}>{\raggedright}p{6.4cm}>{\raggedright\arraybackslash}p{4.4cm}}",
         r"\toprule Magnitud & " + dk + r" (\texttt{" + S["configuracion"][dk] + r"}) & Método y veredicto\\\midrule",
         f"Costo por placa, 1000~u & {c(n['costo'], 3)}~USD puesta; {c(n['costo_aceptada'], 4)} por aceptada & calculado; parcial (sin prueba, cribado, cables)\\\\",
         f"$J$ con los $k$ del usuario & {c(n['esperado_usuario'], 3)}~USD por aceptada & calculado\\\\"]
    for e, q in (("P1", "antes de 4~s"), ("P2", "temprano"), ("P3", "no acciona"), ("P4", "tardío")):
        o.append(f"{e} ({q}) & {sci_(n['P'][e])} ({unoen(n['P'][e])}) & calculado; no es una tasa observada\\\\")
    o += [f"Riesgos sin cuantificar & {len(n['riesgos_sin_cuantificar'])}: fuga de $C_F$ tras estante; cables del elemento a $V_{{CF}}$; Q1 y Q2 del mismo lote{extra_riesgo} & sin cota del efecto agregado\\\\",
          f"Monte Carlo eléctrico & {s['mc']['V30']['n']} sorteos × V30 y V50: {sum(s['mc'][v]['clases'].get('ventana', 0) for v in ('V30', 'V50'))}/{sum(s['mc'][v]['n'] for v in ('V30', 'V50'))} en la ventana; \\Itt{{}} mín. {c(s['mc']['V50']['i2t_min'], 1)}~\\Asms & {ver(ven == tot)}\\\\",
          f"Pulso de 9,0~V & $V_{{CF}}$ máx. {c(s['no_carga_9V']['vcf_max'] * 1e3, 1)}~mV; U4 {'no arranca' if s['no_carga_9V']['arranques_U4'] == 0 else 'arranca'} & {ver(s['no_carga_9V']['vcf_max'] < 1 and s['no_carga_9V']['arranques_U4'] == 0)}\\\\",
          f"Pulso de 10,8~V ($\\ge$ 9,5~V) & {c(s['carga_10_8V']['vcf_fin_min'])}~V en la esquina; {c(s['mc']['V30']['vcf_fin_min'])}~V mín. en el MC & {ver(min(s['carga_10_8V']['vcf_fin_min'], s['mc']['V30']['vcf_fin_min']) >= 9.5)}\\\\",
          f"Peor caso de las ecuaciones & {c(n['energia']['V50']['I2t_peor_A2ms'])}~\\Asms{{}} con $V_0$ = 9,5~V; {c(ip)}~\\Asms{{}} con la carga simulada de la esquina & con esa carga, \\textbf{{{'cumple' if ip >= 2 else 'no cumple'}}} con 2~\\Asms{{}} y \\textbf{{{'cumple' if ip >= 3.7 else 'no cumple'}}} con 3,7\\\\",
          f"WAKE alto desde el arranque & primer accionamiento a {c(min(t for t in s['wake_forzado']['tact'] if t), 1)}~s & {ver(min(t for t in s['wake_forzado']['tact'] if t) >= 4)} ($\\ge$ 4~s)\\\\",
          f"Fuga de $C_F$ que baja V50 a 3~\\Asms & {c(bi['fuga_critica']['limite_cumple'], 0)}–{c(bi['fuga_critica']['limite_no_cumple'], 0)}~µA (piezas típicas) & \\textbf{{indeterminado}}: falta la fuga tras estante\\\\",
          r"Verificado en placa & ninguno & lote piloto pendiente\\",
          r"\bottomrule\end{tabular}}"]
    open(os.path.join(HERE, f"tab_B_resumen_{dk}.tex"), "w").write("\n".join(o) + "\n")
resumen("N5", "; F1 de 0,3~A y 30~V con D3 sin verificar para esa energía")
resumen("N2")

