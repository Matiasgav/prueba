"""Diseños A, B, C y D: cuatro niveles de costo con el mismo sistema.

Todos conservan la función que no se cambia (pedido del usuario, 24/12/2026): un único pulso de entrada carga un
capacitor, la placa cuenta un retardo fijo y al cumplirse descarga el capacitor sobre el elemento calefactor que
corta el hilo. Lo que cambia entre diseños es qué barreras, protecciones y calidades de pieza se pagan.

Método (el mismo del resto del informe, sin atajos):
  * La base es la versión V3 completa: lista de materiales de datos_placa.py y modelo fila por fila de
    probabilidades_B.py (filas_B_geo.json, caso geo). Con la lista de cambios vacía se reproducen exactamente el
    costo y P1–P4 de V3 (se verifica al correr).
  * Cada cambio edita la lista de materiales (piezas que salen o entran, juntas, juntas críticas, tipos) y las
    filas del modelo (filas que se quitan, que cambian de efecto o de tasa, o que se duplican), con su fuente.
  * El término de juntas se recalcula con el modelo de juntas (dpmo 572 SMD / 4000 a mano, f_marg 0,5,
    f_campo 10^-2,5, terminación mecánica 0,054) y las juntas críticas del diseño.
  * P1 de la combinación Q1 + Q2 se recalcula como producto de las probabilidades latentes de cada rama.
  * Costo con costo_B.precio (1000 u, courier 100 USD por envío) y por placa ACEPTADA (÷ 0,97).
  * Energía en el peor caso con las ecuaciones de calculo_B.py y la ESR del capacitor elegido.
Fuentes nuevas (además de las ya citadas en el informe):
  [lcsc2] LCSC, páginas de producto leídas el 24/12/2026: Panasonic EEEFK1E471P C248607 0,1893 USD (500–2499 u);
          KNSCHA RST470UF25V032 C4747956 0,0443 USD (1000 u).
  [fk]    Panasonic, serie FK (10-Feb-26): AEC-Q200, −55 a +105 °C, fuga ≤ 0,01·C·V a 2 min, vida en estante
          1000 h a 105 °C con fuga dentro del límite inicial, 470 µF 25 V: Z 0,08 Ω (100 kHz, 20 °C), tan δ 0,14,
          Z(−25 °C)/Z(20 °C) ≤ 2 a 120 Hz.
  [rst]   KNSCHA, especificación RST470UF25V032 (2022): −40 a +105 °C, fuga ≤ 0,01·C·V a 2 min (117,5 µA),
          tan δ ≤ 0,16, Z(−25 °C)/Z(20 °C) ≤ 2, vida en estante 1000 h a 105 °C con fuga ≤ 200 % del límite inicial.
  [217N2] MIL-HDBK-217F Notice 2, apéndice A, p. A-8: capacitor de aluminio (CU) λg 0,0013/10⁶ h en G_B,
          πQ 10 (no MIL) → 13 FIT.
  [ao]    AOS AO3400A: R_DS(on) ≤ 48 mΩ a V_GS 2,5 V (hoja de datos ya citada).
"""
import json, os, copy
import numpy as np
from costo_B import precio
import datos_placa as dp

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, "filas_B_geo.json")))
RB = json.load(open(os.path.join(HERE, "resultados_B.json")))
R0 = json.load(open(os.path.join(HERE, "resultados_V0.json")))
H = F["H_h"]; J = F["juntas"]["geo"]
EFS = ("P1", "P2", "P3", "P4")
K_USUARIO = {"P1": 1e6, "P2": 1e4, "P3": 1e4, "P4": 1e4}
RECHAZO = 0.03
BROKER = 100
LAM_ALU = 0.0013e3 * 10          # [217N2] FIT
LAM_CF_B = next(r["lam"] for r in F["rows"] if r["ref"] == "C_F" and r["lam"])

# ------------------------------------------------------------------ estado
def base():
    bom = copy.deepcopy(dp.COMPONENTES)
    rows = copy.deepcopy([r for r in F["rows"]])
    for i, r in enumerate(rows):
        r["nota"] = ""; r["_id"] = i          # identidad de la fila de V3 (para la memoria de diferencias, A3B.16)
    return dict(bom=bom, rows=rows, Rw=dict(RB_R=2.0, Q1=0.085, Q2=0.048, pistas=0.08, esr=0.02, reserva=0.10),
                consumo_quita=[], consumo_suma=[], esr_txt="híbrido ZK: 0,02 Ω (valor de la revisión B)",
                requisitos_que_no_cumple=[], riesgos_sin_cuantificar=[], log=[],
                mc=dict(q1=(0.04, 0.085), q2=(0.02, 0.048), esr_extra=None, typ_quita=0.0, typ_suma=0.0))

def bom_get(st, ref):
    h = [c for c in st["bom"] if c["ref"] == ref]; assert len(h) == 1, ref; return h[0]
def bom_del(st, *refs):
    for ref in refs:
        bom_get(st, ref); st["bom"] = [c for c in st["bom"] if c["ref"] != ref]
def rows_del(st, *refs):
    for ref in refs:
        n = len(st["rows"]); st["rows"] = [r for r in st["rows"] if r["ref"] != ref]
        assert len(st["rows"]) < n, ref
def row(st, ref, sub):
    h = [r for r in st["rows"] if r["ref"] == ref and sub in r["modo"]]; assert len(h) == 1, (ref, sub, len(h)); return h[0]

