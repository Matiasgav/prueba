"""Registro de variantes del diseño (versiones hacia el óptimo de costo y P1–P4).

Cada variante parte de otra (padre) y agrega cambios. Cada cambio declara, con su fuente:
  dmat      USD de materiales por placa (sin merma)
  djsmd     juntas SMD que se agregan (para el costo de ensamblado)
  dtipos    tipos de pieza SMD nuevos (cargo por alimentador)
  dP        cambio de P1–P4, calculado aquí con el mismo modelo que probabilidades_B.py
  broker    despachante por envío (None = sin cambio)
La base es el caso geo de probabilidades_B.py (filas_B_geo.json) y el modelo de precio de costo_B.py.

Calidad de un diseño (objetivo del informe): costo esperado por placa = C + k·(P1 + P2 + P3 + P4), con C el costo
por placa ACEPTADA (puesta / 0,97, 3 % de rechazo final; misma base que P1–P4; corrección A3B.11 por la auditoría).
Los k (USD por falla) no están dados por el usuario; se muestran k = 1000, 10 000 y 100 000 iguales para P1–P4.

Fuentes de tasas usadas en los cambios:
  [217F] MIL-HDBK-217F Notice 1, apéndice A (parts count), página A-9: «Printed Circuit Board Connector» λg = 0,0054
         fallas/10⁶ h en G_B, πQ = 2,0 no MIL (página A-11); página A-10: conexiones simples en G_B, por conexión:
         soldadura a mano sin envoltura 0,0026; con envoltura 0,00014; crimpado 0,00026; soldadura por refusión 0,000069.
  [fet]  tasa de la familia MOSFET del modelo (38,2 FIT, tabla de familias) y el reparto de modos de las filas existentes.
  [lcsc] precios a 1000–3000 u leídos en LCSC el 24/12/2026: JST S2B-PH-SM4-TB C295747 0,1196 (1200 u);
         PHR-2 C157955 0,0104 (2000 u); SPH-002T-P0.5S C111515 0,0047 (3000 u).
  [rg5608] ARCA RG 5608/2024 (texto actualizado, mod. RG 5631/2025 y RG 5883/2026), anexo I C.2 y E: el régimen
         PSP/Courier admite mercadería con o sin finalidad comercial, hasta 3000 USD FOB por envío y 50 kg por pieza;
         paga todos los tributos del régimen general; el PSP presenta la destinación simplificada y paga los tributos.
"""
import json, os, copy
from costo_B import precio

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, "filas_V0.json")))
RB = json.load(open(os.path.join(HERE, "resultados_V0.json")))
H = F["H_h"]; J = F["juntas"]["geo"]; PL = F["placa"]
EFS = ("P1", "P2", "P3", "P4")
LAM_FET = next(r["lam"] for r in F["rows"] if r["fam"] == "fet" and r["lam"])  # FIT
BASE = dict(mat=RB["materiales_usd"], jsmd=RB["placa"]["juntas_smd"], tipos=RB["placa"]["tipos_smd"], broker=350, PQ=dict(F["PQ"]),
            P={e: F["tot"][e] for e in EFS})
K = (1e3, 1e4, 1e5)
# k dados por el usuario el 24/12/2026 (USD por falla): accionar en la carga es la falla grave
RECHAZO = 0.03   # rechazo final en la prueba al 100 % (supuesto del presupuesto)
K_USUARIO = {"P1": 1e6, "P2": 1e4, "P3": 1e4, "P4": 1e4}

def junta_smd():      # P3 por junta SMD crítica (modelo de juntas, caso geo)
    return J["dpmo_smd"] * 1e-6 * J["f_marg"] * J["f_campo"]
def junta_mano():     # P3 por junta a mano crítica
    return J["dpmo_mano"] * 1e-6 * J["f_marg"] * J["f_campo"]
def fit(fit_val):     # probabilidad por uso para una tasa en FIT (mismas horas que el modelo)
    return fit_val * 1e-9 * H
def rows(ref):
    return [r for r in F["rows"] if r["ref"] == ref and r["p"]]

# ------------------------------------------------------------------ cambios
def c_courier():
    return dict(id="courier", desc="Importación por courier (PSP) sin despachante; gestión del courier 100 USD por envío (estimación del usuario; 50 como extremo bajo)", broker=100, dmat=0, djsmd=0, dtipos=0,
                dP={}, fuente="[rg5608] [dhl26]",
                supuestos=["gestión del courier: 100 USD por envío (usuario); guía DHL Argentina 2026: proceso de liberación 63 USD + 3 % de los tributos (mín. 15) ≈ 78 USD; con liberación formal +120, con intervención física +145",
                           "la placa no requiere una intervención previa de otro organismo (exclusión H.I.b de RG 5608)",
                           "cada envío ≤ 3000 USD FOB y ≤ 50 kg por pieza"])

def c_conectores():
    # J1 y J4: se quitan 4 juntas a mano críticas; entran 2 conectores SMD JST PH con 2 contactos crimpados cada uno.
    dP3 = (-4 * junta_mano()                       # juntas a mano que se van
           + 4 * junta_smd()                       # 2 contactos de señal por conector, refundidos por JLCPCB
           + 2 * fit(0.0054e3 * 2.0)               # 2 conectores, 217F G_B, πQ 2 (no MIL): 10,8 FIT c/u
           + 4 * fit(0.00026e3))                   # 4 crimpados, 217F G_B
    alt = (-4 * fit(0.0026e3) + 4 * fit(0.000069e3) + 2 * fit(10.8) + 4 * fit(0.26))  # todo con 217F
    return dict(id="conectores", desc="J1 y J4 con conector SMD JST PH (S2B-PH-SM4-TB, PHR-2, SPH-002T) en lugar de cables soldados",
                dmat=2 * (0.1196 + 0.0104 + 2 * 0.0047), djsmd=8, dtipos=1, dP={"P3": dP3},
                dP_lente_217F={"P3": alt}, fuente="[217F] [lcsc]",
                supuestos=["todo modo de falla del conector o del crimpado lleva a P3 (abierto, mal contacto o corto en J1 o J4)",
                           "el conector se enchufa antes de la prueba al 100 % y no se desenchufa después; si se enchufa después, "
                           "el error de conexión no está cubierto",
                           "PH: 2 A nominal; el pulso de accionamiento (≈ 4 A, < 1 s) excede el nominal continuo: verificar",
                           "el crimpado lo hace el usuario o un proveedor de mazos (herramienta y mano de obra no incluidas)"])

def c_envoltura():
    f = 0.00014 / 0.0026                              # 217F: con envoltura / sin envoltura
    dP3 = -4 * junta_mano() * (1 - f)
    alt = -4 * fit(0.0026e3) * (1 - f)
    return dict(id="envoltura", desc="J1 y J4 soldados con terminación mecánica previa (cable pasado y doblado en el agujero, o terminal tipo torreta)",
                dmat=0, djsmd=0, dtipos=0, dP={"P3": dP3}, dP_lente_217F={"P3": alt}, fuente="[217F]",
                supuestos=[f"la mejora de 217F entre soldadura a mano con y sin envoltura (× {f:.3f})".replace(".", ",") + f" se aplica al término de juntas a mano",
                           "el cable doblado en el agujero equivale a «con envoltura» (no verificado; un terminal tipo torreta sí lo es)"])

def c_paralelo(ref, nombre, fila=None):
    # Dos piezas en paralelo: el abierto o la deriva de una no impide el accionamiento; los cortos (latentes) se duplican.
    fila = fila or ref
    dP = {"P3": -sum(r["p"] for r in rows(fila) if r["ef"] == "P3")}
    crit = {"Q1": 3, "Q2": 3, "Q4": 3, "Q_in": 3}[ref]
    dP["P3"] -= crit * junta_smd()
    lat = sum(r["p"] for r in rows(fila) if r["ef"] == "L" and r["lat"] in ("Q1", "Q2"))
    q = next((r["lat"] for r in rows(fila) if r["lat"] in ("Q1", "Q2")), None)
    dPQ = {q: lat} if q else {}          # P1 de la combinación Q1 + Q2 se recalcula en evaluar() con los PQ acumulados
    return dict(id=f"paralelo_{ref}", desc=f"{ref} doble en paralelo ({nombre})", dmat=0.0469 if ref in ("Q1", "Q_in") else 0.0467,
                djsmd=3, dtipos=0, dP=dP, dPQ=dPQ, fuente="[fet]",
                supuestos=["la segunda pieza no agrega modos que lleven a P3",
                           f"las {crit} juntas de {ref} dejan de ser críticas (la otra pieza conduce)",
                           "los cortos de la segunda pieza son latentes y suben la combinación Q1 + Q2 de P1"])