# ------------------------------------------------------------------ cambios
def c_cf(st, cual):
    c = bom_get(st, "C_F")
    if cual == "fk":
        c.update(desc="Electrolítico de aluminio Panasonic EEEFK1E471P, 470 µF 25 V, serie FK, AEC-Q200", lcsc="C248607",
                 usd=0.1893, usd_src="LCSC", pkg="ø10 × 10,2 SMD", juntas=2, crit=2,
                 red="+: V_CF; −: GND", por_que="Los dos terminales.")
        esr = 0.14 / (2 * np.pi * 120 * 470e-6) * 2
        st["esr_txt"] = "FK: tan δ 0,14 a 120 Hz → 0,40 Ω a 20 °C; × 2 por Z(−25 °C)/Z(20 °C) → 0,79 Ω [fk]"
        st["riesgos_sin_cuantificar"].append("fuga de C_F al primer uso tras almacenamiento: el catálogo FK da la vida en estante "
                                             "dentro del límite inicial (igual que el híbrido); el ensayo de lote sigue siendo condición")
        fuente = "[lcsc2] [fk] [217N2]"
        st["mc"]["esr_extra"] = (0.08, esr)      # Z a 100 kHz y 20 °C … tan δ a 120 Hz × 2 (frío)
    else:
        c.update(desc="Electrolítico de aluminio KNSCHA RST470UF25V032, 470 µF 25 V, serie RST (uso general)", lcsc="C4747956",
                 usd=0.0443, usd_src="LCSC", pkg="ø8 × 10,5 SMD", juntas=2, crit=2,
                 red="+: V_CF; −: GND", por_que="Los dos terminales.")
        esr = 0.16 / (2 * np.pi * 120 * 470e-6) * 2
        st["esr_txt"] = "RST: tan δ 0,16 a 120 Hz → 0,45 Ω a 20 °C; × 2 por Z(−25 °C)/Z(20 °C) → 0,90 Ω [rst]"
        st["riesgos_sin_cuantificar"].append("fuga de C_F al primer uso tras almacenamiento: el fabricante admite hasta 200 % del "
                                             "límite inicial después de 1000 h a 105 °C sin tensión (el híbrido y FK: dentro del límite)")
        fuente = "[lcsc2] [rst] [217N2]"
        st["mc"]["esr_extra"] = (esr / 2, esr)   # tan δ a 120 Hz y 20 °C … × 2 (frío); la hoja no da Z a 100 kHz
    st["Rw"]["esr"] = esr
    for r in st["rows"]:
        if r["ref"] == "C_F" and r["p"]:
            r["p"] *= LAM_ALU / LAM_CF_B; r["lam"] = LAM_ALU
            r["nota"] = "λ 13 FIT: aluminio, MIL-HDBK-217F N2 (sin dato del fabricante; no se toma límite bajo)"
    st["log"].append(("cf_" + cual, f"C_F: híbrido ZK → {c['desc'].split(',')[0]}", fuente))

def c_sin_hab(st):
    bom_del(st, "Q5A", "Q5B", "R_H", "C_H")
    rows_del(st, "Q5A o Q5B", "Q5A y Q5B", "R_H", "C_H")
    pin = row(st, "U4 TPL5010-Q1", "Pin de salida en corto"); comb = row(st, "U4 + Q5", "Pin de salida en corto")
    pin["p"] = pin["p"] + comb["p"]; pin["ef"] = "P1"
    pin["nota"] = "sin retardo discreto, el WAKE forzado acciona apenas Q2 queda habilitada: todo el modo pasa a P1"
    rows_del(st, "U4 + Q5")
    r = row(st, "R12", "Corto"); r["ef"] = "N"; r["nota"] = "sin Q5 no hay retardo que puentear"
    st["consumo_quita"].append(("C_H", 0.07)); st["mc"]["typ_quita"] += 0.001
    st["riesgos_sin_cuantificar"].append("«precisión degradada hacia corto» de U4 (2,1·10⁻⁶) queda en P2; sin el retardo discreto, "
                                         "la parte que accione antes de 4 s sería P1 (sin dato del reparto)")
    st["log"].append(("sin_hab", "Sin retardo discreto de habilitación (Q5A, Q5B, R_H, C_H)", "modelo"))

def c_q5_simple(st):
    bom_del(st, "Q5B")
    q = bom_get(st, "Q5A"); q.update(ref="Q5", desc="N-MOS AO3400A, retardo de habilitación (simple, como A3B.9)", crit=1,
                                    red="G: N_H; D: HAB; S: GND")
    rh = bom_get(st, "R_H"); rh.update(desc="1,2 MΩ 1 % (descarga de la gate de Q5)")
    rows_del(st, "Q5A o Q5B", "Q5A y Q5B")
    V0 = json.load(open(os.path.join(HERE, "filas_V0.json")))
    for r in V0["rows"]:
        if r["ref"] == "Q5":
            rr = dict(r); rr["nota"] = "filas de Q5 simple de A3B.9 (V2b)"; st["rows"].append(rr)
    st["log"].append(("q5_simple", "Q5 simple en lugar del par en serie (vuelve a A3B.9; R_H 1,2 MΩ)", "modelo, [V0]"))

def c_llaves_bajo(st):
    bom_del(st, "Q4", "R7", "R8", "DZ", "C8")
    q = bom_get(st, "Q1")
    q.update(desc="N-MOS AO3400A, llave superior del par del lado bajo", lcsc="C20917", usd=0.0467, usd_src="LCSC",
             red="G: G1; D: LOAD−; S: N_Q", por_que="Serie con el elemento calefactor.")
    for ref in ("R11", "R10"):
        bom_get(st, ref)["desc"] = bom_get(st, ref)["desc"].replace("Q4", "Q1")
    # redes (A3B.14: la simulación eléctrica encontró que la lista de A3B.12–13 dejaba N_Q, LOAD+ y G1 sin conectar)
    bom_get(st, "R11")["red"] = "WAKE → G1"; bom_get(st, "R10")["red"] = "G1 – GND"
    bom_get(st, "Q2")["red"] = "G: HAB; D: N_Q; S: GND"
    bom_get(st, "J4")["red"] = "V_CF, LOAD−"
    rows_del(st, "Q4", "R7", "R8")
    r = row(st, "C8, C9", "Corto"); r["p"] *= 0.5; r["ref"] = "C9"; r["nota"] = "queda solo C9"
    r = row(st, "PCB", "drain de Q1"); r["modo"] = "Corto entre pistas: LOAD− a GND (puentea las dos llaves)"
    st["Rw"]["Q1"] = 0.048
    st["consumo_quita"].append(("Q4", 1.0)); st["mc"]["typ_quita"] += 0.01; st["mc"]["q1"] = (0.02, 0.048)
    st["riesgos_sin_cuantificar"].append("las dos llaves quedan del lado bajo: los cables del elemento calefactor están a V_CF desde la "
                                         "carga; una fuga del cable LOAD− a masa (agua, aislación) acciona sin orden. V3 lo evita con la llave del lado alto")
    st["riesgos_sin_cuantificar"].append("Q1 y Q2 pasan a ser el mismo número de parte y lote: se pierde la diversidad P-MOS / N-MOS "
                                         "(causa común no modelada)")
    st["log"].append(("llaves_bajo", "Dos N-MOS en serie del lado bajo en lugar de P-MOS alto + mando Q4 (sin Q4, R7, R8, DZ, C8)", "[ao]"))

def c_ptc030(st):
    """F1: Bourns MF-MSMF030-2 en lugar de la PTC de 0,1 A (A3B.17, usuario 25/12/2026). Datos de [bournsb], precio de [lcsc25].
    La tasa de falla de F1 no cambia (misma familia); cambia la resistencia en frío, que en la simulación limita la carga."""
    f = bom_get(st, "F1")
    f.update(desc="PTC reajustable Bourns MF-MSMF030-2: 30 V, I_hold 0,30 A, I_trip 0,60 A, R 0,30–3,0 Ω, I_max 10 A",
             lcsc="C12604", usd=0.0483, usd_src="LCSC", pkg="1812")
    for r in st["rows"]:
        if r["ref"] == "F1 PTC" and r["p"]:
            r["nota"] = "misma tasa que la PTC de V3 (familia PTC); MF-MSMF030-2"
    st["riesgos_sin_cuantificar"].append("F1 de 0,3 A y 30 V: ante una sobretensión sostenida pasa a alta resistencia con más corriente "
                                         "que la de 0,1 A, y su tensión máxima es 30 V en lugar de 60 V; D3 no está verificado para esa energía")
    st["log"].append(("ptc030", "F1: PTC de 0,1 A → Bourns MF-MSMF030-2 (0,3 A, 3,0 Ω máx.)", "[bournsb] [lcsc25]"))

def c_sin_umbral(st):
    bom_del(st, "U_in", "Q_in", "R_U1", "R_U2", "R_G", "R_GS", "D6")
    rows_del(st, "Q_in (llave de carga)", "U_in TL431 (umbral de carga)", "Divisor y gate de Q_in", "D6 BAV70", "R_GS, R_U2")
    bom_get(st, "D1")["red"] = "~: AC_A, IN_B; +: V_CF; −: GND"     # carga directa (A3B.14: antes quedaba en V_R, sin conexión)
    st["consumo_quita"] += [("TL431", 1.0), ("D1 → BAV70 → divisor", 0.5)]; st["mc"]["typ_quita"] += 0.1 + 0.01
    st["requisitos_que_no_cumple"].append("«No carga con 9,0 V»: sin el bloqueo, cualquier pulso que cargue C_F pone en marcha la cuenta")
    st["riesgos_sin_cuantificar"].append("R_s recibe la carga completa (½·C·V² ≈ 34 mJ con +20 %, τ ≈ 2,2 ms): debe ser un resistor "
                                         "antipulso con esa capacidad (a elegir, como en V3)")
    st["log"].append(("sin_umbral", "Sin bloqueo de carga (TL431, Q_in, divisor, D6): carga directa por R_s", "modelo"))

def c_sin_prot(st):
    bom_del(st, "F1", "D3")
    bom_get(st, "R_s")["red"] = "IN_A → AC_A"     # A3B.14: antes quedaba en N1, sin conexión
    rows_del(st, "F1 PTC", "D3")
    st["requisitos_que_no_cumple"].append("Protección de entrada: sin fusible ni supresor, una sobretensión de la línea llega a U2 (30 V máx.)")
    st["log"].append(("sin_prot", "Sin fusible F1 ni supresor D3", "modelo"))

def c_paralelo(st, ref, fila):
    c = bom_get(st, ref); crit = c["crit"]; c["crit"] = 0
    d = copy.deepcopy(c); d["ref"] = ref + "b"; d["desc"] = c["desc"] + " (segunda, en paralelo)"; st["bom"].append(d)
    nuevas = []
    for r in st["rows"]:
        if r["ref"] != fila or not r["p"]:
            continue
        if r["ef"] == "P3":
            r["p"] = 0.0; r["nota"] = "la otra pieza en paralelo conduce"
        elif r["ef"] in ("L", "N"):
            r["p"] *= 2; r["nota"] = "dos piezas: los cortos se duplican"
    st["consumo_suma"].append((ref + "b", 1.0)); st["mc"]["typ_suma"] += 0.01
    if ref in ("Q1", "Q2"):
        lo, hi = st["mc"][ref.lower()]; st["mc"][ref.lower()] = (lo / 2, hi / 2); st["Rw"][ref] /= 2
    st["log"].append((f"paralelo_{ref}", f"{ref} doble en paralelo (sus {crit} juntas dejan de ser críticas)", "familia MOSFET"))