def c_q5_serie():
    p_off = sum(r["p"] for r in rows("Q5") if r["ef"] == "P3" and "Deriva" not in r["modo"])
    p_drift = sum(r["p"] for r in rows("Q5") if "Deriva" in r["modo"])
    p_doble = (LAM_FET * 1e-9 * H * 0.56) ** 2        # los dos en corto a la vez (fila «Q5A y Q5B» del modelo completo)
    dP3 = -p_off + p_drift - 1 * junta_smd() + p_doble
    return dict(id="q5_serie", desc="Q5 doble en serie (un corto de Q5 ya no deja HAB a masa)", dmat=0.0467, djsmd=3, dtipos=0,
                dP={"P3": dP3}, fuente="[fet]",
                supuestos=["el tiempo mínimo no cambia: lo fija el V_th más alto, ya tomado en el peor caso",
                           "las dos V_DS en serie siguen por debajo del umbral de Q2 con 0,3 mA (a verificar en banco)",
                           "la deriva de V_th de cualquiera de las dos puede alargar la liberación (se duplica esa fila)"])

def c_b12():
    # Cambio B12 del modelo completo (A3B.11): el corto del pin de salida de U4 se cuenta una sola vez; la parte que
    # coincide con el retardo inoperante (fila «U4 + Q5», P1) sale de P2. Sin costo.
    p = next(r["p"] for r in F["rows"] if r["ref"] == "U4 + Q5")
    return dict(id="b12", desc="Regla de clasificación B12: el WAKE forzado de U4 se cuenta una sola vez (P1 o P2, excluyentes)",
                dmat=0, djsmd=0, dtipos=0, dP={"P2": -p}, fuente="modelo (B12)",
                supuestos=["corrección del modelo, no del diseño; agregada al registro en A3B.13 para que V3 coincida con el modelo completo"])

def c_ess(costo):
    dP3 = -(1 - 0) * 0.9 * (F["rows"] and next(r["p"] for r in F["rows"] if r["ref"] == "Juntas"))
    return dict(id="ess", desc="Cribado térmico y de vibración antes de la prueba al 100 % (eficacia 0,9 supuesta)",
                dmat=costo, djsmd=0, dtipos=0, dP={"P3": dP3}, fuente="modelo de juntas",
                supuestos=["eficacia 0,9 sobre el término de juntas (supuesto, sin dato)", "costo por placa a cotizar"])

# ------------------------------------------------------------------ variantes
VARIANTES = [
    dict(id="V0", padre=None, cambios=[], titulo="A3B.7 (base)", estado="referencia"),
    dict(id="V1", padre="V0", cambios=[c_courier()], titulo="sin despachante", estado="elegido (decisión del usuario, 24/12/2026)"),
    dict(id="V2a", padre="V1", cambios=[c_conectores()], titulo="conectores en J1 y J4", estado="descartado: no paga con k3 = 10 000"),
    dict(id="V2b", padre="V1", cambios=[c_envoltura()], titulo="soldadura con terminación mecánica en J1 y J4", estado="elegido: mejora en los dos modelos, sin costo"),
    dict(id="V3", padre="V2b", cambios=[c_q5_serie(), c_b12()], titulo="+ Q5 doble en serie", estado="implementado en A3B.10 (con R_H 1,3 MΩ por la V_DS de Q5B; P3 del modelo completo 1,1750e-4, igual al registro)"),
    dict(id="V4", padre="V3", cambios=[c_paralelo("Q2", "llave del lado bajo")], titulo="+ Q2 doble", estado="candidato: margen chico (20 %), depende de la tasa de familia"),
    dict(id="V5", padre="V4", cambios=[c_paralelo("Q1", "llave del lado alto"), c_paralelo("Q4", "mando de Q1")],
         titulo="+ Q1 y Q4 dobles", estado="candidato: margen chico, depende de la tasa de familia"),
    dict(id="V6", padre="V5", cambios=[c_paralelo("Q_in", "llave de carga", fila="Q_in (llave de carga)")],
         titulo="+ Q_in doble", estado="candidato: óptimo del modelo por 0,008 USD"),
]