# ------------------------------------------------------------------ evaluación
def evaluar(st):
    smd = [c for c in st["bom"] if not c["mano"]]; mano = [c for c in st["bom"] if c["mano"]]
    pl = dict(juntas_smd=sum(c["juntas"] * c["cant"] for c in smd), juntas_mano=sum(c["juntas"] * c["cant"] for c in mano),
              criticas_smd=sum(c["crit"] * c["cant"] for c in smd), criticas_mano=sum(c["crit"] * c["cant"] for c in mano),
              piezas_smd=sum(c["cant"] for c in smd), materiales_usd=sum(c["usd"] * c["cant"] for c in st["bom"]),
              tipos=len({dp.tipo_pieza(c) for c in smd}))
    rows = st["rows"]
    jr = [r for r in rows if r["ref"] == "Juntas" and "Defecto" in r["modo"]][0]
    jr["p"] = ((pl["criticas_smd"] * J["dpmo_smd"] + pl["criticas_mano"] * J["dpmo_mano"] * J["f_term"])
               * 1e-6 * J["f_marg"] * J["f_campo"] * (1 - J["E"]))
    PQ = {q: sum(r["p"] for r in rows if r["ef"] == "L" and r.get("lat") == q and r["p"]) for q in ("Q1", "Q2")}
    tot = {e: sum(r["p"] for r in rows if r["ef"] == e and r["p"]) for e in EFS}
    calc = copy.deepcopy(F["calc"])
    for c in calc:
        if c["ref"] == "Q1 + Q2":
            c["p"] = PQ["Q1"] * PQ["Q2"]
        tot[c["ef"]] += c["p"]
    pr = precio(1000, pl["materiales_usd"], pl["juntas_smd"], pl["tipos"], broker=BROKER)
    costo = pr["puesta"]; acept = costo / (1 - RECHAZO)
    J_us = acept + sum(K_USUARIO[e] * tot[e] for e in EFS)
    # energía (ecuaciones de calculo_B.py, sección 3)
    E = RB["energia"]; V0, Ce, Vcut = E["V0_peor_V"], E["Ce_peor_uF"] * 1e-6, E["V_corte_spec_V"]
    Rw = sum(st["Rw"].values())
    Imax = RB["consumo_uA"]["maximo_con_puente_0_5uA"] - sum(x for _, x in st["consumo_quita"]) + sum(x for _, x in st["consumo_suma"])
    def i2t(Vf): return max(Vf ** 2 - Vcut ** 2, 0) * Ce / (2 * Rw) * 1e3
    en = {}
    for k, t in (("V30", 35.0), ("V50", 55.0)):
        Vf = V0 - Imax * 1e-6 * t / Ce
        adm = {f"{q}": round(((V0 - np.sqrt(q * 1e-3 * 2 * Rw / Ce + Vcut ** 2)) * Ce / t) * 1e6, 1) for q in (2.0, 3.0, 3.7)}
        en[k] = dict(espera_s=t, Vf=round(Vf, 2), I2t_peor_A2ms=round(i2t(Vf), 2), I_adm_uA=adm)
    import hashlib
    clave = json.dumps(sorted([(c["ref"], c["desc"], c["lcsc"], c["cant"], c["usd"], c["juntas"], c["crit"], c["mano"]) for c in st["bom"]]),
                       ensure_ascii=False)
    pl["posiciones"] = len(st["bom"]); pl["config_id"] = hashlib.sha256(clave.encode()).hexdigest()[:8]
    return dict(placa=pl, P=tot, PQ=PQ, costo=costo, costo_aceptada=acept, precio=pr, esperado_usuario=J_us,
                esperado_partes={e: K_USUARIO[e] * tot[e] for e in EFS},
                Rw_ohm=Rw, Rw=st["Rw"], esr=st["esr_txt"], consumo_max_uA=round(Imax, 2), energia=en,
                juntas_p=jr["p"], cambios=st["log"], requisitos_que_no_cumple=st["requisitos_que_no_cumple"],
                riesgos_sin_cuantificar=st["riesgos_sin_cuantificar"])

def montecarlo(st, Imax):
    """Monte Carlo de energía de calculo_B.py (misma semilla y mismo orden de sorteos, de modo que con la
    configuración de V3 reproduce su resultado), con la R del lazo, la ESR y el consumo de la configuración.
    Pregunta que responde: dada una placa sin fallas que acciona dentro de la ventana, ¿qué fracción entrega
    menos de 2, 3, 3,7 o 5 A²·ms por las tolerancias de catálogo? No incluye fuga extra de C_F tras almacenamiento
    ni la probabilidad de salir de la ventana (eso es P2/P4), ni fallas de piezas (eso es P3)."""
    from scipy.stats import beta
    E0 = RB["energia"]; Vcut_spec = E0["V_corte_spec_V"]; CF = 470e-6
    typ = RB["consumo_uA"]["tipico_total"] - st["mc"]["typ_quita"] + st["mc"]["typ_suma"]
    rng = np.random.default_rng(11); N = 1_000_000
    Vp = rng.uniform(10.8, 13.2, N); V0 = Vp - 2 * rng.uniform(0.45, 0.65, N)
    C = CF * rng.uniform(0.8, 1.2, N) * rng.uniform(0.9, 1.0, N)
    Ist = rng.uniform(typ, Imax, N) * 1e-6
    q1, q2 = st["mc"]["q1"], st["mc"]["q2"]
    u = [rng.uniform(1.0, 2.0, N), rng.uniform(0, 1, N), rng.uniform(0, 1, N), rng.uniform(0.02, 0.10, N)]
    Rt = u[0] + q1[0] + (q1[1] - q1[0]) * u[1] + q2[0] + (q2[1] - q2[0]) * u[2] + u[3]
    Vc = rng.uniform(1.6, Vcut_spec, N)
    Tt = {"V30": rng.uniform(25, 35, N), "V50": rng.uniform(45, 55, N)}
    if st["mc"]["esr_extra"]:
        lo, hi = st["mc"]["esr_extra"]; Rt = Rt + rng.uniform(lo, hi, N) - 0.02   # la ESR del híbrido (0,02) ya estaba
    res = {}
    for k in ("V30", "V50"):
        Vf = V0 - Ist * Tt[k] / C
        E = np.maximum(Vf ** 2 - Vc ** 2, 0) * C / (2 * Rt) * 1e3
        d = {"mediana": round(float(np.median(E)), 2), "min": round(float(E.min()), 2)}
        for r in (2.0, 3.0, 3.7, 5.0):
            kk = int(np.sum(E < r))
            d[f"P_menor_{r}"] = {"casos": kk, "cota_sup_unilateral_95": float(beta.ppf(0.95, kk + 1, N - kk)) if kk > 0 else float(1 - 0.05 ** (1 / N))}
        res[k] = d
    return dict(N=N, semilla=11, consumo_tipico_uA=round(typ, 3), consumo_max_uA=round(Imax, 2), resultados=res,
                pregunta="placa sin fallas que acciona dentro de la ventana: fracción con I²t bajo cada valor por tolerancias de catálogo",
                no_incluye="fuga extra de C_F tras almacenamiento; salida de la ventana (P2, P4); fallas de piezas (P3)")

def disenar(cambios):
    st = base()
    for f in cambios:
        f(st)
    ev = evaluar(st)
    ev["montecarlo"] = montecarlo(st, ev["consumo_max_uA"])
    return st, ev

DIS = [
    ("V3", "referencia (A3B.11)", []),
    ("A", "mínimo costo: sin bloqueo de carga, sin protecciones, sin retardo discreto, dos llaves del lado bajo, electrolítico de uso general",
     [lambda s: c_cf(s, "gen"), c_sin_hab, c_llaves_bajo, c_sin_umbral, c_sin_prot]),
    ("A′", "como A pero con bloqueo de carga y protecciones (prevé todos los requisitos; ninguno verificado)",
     [lambda s: c_cf(s, "gen"), c_sin_hab, c_llaves_bajo]),
    ("B", "V3 con electrolítico de uso general y Q5 simple", [lambda s: c_cf(s, "gen"), c_q5_simple]),
    ("C", "V3 con electrolítico AEC-Q200 (Panasonic FK)", [lambda s: c_cf(s, "fk")]),
    ("D", "V3 con Q2, Q1, Q4 y Q_in dobles en paralelo (versión V6)",
     [lambda s: c_paralelo(s, "Q2", "Q2"), lambda s: c_paralelo(s, "Q1", "Q1"), lambda s: c_paralelo(s, "Q4", "Q4"),
      lambda s: c_paralelo(s, "Q_in", "Q_in (llave de carga)")]),
    ("N2", "elegido el 25/12/2026 y reemplazado por N5 el mismo día: A′ con el par Q5A–Q5B de V3 (electrolítico de uso general, dos llaves N del lado bajo)",
     [lambda s: c_cf(s, "gen"), c_llaves_bajo]),
    ("N5", "vigente (usuario, 25/12/2026): N2 con la PTC Bourns MF-MSMF030-2 (3,0 Ω máx.) para cargar con 10,8 V",
     [lambda s: c_cf(s, "gen"), c_llaves_bajo, c_ptc030]),
]
OBJ = {"A": 1.0, "A′": 1.0, "B": 1.7, "C": 2.0, "D": 2.5}

ARCHIVO = {"V3": "V3", "A": "A", "A′": "Ap", "B": "B", "C": "C", "D": "D", "N2": "N2", "N5": "N5"}   # sufijo de archivo de cada diseño

def _t(s):
    s = str(s)
    for x, y in (("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"), ("→", r"$\to$"), ("–", "--"), ("−", "$-$"),
                 ("·", r"$\cdot$"), ("⁻", "-"), ("′", "$'$"), ("≈", r"$\approx$"), ("½", "1/2"), ("τ", r"$\tau$"), ("δ", r"$\delta$")):
        s = s.replace(x, y)
    return s
def _c(v, d=4): return f"{v:.{d}f}".replace(".", ",")
def _sci(x):
    if not x: return "0"
    m, e = f"{x:.2e}".split("e"); return f"${m.replace('.', '{,}')}\\cdot10^{{{int(e)}}}$"

def tabla_bom(k, st, ev, v3):
    """Lista de materiales impresa de cada diseño (la misma con la que se calculan costo, P1–P4 y simulación)."""
    pl = ev["placa"]; base3 = {c["ref"]: c for c in v3["bom"]}
    quita = [r for r in base3 if r not in {c["ref"] for c in st["bom"]}]
    nom = k.replace("′", "$'$")
    o = [r"{\scriptsize\setlength{\tabcolsep}{3pt}\begin{longtable}{>{\raggedright}p{1.0cm}>{\raggedright}p{5.4cm}>{\raggedright}p{1.3cm}rrrr>{\raggedright\arraybackslash}p{3.4cm}}",
         r"\caption{Lista de materiales y conexiones de " + nom + r", configuración \texttt{" + pl["config_id"] + r"} (" + str(pl["posiciones"]) +
         r" posiciones; de \texttt{disenos\_B.py}, la misma lista con la que se calculan su costo, P1--P4 y su simulación). USD a 1000~u; marcas de precio como en la tabla~\ref{tab:bom}. $\star$: cambia respecto de V3. "
         + (r"Salen de V3: " + _t(", ".join(quita)) + "." if quita else "No sale ninguna pieza de V3.") + r"}\label{tab:bom_" + ARCHIVO[k] + r"}\\",
         r"\toprule Ref. & Descripción & Encaps. & Cant. & USD & Juntas & Crít. & Conexiones\\\midrule\endfirsthead",
         r"\toprule Ref. & Descripción & Encaps. & Cant. & USD & Juntas & Crít. & Conexiones\\\midrule\endhead"]
    for c in st["bom"]:
        cam = "" if c["ref"] in base3 and all(base3[c["ref"]].get(f) == c.get(f) for f in ("desc", "lcsc", "usd", "red", "crit")) else r" $\star$"
        usd = _c(c["usd"]) + {"sup": " sup", "A3": " A3"}.get(c.get("usd_src"), "")
        o.append(f"{_t(c['ref'])}{cam} & {_t(c['desc'])} & {_t(c.get('pkg', ''))} & {c['cant']} & {usd} & {c['juntas']}{'*' if c['mano'] else ''} & {c['crit']} & {_t(c.get('red', ''))}\\\\")
    o.append(r"\midrule \multicolumn{4}{l}{Total (* = a mano)} & " + _c(pl["materiales_usd"]) +
             f" & {pl['juntas_smd']}+{pl['juntas_mano']}* & {pl['criticas_smd']}+{pl['criticas_mano']}* & \\\\")
    o.append(r"\bottomrule\end{longtable}}")
    open(os.path.join(HERE, f"tab_B_bom_{ARCHIVO[k]}.tex"), "w").write("\n".join(o) + "\n")