def evaluar(v, idx):
    if v["padre"] is None:
        st = copy.deepcopy(BASE); st["cambios"] = []
    else:
        st = copy.deepcopy(idx[v["padre"]]["estado_"]); st["cambios"] = list(st["cambios"])
    for c in v["cambios"]:
        st["mat"] += c["dmat"]; st["jsmd"] += c["djsmd"]; st["tipos"] += c["dtipos"]
        if c.get("broker") is not None:
            st["broker"] = c["broker"]
        for e, d in c["dP"].items():
            st["P"][e] += d
        if c.get("dPQ"):
            antes = st["PQ"]["Q1"] * st["PQ"]["Q2"]
            for q, d in c["dPQ"].items():
                st["PQ"][q] += d
            st["P"]["P1"] += st["PQ"]["Q1"] * st["PQ"]["Q2"] - antes
        st["cambios"].append(c["id"])
    pr = precio(1000, st["mat"], st["jsmd"], st["tipos"], broker=st["broker"])
    st["costo"] = pr["puesta"]
    st["costo_aceptada"] = pr["puesta"] / (1 - RECHAZO)
    st["esperado"] = {int(k): st["costo_aceptada"] + k * sum(st["P"].values()) for k in K}
    st["esperado_usuario"] = st["costo_aceptada"] + sum(K_USUARIO[e] * st["P"][e] for e in EFS)
    v["estado_"] = st
    return st

idx = {}
for v in VARIANTES:
    idx[v["id"]] = v; evaluar(v, idx)

out = []
for v in VARIANTES:
    st = v["estado_"]
    out.append(dict(id=v["id"], padre=v["padre"], titulo=v["titulo"], estado=v["estado"], cambios_acumulados=st["cambios"],
                    materiales_usd=round(st["mat"], 4), juntas_smd=st["jsmd"], tipos=st["tipos"], despachante=st["broker"],
                    costo_1000=round(st["costo"], 3), costo_aceptada=round(st["costo_aceptada"], 3), P=st["P"], esperado=st["esperado"], esperado_usuario=st["esperado_usuario"],
                    cambios=[{k: c[k] for k in c if k not in ()} for c in v["cambios"]]))
json.dump(dict(base=BASE, K=K, H_h=H, junta_smd=junta_smd(), junta_mano=junta_mano(), lam_fet_FIT=LAM_FET, variantes=out),
          open(os.path.join(HERE, "variantes_B.json"), "w"), indent=1, ensure_ascii=False)

# ------------------------------------------------------------------ tabla y registro
def sci(x):
    if x == 0: return "0"
    m, e = f"{x:.2e}".split("e"); return f"${m.replace('.', '{,}')}\\cdot10^{{{int(e)}}}$"
def texesc(t):
    for a_, b_ in (("\\", r"\textbackslash{}"), ("%", r"\%"), ("_", r"\_"), ("&", r"\&"), ("≈", r"$\approx$"), ("×", r"$\times$"),
                   ("≤", r"$\le$"), ("<", r"$<$"), (">", r"$>$")):
        t = t.replace(a_, b_)
    return t
def c3(x): return f"{x:.2f}".replace(".", ",")
L = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{llrrrrrrr}",
     r"\toprule Versión & Parte de & Costo (USD) & Por aceptada & P1 & P2 & P3 & P4 & Esperado (USD)\\\midrule"]
for o in out:
    L.append(f"{o['id']} & {o['padre'] or '—'} & {c3(o['costo_1000'])} & {c3(o['costo_aceptada'])} & {sci(o['P']['P1'])} & {sci(o['P']['P2'])} & "
             f"{sci(o['P']['P3'])} & {sci(o['P']['P4'])} & {c3(o['esperado_usuario'])}\\\\")