def tabla_memoria(k, st, ev, st3, ev3):
    """Memoria de probabilidades del diseño como diferencia fila por fila con la de V3 (anexo de la memoria de cálculo).
    Cada fila de V3 que sale, cambia (p, efecto, pieza o modo) o entra; luego juntas, la combinación Q1 + Q2 y los totales,
    con la comprobación de que V3 + diferencias = diseño."""
    b = {r["_id"]: r for r in st3["rows"]}; d = {r["_id"]: r for r in st["rows"] if "_id" in r}
    filas = []; delta = {e: 0.0 for e in EFS}
    def ac(r, sg):
        if r["p"] and r["ef"] in delta: delta[r["ef"]] += sg * r["p"]
    for i, r in b.items():
        if r["ref"] == "Juntas": continue
        if i not in d:
            filas.append(("sale", r, None)); ac(r, -1)
        else:
            n = d[i]
            if any(n.get(f) != r.get(f) for f in ("p", "ef", "ref", "modo")):
                filas.append(("cambia", r, n)); ac(r, -1); ac(n, +1)
    for n in st["rows"]:
        if "_id" not in n:
            filas.append(("entra", None, n)); ac(n, +1)
    jb = next(r for r in st3["rows"] if r["ref"] == "Juntas"); jn = next(r for r in st["rows"] if r["ref"] == "Juntas")
    delta["P3"] += jn["p"] - jb["p"]
    q12b = ev3["PQ"]["Q1"] * ev3["PQ"]["Q2"]; q12n = ev["PQ"]["Q1"] * ev["PQ"]["Q2"]; delta["P1"] += q12n - q12b
    for e in EFS:   # comprobación: V3 + diferencias = diseño
        assert abs(ev3["P"][e] + delta[e] - ev["P"][e]) <= 1e-12 * max(ev["P"][e], 1e-15) + 1e-20, (k, e)
    nom = k.replace("′", "$'$")
    o = [r"{\scriptsize\setlength{\tabcolsep}{3pt}\begin{longtable}{>{\raggedright}p{1.25cm}>{\raggedright}p{2.0cm}>{\raggedright}p{3.8cm}lrr>{\raggedright\arraybackslash}p{3.4cm}}",
         r"\caption{Memoria de cálculo de " + nom + r" (\texttt{" + ev["placa"]["config_id"] + r"}): diferencias fila por fila con la de V3 (anexo~\ref{sec:memoria}). $p$ por placa y por uso. «Ef.»: efecto en V3 $\to$ en " + nom +
         r". Generada por \texttt{disenos\_B.py}, que comprueba que V3 más estas diferencias da el total de " + nom + r".}\label{tab:mem_" + ARCHIVO[k] + r"}\\",
         r"\toprule Cambio & Pieza & Modo & Ef. & $p$ en V3 & $p$ en " + nom + r" & Nota\\\midrule\endfirsthead",
         r"\toprule Cambio & Pieza & Modo & Ef. & $p$ en V3 & $p$ en " + nom + r" & Nota\\\midrule\endhead"]
    for tipo, r, n in filas:
        x = n or r
        ef = (r["ef"] if r else "—") + ("" if n is None or r is None or n["ef"] == r["ef"] else r" $\to$ " + n["ef"])
        if r is None: ef = n["ef"]
        o.append(f"{tipo} & {_t(x['ref'])} & {_t(x['modo'])} & {ef} & {_sci(r['p']) if r else '—'} & {_sci(n['p']) if n else '—'} & {_t(n.get('nota', '') if n else 'la pieza no está')}\\\\")
    o.append(f"recalcula & Juntas & {_t(jn['modo'])} & P3 & {_sci(jb['p'])} & {_sci(jn['p'])} & {ev3['placa']['criticas_smd']}+{ev3['placa']['criticas_mano']} $\\to$ {ev['placa']['criticas_smd']}+{ev['placa']['criticas_mano']} juntas críticas\\\\")
    o.append(f"recalcula & Q1 + Q2 & cortos latentes independientes (producto) & P1 & {_sci(q12b)} & {_sci(q12n)} & $P_{{Q1}} \\cdot P_{{Q2}}$\\\\")
    o.append(r"\midrule")
    for e in EFS:
        o.append(f"total & & & {e} & {_sci(ev3['P'][e])} & {_sci(ev['P'][e])} & diferencia {_sci(delta[e]) if delta[e] >= 0 else '$-$' + _sci(-delta[e])}\\\\")
    o.append(r"\bottomrule\end{longtable}}")
    open(os.path.join(HERE, f"tab_B_mem_{ARCHIVO[k]}.tex"), "w").write("\n".join(o) + "\n")
    return len(filas)

def arquitectura(st):
    """Bloques de cada diseño, leídos de su lista de materiales (no de la descripción)."""
    r = {c["ref"] for c in st["bom"]}; cf = next(c for c in st["bom"] if c["ref"] == "C_F")["desc"]
    return dict(bloqueo="U_in" in r, proteccion="F1" in r and "D3" in r,
                habilitacion="par" if {"Q5A", "Q5B"} <= r else ("simple" if "Q5" in r else "no"),
                llaves=("P alto + N bajo" if "Q4" in r else "N + N bajo") + (", dobles en paralelo" if "Q1b" in r else ""),
                cf=("híbrido ZK" if "EEHZK" in cf else "AEC-Q200 FK" if "FK" in cf else "electrolítico general RST"),
                q_in_doble="Q_inb" in r)