L.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_variantes.tex"), "w").write("\n".join(L) + "\n")

L = [r"{\footnotesize\setlength{\tabcolsep}{4pt}\begin{tabular}{>{\raggedright}p{1.9cm}>{\raggedright}p{4.6cm}rr>{\raggedright\arraybackslash}p{4.5cm}}",
     r"\toprule Cambio & Qué cambia & $\Delta C$ (USD) & $\Delta$P3 & Supuestos principales\\\midrule"]
seen = set()
for v in VARIANTES:
    for c in v["cambios"]:
        if c["id"] in seen: continue
        seen.add(c["id"])
        dC = c["dmat"] * 1.03 * 1.02 * 1.19 + c["djsmd"] * 0.0016 * 1.02 * 1.19 + c["dtipos"] * 1.53 / 1000 * 1.02 * 1.19
        if c.get("broker") is not None: dC += (c["broker"] - 350) / 1000
        L.append(f"{c['id'].replace('_', ' ')} & {texesc(c['desc'])} {c['fuente']} & {c3(dC)} & {sci(c['dP'].get('P3', 0))} & "
                 + texesc("; ".join(c["supuestos"][:2])) + r"\\")
L.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_cambios_var.tex"), "w").write("\n".join(L).replace("[217F]", r"\cite{mil217n1}")
                                                             .replace("[lcsc]", r"\cite{lcsc24}").replace("[rg5608]", r"\cite{rg5608}").replace("[dhl26]", r"\cite{dhl26}")
                                                             .replace("[fet]", "(familia MOSFET)") + "\n")

md = ["# Registro de versiones del diseño", "",
      "Generado por `variantes_B.py`. Calidad = costo por placa puesta (1000 u) + k·(P1+P2+P3+P4).", "",
      "k del usuario: k1 = 1 000 000, k2 = k3 = k4 = 10 000 USD por falla.", "",
      "| Versión | Parte de | Título | Estado | Costo USD | P1 | P2 | P3 | P4 | Esperado (k del usuario) | k=1e3 | k=1e4 | k=1e5 |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for o in out:
    md.append(f"| {o['id']} | {o['padre'] or '—'} | {o['titulo']} | {o['estado']} | {o['costo_1000']:.3f} | "
              + " | ".join(f"{o['P'][e]:.2e}" for e in EFS) + " | "
              + f" | {o['esperado_usuario']:.3f} | " + " | ".join(f"{o['esperado'][k]:.2f}" for k in (1000, 10000, 100000)) + " |")
md += ["", "## Cambios", ""]
for v in VARIANTES:
    for c in v["cambios"]:
        md.append(f"### {v['id']}: {c['desc']}")
        md.append(f"- Materiales: {c['dmat']:+.4f} USD; juntas SMD {c['djsmd']:+d}; tipos {c['dtipos']:+d}"
                  + (f"; despachante o gestión {c['broker']} USD por envío" if c.get("broker") is not None else ""))
        md.append("- ΔP: " + ", ".join(f"{e} {d:+.2e}" for e, d in c["dP"].items()) if c["dP"] else "- ΔP: ninguno")
        if c.get("dP_lente_217F"):
            md.append("- ΔP con todo en MIL-HDBK-217F: " + ", ".join(f"{e} {d:+.2e}" for e, d in c["dP_lente_217F"].items()))
        md.append(f"- Fuente: {c['fuente']}")
        md += [f"- Supuesto: {s}" for s in c["supuestos"]]
        md.append("")
open(os.path.join(HERE, "VARIANTES.md"), "w").write("\n".join(md) + "\n")
print(json.dumps([(o["id"], o["costo_1000"], {e: f"{o['P'][e]:.3e}" for e in EFS}, {k: round(x, 3) for k, x in o["esperado"].items()}) for o in out], indent=0))
for v in VARIANTES:
    for c in v["cambios"]:
        print(c["id"], {e: f"{d:.2e}" for e, d in c["dP"].items()}, c.get("dP_lente_217F"))