if __name__ == "__main__":
    out = {}; ST = {}
    for k, desc, ch in DIS:
        st, ev = disenar(ch)
        ev["descripcion"] = desc; ev["objetivo_usd"] = OBJ.get(k)
        ev["bom"] = [dict(ref=c["ref"], desc=c["desc"], lcsc=c["lcsc"], usd=c["usd"], juntas=c["juntas"], crit=c["crit"], mano=c["mano"])
                     for c in st["bom"]]
        out[k] = ev
        ST[k] = st
    st3 = ST["V3"]; nmem = {}
    for k in ARCHIVO:
        out[k]["arquitectura"] = arquitectura(ST[k])
        if k != "V3":
            tabla_bom(k, ST[k], out[k], st3)
            nmem[k] = tabla_memoria(k, ST[k], out[k], st3, out["V3"])
    L = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{l>{\raggedright}p{1.3cm}>{\raggedright}p{1.5cm}>{\raggedright}p{1.7cm}>{\raggedright}p{2.6cm}>{\raggedright}p{2.4cm}rl}",
         r"\toprule Diseño & Bloqueo de carga & Protección de entrada & Retardo de habilitación & Llaves de potencia & $C_F$ & Pos. & Config.\\\midrule"]
    for k in ["A", "A′", "N2", "N5", "B", "C", "V3", "D"]:
        a_ = out[k]["arquitectura"]
        L.append(f"{k} & {'sí' if a_['bloqueo'] else 'no'}{' (Q\\_in doble)' if a_['q_in_doble'] else ''} & {'sí' if a_['proteccion'] else 'no'} & "
                 f"{ {'par': 'par Q5A--Q5B', 'simple': 'Q5 simple', 'no': 'no'}[a_['habilitacion']]} & {a_['llaves']} & {a_['cf']} & "
                 f"{out[k]['placa']['posiciones']} & \\texttt{{{out[k]['placa']['config_id']}}}\\\\")
    L.append(r"\bottomrule\end{tabular}}")
    open(os.path.join(HERE, "tab_B_disenos_arq.tex"), "w").write("\n".join(L).replace("A′", "A$'$") + "\n")
    print("memoria (filas de diferencia):", nmem)
    # verificación: sin cambios se reproduce V3
    v3 = out["V3"]
    for e in EFS:
        assert abs(v3["P"][e] - F["tot"][e]) <= 1e-12 * max(1, F["tot"][e]) + 1e-18, (e, v3["P"][e], F["tot"][e])
    assert abs(v3["placa"]["materiales_usd"] - F["placa"]["materiales_usd"]) < 1e-9
    assert v3["placa"]["criticas_smd"] == F["placa"]["criticas_smd"] and v3["placa"]["tipos"] == F["placa"]["tipos_de_pieza"]
    assert abs(v3["costo"] - RB["costo_por_cantidad"]["1000"]["puesta"]) < 1e-5
    VR = json.load(open(os.path.join(HERE, "variantes_B.json")))
    vr3 = next(x for x in VR["variantes"] if x["id"] == "V3")
    for e in EFS:
        assert abs(vr3["P"][e] - v3["P"][e]) <= 1e-12 * v3["P"][e] + 1e-20, ("registro V3", e, vr3["P"][e], v3["P"][e])
    mcb = RB["montecarlo"]["resultados"]
    for k in ("V30", "V50"):
        assert v3["montecarlo"]["resultados"][k]["mediana"] == mcb[k]["mediana"] and v3["montecarlo"]["resultados"][k]["min"] == mcb[k]["min"], ("MC V3", k)
        for r in (2.0, 3.0, 3.7, 5.0):
            assert v3["montecarlo"]["resultados"][k][f"P_menor_{r}"]["casos"] == mcb[k][f"P_menor_{r}"]["casos"]
    vr6 = next(x for x in VR["variantes"] if x["id"] == "V6")
    for e in EFS:
        assert abs(vr6["P"][e] - out["D"]["P"][e]) <= 1e-12 * out["D"]["P"][e] + 1e-20, ("V6 = D", e)
    out["_verificacion"] = ("sin cambios, el script reproduce P1–P4, materiales, juntas críticas y tipos de V3; "
                            "V3 del registro de versiones (variantes_B.json) coincide con el modelo completo antes de redondear")
    # cada cambio por separado sobre V3
    SOLOS = [("cf_fk", "C_F híbrido → aluminio Panasonic FK (AEC-Q200)", [lambda s: c_cf(s, "fk")]),
             ("cf_gen", "C_F híbrido → aluminio KNSCHA RST (uso general)", [lambda s: c_cf(s, "gen")]),
             ("q5_simple", "Q5 simple en lugar del par en serie", [c_q5_simple]),
             ("sin_hab", "Sin retardo discreto de habilitación", [c_sin_hab]),
             ("llaves_bajo", "Dos N-MOS del lado bajo en lugar de P-MOS alto + Q4", [c_llaves_bajo]),
             ("sin_umbral", "Sin bloqueo de carga (TL431, Q_in)", [c_sin_umbral]),
             ("sin_prot", "Sin fusible ni supresor", [c_sin_prot]),
             ("paralelos", "Q2, Q1, Q4 y Q_in dobles en paralelo", next(c for k, _, c in DIS if k == "D"))]
    solos = {}
    for k, d, ch in SOLOS:
        _, ev = disenar(ch)
        solos[k] = dict(desc=d, dC=ev["costo_aceptada"] - v3["costo_aceptada"], dP={e: ev["P"][e] - v3["P"][e] for e in EFS},
                        dJ=ev["esperado_usuario"] - v3["esperado_usuario"], fuente=ev["cambios"][-1][2] if ev["cambios"] else "")
    out["_cambios_solos"] = solos
    # A a 5000 u con los mismos precios de piezas (cota: a 5000 u las piezas también bajan)
    a = out["A"]["placa"]
    out["_A_5000u"] = precio(5000, a["materiales_usd"], a["juntas_smd"], a["tipos"], broker=BROKER)["puesta"] / (1 - RECHAZO)
    out["_fijo_por_aceptada"] = precio(1000, 0, 0, 0, broker=BROKER)["puesta"] / (1 - RECHAZO)
    json.dump(out, open(os.path.join(HERE, "disenos_B.json"), "w"), indent=1, ensure_ascii=False)

    # ---------------------------------------------------------------- tablas LaTeX
    def sci(x):
        if x == 0: return "0"
        m, e = f"{x:.2e}".split("e"); return f"${m.replace('.', '{,}')}\\cdot10^{{{int(e)}}}$"
    def ssci(x):
        return ("$+$" if x > 0 else ("$-$" if x < 0 else "")) + (sci(abs(x)) if x else "0")
    def c2(x): return f"{x:.2f}".replace(".", ",")
    def tx(t):
        for a_, b_ in (("_", r"\_"), ("%", r"\%"), ("≈", r"$\approx$"), ("→", r"$\to$"), ("½", "1/2"), ("·", r"$\cdot$"), ("⁻⁶", r"$^{-6}$")):
            t = t.replace(a_, b_)
        return t
    orden = ["A", "A′", "N2", "N5", "B", "C", "V3", "D"]
    L = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{lrrrrrrrrr}",
         r"\toprule Diseño & Objetivo & Puesta & Aceptada & P1 & P2 & P3 & P4 & $J$ (USD) & \Itt{} V50\\",
         r" & (USD) & (USD) & (USD) & & & & & & (\Asms)\\\midrule"]
    for k in orden:
        v = out[k]
        L.append(f"{k} & {c2(v['objetivo_usd']) if v['objetivo_usd'] else '—'} & {c2(v['costo'])} & {c2(v['costo_aceptada'])} & "
                 + " & ".join(sci(v['P'][e]) for e in EFS) + f" & {c2(v['esperado_usuario'])} & {c2(v['energia']['V50']['I2t_peor_A2ms'])}\\\\")
    L.append(r"\bottomrule\end{tabular}}")
    open(os.path.join(HERE, "tab_B_disenos.tex"), "w").write("\n".join(L).replace("A′", "A$'$") + "\n")

    L = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{>{\raggedright}p{5.4cm}rrrrr}",
         r"\toprule Cambio aplicado solo sobre V3 & $\Delta C$ (USD) & $\Delta$P1 & $\Delta$P2 & $\Delta$P3 & $\Delta J$ (USD)\\\midrule"]
    for k, v in solos.items():
        L.append(f"{tx(v['desc'])} & {c2(v['dC'])} & {ssci(v['dP']['P1'])} & {ssci(v['dP']['P2'])} & {ssci(v['dP']['P3'])} & {c2(v['dJ'])}\\\\")
    L.append(r"\bottomrule\end{tabular}}")
    open(os.path.join(HERE, "tab_B_disenos_cambios.tex"), "w").write("\n".join(L) + "\n")

    refs3 = {c["ref"]: c for c in out["V3"]["bom"]}
    L = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{l>{\raggedright}p{3.6cm}>{\raggedright}p{2.3cm}rrrrrl}",
         r"\toprule Diseño & Sale de V3 & Entra o cambia & Mat. (USD) & Juntas SMD & Críticas & Tipos & Pos. & Config.\\\midrule"]
    for k in ["A", "A′", "N2", "N5", "B", "C", "D"]:
        v = out[k]; rk = {c["ref"]: c for c in v["bom"]}
        sale = [r for r in refs3 if r not in rk]
        entra = [r for r in rk if r not in refs3 or rk[r]["desc"] != refs3[r]["desc"]]
        L.append(f"{tx(k)} & {tx(', '.join(sale)) or '—'} & {tx(', '.join(entra)) or '—'} & {c2(v['placa']['materiales_usd'])} & "
                 f"{v['placa']['juntas_smd']} & {v['placa']['criticas_smd']} & {v['placa']['tipos']} & {v['placa']['posiciones']} & \\texttt{{{v['placa']['config_id']}}}\\\\")
    v = out["V3"]["placa"]
    L.append(f"V3 & — & — & {c2(v['materiales_usd'])} & {v['juntas_smd']} & {v['criticas_smd']} & {v['tipos']} & {v['posiciones']} & \\texttt{{{v['config_id']}}}\\\\")
    L.append(r"\bottomrule\end{tabular}}")
    open(os.path.join(HERE, "tab_B_disenos_bom.tex"), "w").write("\n".join(L).replace("A′", "A$'$") + "\n")

    L = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{l>{\raggedright}p{3.9cm}rrrrr}",
         r"\toprule Diseño & ESR de $C_F$ en el peor caso & $R$ del lazo ($\Omega$) & Consumo máx. (µA) & \Itt{} V30 & \Itt{} V50 & $I_{adm}$ V50, 3~\Asms{} (µA)\\\midrule"]
    for k in orden:
        v = out[k]
        L.append(f"{tx(k)} & {tx(v['esr'].split(':')[0])}: {c2(v['Rw']['esr'])}~$\\Omega$ & {c2(v['Rw_ohm'])} & {c2(v['consumo_max_uA'])} & "
                 f"{c2(v['energia']['V30']['I2t_peor_A2ms'])} & {c2(v['energia']['V50']['I2t_peor_A2ms'])} & {c2(v['energia']['V50']['I_adm_uA']['3.0'])}\\\\")
    L.append(r"\bottomrule\end{tabular}}")
    open(os.path.join(HERE, "tab_B_disenos_energia.tex"), "w").write("\n".join(L).replace("A′", "A$'$") + "\n")

    L = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{llrrrrrrr}",
         r"\toprule Diseño & Config. & Variante & Mediana & Mínimo & $<2$ & $<3$ & $<3{,}7$ & $<5$~\Asms\\\midrule"]
    for k in orden:
        v = out[k]
        for z in ("V30", "V50"):
            m = v["montecarlo"]["resultados"][z]
            L.append((f"{k} & \\texttt{{{v['placa']['config_id']}}}" if z == "V30" else " & ") + f" & {z} & {c2(m['mediana'])} & {c2(m['min'])} & "
                     + " & ".join(str(m[f"P_menor_{r}"]["casos"]) for r in ("2.0", "3.0", "3.7", "5.0")) + "\\\\")
    L.append(r"\bottomrule\end{tabular}}")
    open(os.path.join(HERE, "tab_B_disenos_mc.tex"), "w").write("\n".join(L).replace("A′", "A$'$") + "\n")

    L = []
    for k in ["A", "A′", "N2", "N5", "B", "C", "D"]:
        v = out[k]
        def txm(x):
            for a_, b_ in (("V_CF", "@VCF@"), ("C_F", "@CF@"), ("R_s", "@RS@")):
                x = x.replace(a_, b_)
            x = tx(x)
            for a_, b_ in (("@VCF@", "$V_{CF}$"), ("@CF@", "$C_F$"), ("@RS@", "$R_s$"), ("V²", "V$^2$")):
                x = x.replace(a_, b_)
            return x
        it = [r"\textbf{No cumple:} " + txm(x) for x in v["requisitos_que_no_cumple"]] + [r"\textbf{Sin cuantificar:} " + txm(x) for x in v["riesgos_sin_cuantificar"]]
        if not it: it = ["El diseño prevé todos los requisitos (previsión de cálculo; ninguno verificado en placa) y no agrega riesgos sin cuantificar respecto de V3."]
        L.append(r"\paragraph{Diseño " + k.replace("A′", "A$'$") + r".}" + "\n" + r"\begin{itemize}\setlength{\itemsep}{0pt}" + "\n"
                 + "\n".join(r"\item " + x for x in it) + "\n" + r"\end{itemize}")
    open(os.path.join(HERE, "tab_B_disenos_riesgos.tex"), "w").write("\n".join(L) + "\n")

    for k, v in out.items():
        if k.startswith("_"): continue
        print(f"{k:3s} {v['costo']:.3f} acept {v['costo_aceptada']:.3f} mat {v['placa']['materiales_usd']:.4f} j {v['placa']['juntas_smd']} "
              f"crit {v['placa']['criticas_smd']} t {v['placa']['tipos']} | " + " ".join(f"{e} {v['P'][e]:.3e}" for e in EFS)
              + f" | J {v['esperado_usuario']:.3f} | I2t V50 {v['energia']['V50']['I2t_peor_A2ms']} Iadm3 {v['energia']['V50']['I_adm_uA']['3.0']} Imax {v['consumo_max_uA']}")
