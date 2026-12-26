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
                mc=dict(q1=(0.04, 0.085), q2=(0.02, 0.048), esr_extra=None, typ_quita=0.0, typ_suma=0.0, Vp=(10.8, 13.2)),
                Ce_factor=1.0, V0_peor=None, V0_txt="10,8~V de línea menos dos diodos del puente (resultados\\_B.json)")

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
    elif cual == "rvt":
        # [rvt] KNSCHA, serie RVT, catálogo 2024C1 y hoja 225RV0038 (15/03/2025): 470 µF 25 V ø8 × 10,2; −40 a +105 °C; tan δ 0,16
        # (120 Hz, 20 °C); fuga ≤ 0,01·C·V (117,5 µA) a 2 min; Z(−25 °C)/Z(20 °C) ≤ 2; vida 2000 h a 105 °C; en estante 1000 h a
        # 105 °C con los mismos límites que la vida (fuga ≤ valor inicial). LCSC C46682860, 0,0372 USD (1000 u), leído el 25/12/2026.
        c.update(desc="Electrolítico de aluminio KNSCHA 225RV0038, 470 µF 25 V, serie RVT (uso general)", lcsc="C46682860",
                 usd=0.0372, usd_src="LCSC", pkg="ø8 × 10,2 SMD", juntas=2, crit=2,
                 red="+: V_CF; −: GND", por_que="Los dos terminales.")
        esr = 0.16 / (2 * np.pi * 120 * 470e-6) * 2
        st["esr_txt"] = "RVT: tan δ 0,16 a 120 Hz → 0,45 Ω a 20 °C; × 2 por Z(−25 °C)/Z(20 °C) → 0,90 Ω [rvt]"
        st["riesgos_sin_cuantificar"] = [x for x in st["riesgos_sin_cuantificar"] if not x.startswith("fuga de C_F al primer uso")]
        st["riesgos_sin_cuantificar"].append("fuga de C_F al primer uso tras almacenamiento: la serie RVT da la vida en estante dentro del "
                                             "límite inicial (la RST admite 200 %); el ensayo de lote sigue siendo condición")
        fuente = "[rvt] [217N2]"
        st["mc"]["esr_extra"] = (esr / 2, esr)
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
        if r["ref"] == "C_F" and r["p"] and r["lam"] != LAM_ALU:     # una sola vez (A3B.19: c_cf puede aplicarse dos veces)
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

# ------------------------------------------------------------------ consigna C1 (A3B.19, usuario 25/12/2026): entrada de 0 a 40 V sostenidos
# Fuentes nuevas (leídas el 25/12/2026; hojas descargadas de LCSC y guardadas en el PDF del informe):
#   [pjm]    PJSEMI PJM2309PSA rev. 1.1 (ene. 2019): P-MOS 60 V, V_GS ±20 V, I_D 2 A, V_GS(th) −1,5…−3 V a 250 µA, R_DS(on) ≤ 200 mΩ
#            a −10 V y ≤ 400 mΩ a −4,5 V, I_DSS ≤ 1 µA a −60 V, C_iss 850 pF; figuras de salida, transferencia, potencia de pulso
#            único (≈ 6,7 W a 10 ms, ≈ 1 W a 1 s) y área de operación segura. LCSC C411721, 0,0426 USD (1000 u).
#   [bc846]  FOSAN BC846B (SOT-23): V_CEO 65 V, V_CBO 80 V, V_EBO 6 V (BV_EBO ≥ 5 V), I_C 100 mA, P 200 mW, h_FE 200–450 a 2 mA,
#            I_CBO ≤ 100 nA a 70 V. LCSC C2926206, 0,0067 USD.
#   [bzt]    FOSAN BZT52C2V0–C75 (SOD-123): BZT52C20 V_Z 18,8–21,2 V a 5 mA, r_dif ≤ 45 Ω a 5 mA y ≤ 225 Ω a 1 mA, S_Z 12,4–16,0 mV/K,
#            I_R ≤ 0,05 µA a 14 V, 500 mW. LCSC C5353044, 0,0093 USD.
#   [jk]     Jinrui JK-mSMD030-60 (edición A0): PTC 60 V, I_max 40 A, I_hold 0,30 A, I_trip 0,60 A, R 0,250–3,800 Ω,
#            ≤ 0,10 s a 8 A. LCSC C2830263, 0,0298 USD.
#   [tl431s] TI SLVS543S tabla 6.1: V_KA ≤ 37 V (absoluto), I_ref −0,05…10 mA; tabla 6.4: V_KA ≤ 36 V; §8.4.1 y 9.2.1 (comparador).
#   [217bjt] MIL-HDBK-217F N2 §6.3: transistor bipolar de baja frecuencia, λ_b 0,00074/10⁶ h × π_Q 8 (plástico) = 5,9 FIT (alto);
#            bajo: supuesto 10 veces menor (como la familia de supresores). Media geométrica 1,87 FIT.
LAM_BJT = (0.59 * 5.9) ** 0.5
LAM = {"res": 0.02433105012119288, "tvs": 7.273238618387272}
def _fila(st, ref, modo, ef, lam, frac, cond, nota, blk="ent", fam=None):
    st["rows"].append(dict(blk=blk, ref=ref, modo=modo, ef=ef, lat=None, fam=fam, lam=lam, frac=frac, cond_ef=cond,
                           p=lam * 1e-9 * H * frac * cond, nota=nota))
def _pieza(st, **k):
    c = dict(cant=1, usd_src="LCSC", mano=False, por_que=""); c.update(k); st["bom"].append(c)

def c_entrada_c1(st, ov="cascodo"):
    """Etapa de entrada para la consigna C1: llave de carga de 60 V, R_s y F1 después de Q_in (la medición de U_SUB y de U_SOB
    queda libre de la caída de la corriente de carga), sin D3 y con bloqueo de sobretensión con histéresis.
    ov = "cascodo": el bloqueo apaga un NPN en cascodo entre el TL431 y R_G; el cascodo limita además V_KA del TL431.
    ov = "pnp":     un PNP corta gate–source de Q_in (el TL431 queda encendido); R_G pasa a 2512 por la potencia a 40 V."""
    q = bom_get(st, "Q_in")
    q.update(desc="P-MOS PJSEMI PJM2309PSA, 60 V, llave de carga", lcsc="C411721", usd=0.0426, usd_src="LCSC", pkg="SOT-23",
             red="S: V_R; D: N_QD; G: G_IN")
    bom_get(st, "D1")["red"] = "~: IN_A, IN_B; +: V_R; −: GND"
    bom_get(st, "D6")["red"] = "A1: IN_A; A2: IN_B; K: V_SEN"
    f1 = [c for c in st["bom"] if c["ref"] == "F1"]
    if f1:
        f1[0]["red"] = "N_QD → N_F"; bom_get(st, "R_s")["red"] = "N_F → V_CF"
    else:
        bom_get(st, "R_s")["red"] = "N_QD → V_CF"
    bom_del(st, "D3"); rows_del(st, "D3")
    for r in st["rows"]:
        if r["ref"] == "Q_in (llave de carga)" and r["p"]:
            r["nota"] = "PJM2309PSA: misma familia MOSFET (sin dato del fabricante)"
    if ov == "cascodo":
        bom_get(st, "U_in")["red"] = "K: N_K; A: GND; REF: REF"
        _pieza(st, ref="Q_c", desc="NPN FOSAN BC846B, 65 V, cascodo del TL431 (V_KA ≤ V_B − 0,6 V)", lcsc="C2926206", usd=0.0067,
               pkg="SOT-23", juntas=3, crit=3, red="C: G_Q; B: N_CB; E: N_K", por_que="Serie con el mando de Q_in.")
        _pieza(st, ref="R_cb", desc="100 kΩ (base del cascodo desde V_SEN)", lcsc="básica", usd=0.0012, usd_src="A3", pkg="0603",
               juntas=2, crit=2, red="V_SEN – N_CB", por_que="Abierto: el cascodo no conduce y Q_in no cierra.")
        _pieza(st, ref="Q_ov", desc="NPN FOSAN BC846B, 65 V, bloqueo de sobretensión (apaga el cascodo)", lcsc="C2926206", usd=0.0067,
               pkg="SOT-23", juntas=3, crit=0, red="C: N_CB; B: N_OB; E: GND", por_que="Abierto solo pierde el bloqueo.")
        lam_q = LAM_BJT; fuente_ov = "[bc846] [bzt] [217bjt] [tl431s]"
        _fila(st, "Q_c (cascodo)", "Abierto o no conduce", "P3", lam_q, 0.27, 1.0, "Q_in no cierra; λ de [217bjt], reparto de modos del MOSFET (supuesto)")
        _fila(st, "Q_c (cascodo)", "Corto colector–emisor", "L", lam_q, 0.56, 1.0, "pierde el bloqueo de sobretensión y la protección de V_KA (latente)")
        _fila(st, "Q_c (cascodo)", "Deriva (h_FE baja, fuga)", "P3", lam_q, 0.17, 0.1, "como la deriva de los MOSFET")
        _fila(st, "R_cb", "Abierto", "P3", LAM["res"], 0.59, 1.0, "el cascodo no conduce")
        _fila(st, "Q_ov (bloqueo)", "Corto colector–emisor o conduce siempre", "P3", lam_q, 0.56, 1.0, "el cascodo queda apagado: Q_in no cierra")
        _fila(st, "Q_ov (bloqueo)", "Abierto o no conduce", "L", lam_q, 0.27, 1.0, "pierde el bloqueo de sobretensión (latente)")
        _fila(st, "Q_ov (bloqueo)", "Deriva (h_FE, fuga)", "P3", lam_q, 0.17, 0.1, "como la deriva de los MOSFET")
        _fila(st, "R_hy", "Corto", "P3", LAM["res"], 0.05, 1.0, "G_Q a la base de Q_ov: el bloqueo se traba con la línea en la ventana")
    else:
        rg = bom_get(st, "R_G")
        rg.update(desc="3,3 kΩ 1 W (gate de Q_in al TL431; disipa ≈ 0,41 W con 40 V y el bloqueo activo)", lcsc="C48392188",
                  usd=0.0158, usd_src="LCSC", pkg="2512")
        _pieza(st, ref="Q_ov", desc="Par NPN + PNP con resistores de polarización PUMD3 (TECH PUBLIC), bloqueo de sobretensión",
               lcsc="C53100474", usd=0.0276, pkg="SOT-363", juntas=6, crit=0, red="NPN: B ← N_Z, E: GND, C → base PNP; PNP: E: V_R, C: G_IN",
               por_que="Abierto solo pierde el bloqueo.")
        fuente_ov = "[bzt] [217bjt] (PUMD3: hoja TECH PUBLIC no verificada)"
        _fila(st, "Q_ov PUMD3", "Corto del PNP o del NPN (cualquiera de los dos)", "P3", 2 * LAM_BJT, 0.56, 1.0, "gate–source de Q_in en corto: no cierra")
        _fila(st, "Q_ov PUMD3", "Abierto", "L", 2 * LAM_BJT, 0.27, 1.0, "pierde el bloqueo (latente)")
        st["riesgos_sin_cuantificar"].append("PUMD3 de TECH PUBLIC: los valores de la página de LCSC (13 kΩ, relación 1,2) no coinciden con "
                                             "el PUMD3 de Nexperia (10 kΩ / 10 kΩ); falta la hoja del fabricante")
    _pieza(st, ref="D_ov", desc="Zener FOSAN BZT52C20 (18,8–21,2 V a 5 mA), umbral de sobretensión", lcsc="C5353044", usd=0.0093,
           pkg="SOD-123", juntas=2, crit=0, red="K: V_SEN; A: N_Z", por_que="Abierto solo pierde el bloqueo.")
    _fila(st, "D_ov", "Corto", "P3", LAM["tvs"], 0.2, 1.0, "el bloqueo se activa con cualquier línea: no carga")
    _fila(st, "D_ov", "Abierto", "L", LAM["tvs"], 0.45, 1.0, "pierde el bloqueo (latente)")
    _fila(st, "D_ov", "Deriva: V_Z baja o fuga alta", "P3", LAM["tvs"], 0.35, 0.1, "U_SOB baja dentro de la ventana")
    if ov == "cascodo":
        _pieza(st, ref="R_z", desc="10 kΩ (serie del zener del bloqueo)", lcsc="básica", usd=0.0012, usd_src="A3", pkg="0603", juntas=2, crit=0,
               red="N_Z – N_OB", por_que="Abierto solo pierde el bloqueo.")
        _pieza(st, ref="R_be", desc="10 kΩ (base–emisor de Q_ov)", lcsc="básica", usd=0.0012, usd_src="A3", pkg="0603", juntas=2, crit=0,
               red="N_OB – GND", por_que="Abierto: la fuga del zener queda sin descarga (sin efecto con 50 nA).")
        _pieza(st, ref="R_hy", desc="1 MΩ 1 % (histéresis: de G_Q a la base de Q_ov)", lcsc="básica", usd=0.0012, usd_src="sup", pkg="0603",
               juntas=2, crit=0, red="G_Q – N_OB", por_que="Abierto solo pierde la histéresis.")
    st["consumo_quita"].append(("D3 (fuga del TVS en V_CF: no estaba en el presupuesto)", 0.0))
    st["riesgos_sin_cuantificar"].append("sin supresor D3: un transitorio de la línea por encima de 40 V no tiene limitador (la consigna C1 llega a 40 V); "
                                         "las piezas expuestas soportan 60 V (Q_in), 65 V (Q_c, Q_ov), 100 V (BAV70) y 1000 V (puente)")
    st["riesgos_sin_cuantificar"].append("una rampa lenta de la línea que atraviesa la ventana carga C_F mientras está dentro (no se distingue de un pulso válido); "
                                         "el bloqueo impide que siga cargando por encima de U_SOB")
    st["log"].append(("entrada_c1_" + ov, "Entrada C1: Q_in de 60 V, R_s y F1 después de Q_in, sin D3, bloqueo de sobretensión ("
                      + ("NPN en cascodo + zener + NPN, con histéresis" if ov == "cascodo" else "zener + par NPN/PNP sobre la gate, R_G de 1 W") + ")",
                      "[pjm] " + fuente_ov))

def c_deb(st):
    """Alternativa registrada (A3B.19, no adoptada): D_eb BAV70 con los ánodos en N_K y el cátodo en N_CB. Limita la V_EB inversa de
    Q_c en el encendido con sobretensión (simulación: 7,3–8,7 V durante ≈ 0,3 ms, sobre V_EBO = 6 V [bc846]; en régimen 0,03 V).
    Mismo tipo que D6: no agrega tipo. Adoptado en N9 (N8 + D_eb); en N6 y N7 pasa el costo de N5."""
    _pieza(st, ref="D_eb", desc="Doble diodo de cátodo común BAV70 (ánodos unidos: limita la V_EB inversa de Q_c con el bloqueo activo)",
           lcsc="a elegir", usd=0.005, usd_src="sup", pkg="SOT-23", juntas=3, crit=3, red="A1: N_K; A2: N_K; K: N_CB",
           por_que="Corto: base y emisor de Q_c unidos, Q_in no cierra.")
    lam_d = next(r["lam"] for r in st["rows"] if r["ref"] == "D6 BAV70")
    _fila(st, "D_eb BAV70", "Corto (cualquiera de los dos diodos)", "P3", lam_d, 0.16, 1.0, "base y emisor de Q_c unidos: Q_in no cierra")
    _fila(st, "D_eb BAV70", "Abiertos los dos", "L", lam_d, 0.24 ** 2, 1.0, "vuelve el transitorio de V_EB inversa (latente)")
    st["log"].append(("deb", "D_eb BAV70 entre N_K y N_CB (limita la V_EB inversa de Q_c)", "[bc846] simulacion_c1_B.py"))

def c_qov_nk(st):
    """Alternativa registrada (A3B.19, no adoptada): emisor de Q_ov y R_be a N_K en lugar de GND. Sin piezas nuevas; V_EB de Q_c
    queda en 0,3 V, pero con el bloqueo activo nada baja el cátodo del TL431 mientras C_REF retarda REF: V_KA transitoria hasta
    39 V con 40 V de línea (N7, simulación), sobre los 37 V de máximo absoluto [tl431s]."""
    bom_get(st, "Q_ov")["red"] = "C: N_CB; B: N_OB; E: N_K"; bom_get(st, "R_be")["red"] = "N_OB – N_K"
    st["log"].append(("qov_nk", "Emisor de Q_ov y R_be a N_K (sin piezas nuevas)", "simulacion_c1_B.py"))

def c_sob26(st):
    """Alternativa con precio solamente (A3B.19, sin simular ni hojas verificadas): U_SOB cerca de 26 V. D_ov BZT52C24 (22,8–25,6 V,
    LCSC C5353046, 0,0091 USD; misma hoja FOSAN que la C20 [bzt]) da una línea de bloqueo ≈ 24,6–27,4 V. Con 25 V de C_F y de C_loc
    no alcanza: C_F KNSCHA XT470UF35V90RV0080 (470 µF 35 V, ø10 × 10,5, LCSC C2992611, 0,0694 USD) y C_loc 10 µF 50 V X5R 1206
    (HRE, LCSC C6119958, 0,0388 USD; tipo nuevo). Precios leídos en LCSC y JLCPCB el 25/12/2026."""
    bom_get(st, "D_ov").update(desc="Zener FOSAN BZT52C24 (22,8–25,6 V a 5 mA), umbral de sobretensión", lcsc="C5353046", usd=0.0091)
    bom_get(st, "C_F").update(desc="Electrolítico de aluminio KNSCHA XT470UF35V90RV0080, 470 µF 35 V", lcsc="C2992611", usd=0.0694, pkg="ø10 × 10,5 SMD")
    bom_get(st, "C_loc").update(desc="10 µF 50 V X5R 1206 (HRE)", lcsc="C6119958", usd=0.0388, pkg="1206")
    st["log"].append(("sob26", "U_SOB ≈ 26 V: BZT52C24, C_F de 35 V y C_loc de 50 V (solo precio)", "LCSC/JLCPCB 25/12/2026"))

def c_hist_uv(st, R_M=1.0):
    """Histéresis del umbral de subtensión (A3B.19): R_UH de N_QD (drain de Q_in) a REF. Cuando Q_in empieza a conducir, N_QD
    sube y empuja REF hacia arriba: Q_in cierra de golpe en lugar de quedar en zona lineal (la simulación sin R_UH da carga
    parcial y accionamiento con poca energía en la esquina de umbral alto, a líneas sobre U_SUB). Resistor básico 0603."""
    _pieza(st, ref="R_UH", desc=f"{R_M:g} MΩ 1 % (histéresis del umbral de subtensión: de N_QD a REF)".replace(".", ","), lcsc="básica",
           usd=0.0012, usd_src="A3", pkg="0603", juntas=2, crit=0, red="N_QD – REF", por_que="Abierto solo pierde la histéresis.")
    _fila(st, "R_UH", "Corto", "P3", LAM["res"], 0.05, 1.0, "N_QD unido a REF: el umbral cae a la tensión de C_F; con C_F descargado no carga")
    st["log"].append(("hist_uv", f"R_UH {R_M:g} MΩ de N_QD a REF (histéresis de subtensión)".replace(".", ","), "simulacion_B.py"))

def c_cref(st, uF=1.0):
    """uF = 1,0: Samsung CL10A105KB8NNNC (tipo de C4); uF = 0,1: Yageo CC0603KRX7R9BB104 (tipo de C5). Ninguno agrega tipo."""
    if uF < 0.5:
        _pieza(st, ref="C_REF", desc="100 nF 50 V X7R (filtro de REF: estabilidad del lazo y retardo de habilitación; Yageo CC0603KRX7R9BB104)",
               lcsc="C14663", usd=0.0035, pkg="0603", juntas=2, crit=2, red="REF – GND",
               por_que="Corto: REF a GND, nunca carga (P3). Abierto: sin filtro (lazo oscilante, latente).")
        lam = next(r["lam"] for r in st["rows"] if r.get("fam") == "mlcc")
        _fila(st, "C_REF", "Corto", "P3", lam, 0.49, 1.0, "REF a GND: el TL431 no conduce y C_F no carga", fam="mlcc")
        _fila(st, "C_REF", "Abierto", "L", lam, 0.22, 1.0, "sin filtro: el lazo de carga oscila cerca del umbral y no hay retardo", fam="mlcc")
        st["log"].append(("cref", "C_REF 100 nF en REF del TL431 (estabilidad y retardo de la habilitación)", "[lcsc24] simulacion_c1_B.py"))
        return
    _c_cref_1u(st, uF)

def c_divisor(st, R1, R2):
    """Divisor del umbral con otros valores (misma relación): más resistencia da más retardo con el mismo C_REF y más error por I_ref."""
    bom_get(st, "R_U1")["desc"] = f"{R1} kΩ 1 % (divisor del umbral, superior)".replace(".", ",")
    bom_get(st, "R_U2")["desc"] = f"{R2} kΩ 1 % (divisor del umbral, inferior)".replace(".", ",")
    st["log"].append(("divisor", f"Divisor del umbral 24,9/10,0 kΩ → {R1}/{R2} kΩ".replace(".", ","), "modelo"))

def _c_cref_1u(st, uF):
    """C_REF en paralelo con R_U2 (A3B.19): retarda la habilitación del TL431 (τ = (R_U1 ∥ R_U2)·C_REF) para que una línea que
    sube hasta la sobretensión pase por la ventana operativa sin cargar C_F antes de que actúe el bloqueo (el bloqueo de
    sobretensión, por el zener, no tiene ese retardo). Mismo tipo que C4 (Samsung CL10A105KB8NNNC, 1 µF 50 V): no agrega tipo."""
    _pieza(st, ref="C_REF", desc=f"{uF:g} µF 50 V X5R (retardo de habilitación del umbral; Samsung CL10A105KB8NNNC)".replace(".", ","),
           lcsc="C15849", usd=0.0067, pkg="0603", juntas=2, crit=2, red="REF – GND",
           por_que="Corto: REF a GND, nunca carga (P3). Abierto: sin retardo (latente).")
    lam = next(r["lam"] for r in st["rows"] if r.get("fam") == "mlcc")
    _fila(st, "C_REF", "Corto", "P3", lam, 0.49, 1.0, "REF a GND: el TL431 no conduce y C_F no carga", fam="mlcc")
    _fila(st, "C_REF", "Abierto", "L", lam, 0.22, 1.0, "sin retardo: vuelve el riesgo de carga parcial con una línea que sube lento", fam="mlcc")
    st["log"].append(("cref", f"C_REF {uF:g} µF en REF del TL431 (retardo de la habilitación)".replace(".", ","), "[lcsc24] [semco] simulacion_c1_B.py"))

def c_retardo_cb(st, R_kohm=220, nF=100):
    """C_CB en la base del cascodo Q_c y R_cb mayor (A3B.19): retarda la habilitación (τ = R_cb·C_CB) sin tocar el umbral de
    continua. Una línea que sube hasta la sobretensión cruza la ventana sin que Q_c conduzca; el bloqueo de sobretensión
    (Q_ov sobre la misma base) actúa sin retardo. C_CB es del mismo tipo que C5 (Yageo CC0603KRX7R9BB104): no agrega tipo."""
    r = bom_get(st, "R_cb"); r["desc"] = f"{R_kohm} kΩ (base del cascodo desde V_SEN; con C_CB, retardo de habilitación)"
    _pieza(st, ref="C_CB", desc=f"{nF} nF 50 V X7R (retardo de habilitación en la base del cascodo; Yageo CC0603KRX7R9BB104)",
           lcsc="C14663", usd=0.0035, pkg="0603", juntas=2, crit=2, red="N_CB – GND",
           por_que="Corto: base del cascodo a GND, nunca carga (P3). Abierto: sin retardo (latente).")
    lam = next(x["lam"] for x in st["rows"] if x.get("fam") == "mlcc")
    _fila(st, "C_CB", "Corto", "P3", lam, 0.49, 1.0, "base del cascodo a GND: Q_c no conduce y C_F no carga", fam="mlcc")
    _fila(st, "C_CB", "Abierto", "L", lam, 0.22, 1.0, "sin retardo: una línea que sube a la sobretensión en pocos ms carga C_F en la ventana", fam="mlcc")
    st["log"].append(("retardo_cb", f"C_CB {nF} nF en la base del cascodo y R_cb 100 → {R_kohm} kΩ (retardo de habilitación)",
                      "[lcsc24] simulacion_c1_B.py"))

def c_ptc_jk(st):
    """F1: Jinrui JK-mSMD030-60 (60 V, 0,30 A) en lugar de Bourns MF-MSMF030-2 (30 V): más barata y con 60 V [jk]."""
    f = bom_get(st, "F1")
    f.update(desc="PTC reajustable Jinrui JK-mSMD030-60: 60 V, I_hold 0,30 A, I_trip 0,60 A, R 0,25–3,8 Ω, I_max 40 A", lcsc="C2830263",
             usd=0.0298, usd_src="LCSC", pkg="1812")
    for r in st["rows"]:
        if r["ref"] == "F1 PTC" and r["p"]:
            r["nota"] = "misma tasa que la PTC de V3 (familia PTC); JK-mSMD030-60"
    st["riesgos_sin_cuantificar"] = [x for x in st["riesgos_sin_cuantificar"] if not x.startswith("F1 de 0,3 A y 30 V")]
    st["log"].append(("ptc_jk", "F1: Bourns MF-MSMF030-2 (30 V) → Jinrui JK-mSMD030-60 (60 V, 3,8 Ω máx.)", "[jk]"))

def c_sin_f1(st):
    """Sin F1: R_s (4,7 Ω, después de Q_in) es el único limitador de la corriente de carga y de falla."""
    bom_del(st, "F1"); rows_del(st, "F1 PTC")
    bom_get(st, "R_s")["red"] = "N_QD → V_CF"
    st["riesgos_sin_cuantificar"] = [x for x in st["riesgos_sin_cuantificar"] if not x.startswith("F1 de 0,3 A y 30 V")]
    st["riesgos_sin_cuantificar"].append("sin F1: con C_F en corto la línea entrega hasta U_SOB/R_s ≈ 4,7 A por R_s (≈ 100 W) hasta que R_s abre; "
                                         "no hay fusible que lo limite")
    st["log"].append(("sin_f1", "Sin F1 (R_s limita sola la carga y la falla)", "modelo"))

def c_cf_doble(st):
    """Dos C_F iguales en paralelo: C_e al doble, ESR a la mitad; cada uno abierto o en corto deja la placa sin la energía del peor caso."""
    c = bom_get(st, "C_F"); d = copy.deepcopy(c); d["ref"] = "C_Fb"; d["desc"] = c["desc"] + " (segundo, en paralelo)"; st["bom"].append(d)
    for r in list(st["rows"]):
        if r["ref"] == "C_F" and r["p"] and r["ef"] == "P3":
            n = dict(r); n.pop("_id", None); n["ref"] = "C_Fb"; n["nota"] = "segundo capacitor: con uno abierto la energía del peor caso no alcanza (conservador)"
            st["rows"].append(n)
    st["Ce_factor"] = 2.0; st["Rw"]["esr"] /= 2
    if st["mc"]["esr_extra"]:
        lo, hi = st["mc"]["esr_extra"]; st["mc"]["esr_extra"] = (lo / 2, hi / 2)
    st["log"].append(("cf_doble", "C_F: dos " + c["desc"].split(",")[0].replace("Electrolítico de aluminio ", "") + " en paralelo (940 µF)",
                      "[rvt]" if "RV" in c["desc"] else "[rst] [lcsc2]"))

def c_zov22(st):
    """Rango operativo para baterías de taladro de 12 y 18 V (A3B.20): D_ov BZT52C22 (20,8–23,3 V a 5 mA; misma hoja FOSAN
    [bzt]; LCSC C5353045, 0,0091 USD a 500 u, 25/12/2026) en lugar de la C20: U_SOB sube unos 2 V, sobre los 21,0 V de una
    batería de 18 V (5 celdas) recién cargada."""
    bom_get(st, "D_ov").update(desc="Zener FOSAN BZT52C22 (20,8–23,3 V a 5 mA), umbral de sobretensión", lcsc="C5353045", usd=0.0091)
    st["log"].append(("zov22", "D_ov BZT52C22 (U_SOB ≈ 22,4–25,6 V)", "[bzt] [lcsc_c22]"))

def c_rgs10(st):
    """Mando de gate de Q_in más fuerte (A3B.20): R_GS 10 kΩ en lugar de 3,3 kΩ (R_G sigue en 3,3 kΩ). Con 3,3/3,3 kΩ la gate
    recibe la mitad de (línea − ≈ 2 V): con 10 V de línea, ≈ 4 V, y en frío Q_in queda en zona lineal y no carga C_F en los
    300 ms (simulación, simulacion_c1_B.py). Con 10/3,3 kΩ recibe 10/13,3 = 0,75 de esa tensión: ≈ 6 V con 10 V y ≈ 17 V con
    25 V (V_GS ±20 V [pjm]). R_GS disipa ≈ 28 mW con 25 V sostenidos. 10 kΩ ya está en la placa: no agrega un tipo de pieza.
    Alternativa evaluada: R_G 1,5 kΩ (0,69 de la tensión; agrega un tipo y R_GS disipa 69 mW)."""
    bom_get(st, "R_GS").update(desc="10 kΩ (gate–source de Q_in)")
    st["log"].append(("rgs10", "R_GS 10 kΩ (mando de gate de Q_in con línea baja)", "[pjm] simulacion_c1_B.py"))

def c_rg15(st):
    """Alternativa evaluada (A3B.20): R_G 1,5 kΩ en lugar de 3,3 kΩ (0,69 de la tensión de mando; agrega un tipo de pieza)."""
    bom_get(st, "R_G").update(desc="1,5 kΩ (gate de Q_in al TL431)")
    st["log"].append(("rg15", "R_G 1,5 kΩ (mando de gate de Q_in con línea baja)", "[pjm] simulacion_c1_B.py"))

def c_umbral(st, R1, linea_min, txt):
    """Umbral de carga U_SUB: R_U1 = R1 (E96). linea_min: tensión de línea mínima que carga en el peor caso (simulación)."""
    r = bom_get(st, "R_U1"); r["desc"] = f"{R1} kΩ 1 % (divisor del umbral, superior)".replace(".", ",")
    if linea_min is None:            # sin simulación todavía: solo el divisor
        return
    st["V0_peor"] = linea_min - 2 * 0.69; st["V0_txt"] = txt
    st["mc"]["Vp"] = (linea_min, linea_min + 2.4)      # mismo ancho que 10,8–13,2 V, desde la línea mínima que carga
    st["log"].append(("umbral_" + str(R1), f"Umbral de carga: R_U1 {R1} kΩ (U_SUB fijo); línea mínima que carga {linea_min:.2f} V".replace(".", ","),
                      "consigna_B.py simulacion_c1_B.json"))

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
    E = RB["energia"]; V0, Ce, Vcut = E["V0_peor_V"], E["Ce_peor_uF"] * 1e-6 * st["Ce_factor"], E["V_corte_spec_V"]
    if st["V0_peor"] is not None:      # C1 (A3B.19): la línea mínima que carga es el umbral U_SUB del diseño, no 10,8 V
        V0 = st["V0_peor"]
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
                Rw_ohm=Rw, Rw=st["Rw"], esr=st["esr_txt"], Ce_peor_uF=Ce * 1e6, V0_peor_V=V0, V0_txt=st["V0_txt"], consumo_max_uA=round(Imax, 2), energia=en,
                juntas_p=jr["p"], cambios=st["log"], requisitos_que_no_cumple=st["requisitos_que_no_cumple"],
                riesgos_sin_cuantificar=st["riesgos_sin_cuantificar"])

def montecarlo(st, Imax):
    """Monte Carlo de energía de calculo_B.py (misma semilla y mismo orden de sorteos, de modo que con la
    configuración de V3 reproduce su resultado), con la R del lazo, la ESR y el consumo de la configuración.
    Pregunta que responde: dada una placa sin fallas que acciona dentro de la ventana, ¿qué fracción entrega
    menos de 2, 3, 3,7 o 5 A²·ms por las tolerancias de catálogo? No incluye fuga extra de C_F tras almacenamiento
    ni la probabilidad de salir de la ventana (eso es P2/P4), ni fallas de piezas (eso es P3)."""
    from scipy.stats import beta
    E0 = RB["energia"]; Vcut_spec = E0["V_corte_spec_V"]; CF = 470e-6 * st["Ce_factor"]
    typ = RB["consumo_uA"]["tipico_total"] - st["mc"]["typ_quita"] + st["mc"]["typ_suma"]
    rng = np.random.default_rng(11); N = 1_000_000
    Vp = rng.uniform(*st["mc"]["Vp"], N); V0 = Vp - 2 * rng.uniform(0.45, 0.65, N)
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
# A3B.19, rediseño por la consigna C1 (sin subir el costo por placa aceptada de N5). Los tres se apoyan en c_entrada_c1
# (Q_in de 60 V, R_s y F1 después de Q_in, sensado en la línea, bloqueo de sobretensión con cascodo e histéresis) y en el
# electrolítico KNSCHA RVT. El umbral de subtensión (R_U1) y la línea mínima de carga salen de simulacion_c1_B.py.
UMBRAL = {"N10": (21.5, None), "N6": (24.9, None), "N7": (35.7, None), "N8": (35.7, None), "N9": (35.7, None)}     # R_U1 (kΩ), línea mínima que carga (V, simulación)
def _c1_resumen(k):
    f = os.path.join(HERE, "simulacion_c1_B.json")
    if not os.path.exists(f):
        return None
    return json.load(open(f))["disenos"].get(k, {}).get("resumen")
def _umb(k):
    R1, lm = UMBRAL[k]
    r = _c1_resumen(k)
    if lm is None and r:             # línea mínima que carga completo: peor entre los 24 sorteos y las esquinas extremas
        z = json.load(open(os.path.join(HERE, "simulacion_c1_B.json")))["disenos"][k].get("zona", {})
        lm = max(r["U_op_max"], z.get("U_op_esquina") or 0)
    return lambda s: c_umbral(s, R1, lm, "línea mínima que carga en el peor caso, simulación (simulacion_c1_B.json)")
DIS += [
    ("N6", "rediseño C1 (A3B.19): N5 con entrada C1 (cascodo), sin F1 y dos electrolíticos RVT en paralelo; umbral de 24,9 kΩ",
     [lambda s: c_cf(s, "rvt"), c_llaves_bajo, c_ptc030, lambda s: c_entrada_c1(s, "cascodo"), c_sin_f1, c_cf_doble,
      lambda s: c_cref(s, 0.1), _umb("N6")]),
    ("N7", "rediseño C1 (A3B.19): N5 con entrada C1 (cascodo), PTC Jinrui de 60 V, un electrolítico RVT y umbral alto",
     [lambda s: c_cf(s, "rvt"), c_llaves_bajo, c_ptc030, lambda s: c_entrada_c1(s, "cascodo"), c_ptc_jk,
      lambda s: c_cref(s, 1.0), _umb("N7")]),
    ("N8", "rediseño C1 (A3B.19): N5 con entrada C1 (cascodo), sin F1, un electrolítico RVT y umbral alto",
     [lambda s: c_cf(s, "rvt"), c_llaves_bajo, c_ptc030, lambda s: c_entrada_c1(s, "cascodo"), c_sin_f1,
      lambda s: c_cref(s, 1.0), _umb("N8")]),
    ("N9", "rediseño C1 (A3B.19): N8 con D_eb BAV70 (sin el transitorio de V_EB inversa de Q_c en el encendido con sobretensión)",
     [lambda s: c_cf(s, "rvt"), c_llaves_bajo, c_ptc030, lambda s: c_entrada_c1(s, "cascodo"), c_sin_f1,
      lambda s: c_cref(s, 1.0), _umb("N9"), c_deb]),
    ("N10", "baterías de taladro de 12 y 18 V (A3B.20): N6 con umbral de 21,5 kΩ, R_GS 10 kΩ (opera desde ≈ 9,7 V) y D_ov BZT52C22 (bloquea sobre ≈ 22,7 V)",
     [lambda s: c_cf(s, "rvt"), c_llaves_bajo, c_ptc030, lambda s: c_entrada_c1(s, "cascodo"), c_sin_f1, c_cf_doble,
      lambda s: c_cref(s, 0.1), _umb("N10"), c_zov22, c_rgs10]),
]
OBJ = {"A": 1.0, "A′": 1.0, "B": 1.7, "C": 2.0, "D": 2.5}

ARCHIVO = {"V3": "V3", "A": "A", "A′": "Ap", "B": "B", "C": "C", "D": "D", "N2": "N2", "N5": "N5", "N6": "N6", "N7": "N7", "N8": "N8", "N9": "N9", "N10": "N10"}   # sufijo de archivo de cada diseño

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
    sob = "Q_ov" in r
    return dict(bloqueo=("sub y sobretensión" if sob else True) if "U_in" in r else False,
                proteccion=("F1 de 60 V" if "F1" in r else "sin F1 ni D3") if sob else ("F1" in r and "D3" in r),
                habilitacion="par" if {"Q5A", "Q5B"} <= r else ("simple" if "Q5" in r else "no"),
                llaves=("P alto + N bajo" if "Q4" in r else "N + N bajo") + (", dobles en paralelo" if "Q1b" in r else ""),
                cf=("híbrido ZK" if "EEHZK" in cf else "AEC-Q200 FK" if "FK" in cf else
                    ("2 × " if "C_Fb" in r else "") + ("electrolítico RVT" if "RV" in cf else "electrolítico general RST")),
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
    for k in ["A", "A′", "N2", "N5", "N6", "N7", "N8", "N9", "N10", "B", "C", "V3", "D"]:
        a_ = out[k]["arquitectura"]
        L.append(f"{k} & {a_['bloqueo'] if isinstance(a_['bloqueo'], str) else ('sí' if a_['bloqueo'] else 'no')}{' (Q\\_in doble)' if a_['q_in_doble'] else ''} & {a_['proteccion'] if isinstance(a_['proteccion'], str) else ('sí' if a_['proteccion'] else 'no')} & "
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
    # A3B.19: alternativas evaluadas para la consigna C1, con el mismo modelo (costo por aceptada y P1–P4) contra N5
    base6 = [lambda s: c_cf(s, "rvt"), c_llaves_bajo, c_ptc030, lambda s: c_entrada_c1(s, "cascodo")]
    ALT_C1 = [
        ("N5_rvt", "N5 con C_F RVT (sin otro cambio; no responde a C1)", [lambda s: c_cf(s, "gen"), c_llaves_bajo, c_ptc030, lambda s: c_cf(s, "rvt")]),
        ("N6_cref1u", "N6 con C_REF de 1 µF en lugar de 100 nF", base6 + [c_sin_f1, c_cf_doble, lambda s: c_cref(s, 1.0), _umb("N6")]),
        ("N6_ccb", "N6 con C_CB 100 nF en la base del cascodo y R_cb 470 kΩ (además de C_REF)",
         base6 + [c_sin_f1, c_cf_doble, lambda s: c_cref(s, 0.1), lambda s: c_retardo_cb(s, 470, 100), _umb("N6")]),
        ("N6_div2", "N6 con divisor 49,9/20,0 kΩ (más retardo con el mismo C_REF)",
         base6 + [c_sin_f1, c_cf_doble, lambda s: c_cref(s, 0.1), _umb("N6"), lambda s: c_divisor(s, 49.9, 20.0)]),
        ("N6_jk", "N6 con F1 Jinrui JK-mSMD030-60 (2 × RVT y PTC de 60 V)", base6 + [c_ptc_jk, c_cf_doble, lambda s: c_cref(s, 0.1), _umb("N6")]),
        ("N6_rst", "N6 con dos RST470 en lugar de dos RVT",
         [lambda s: c_cf(s, "gen"), c_llaves_bajo, c_ptc030, lambda s: c_entrada_c1(s, "cascodo"), c_sin_f1, c_cf_doble,
          lambda s: c_cref(s, 0.1), _umb("N6")]),
        ("N7_bourns", "N7 con la PTC Bourns MF-MSMF030-2 (30 V) después de Q_in", base6 + [lambda s: c_cref(s, 1.0), _umb("N7")]),
        ("N8_ruh", "N8 con R_UH 1 MΩ de N_QD a REF (histéresis de subtensión): quita el arranque parcial, pero descarga C_F ≈ 12 µA en la espera",
         base6 + [c_sin_f1, lambda s: c_cref(s, 1.0), _umb("N8"), lambda s: c_hist_uv(s, 1.0)]),
        ("N6_deb", "N6 con D_eb BAV70 (limita la V_EB inversa transitoria de Q_c)",
         base6 + [c_sin_f1, c_cf_doble, lambda s: c_cref(s, 0.1), _umb("N6"), c_deb]),
        ("N7_deb", "N7 con D_eb BAV70", base6 + [c_ptc_jk, lambda s: c_cref(s, 1.0), _umb("N7"), c_deb]),
        ("N7_qovnk", "N7 con el emisor de Q_ov y R_be en N_K (sin piezas nuevas)", base6 + [c_ptc_jk, lambda s: c_cref(s, 1.0), _umb("N7"), c_qov_nk]),
        ("N8_26V", "N8 con U_SOB ≈ 26 V (BZT52C24, C_F de 35 V, C_loc de 50 V): solo precio, sin simular", base6 + [c_sin_f1, lambda s: c_cref(s, 1.0), _umb("N8"), c_sob26]),
        ("N9_26V", "N9 con U_SOB ≈ 26 V (ídem): solo precio, sin simular", base6 + [c_sin_f1, lambda s: c_cref(s, 1.0), _umb("N9"), c_deb, c_sob26]),
        ("N8_pnp", "N8 con bloqueo por PNP sobre la gate (PUMD3) y R_G 2512 en lugar del cascodo",
         [lambda s: c_cf(s, "rvt"), c_llaves_bajo, c_ptc030, lambda s: c_entrada_c1(s, "pnp"), c_sin_f1, lambda s: c_cref(s, 1.0), _umb("N8")]),
        ("N10_221", "N10 con R_U1 22,1 kΩ y R_GS 3,3 kΩ (primera iteración: el peor sorteo carga completo recién con 10,05 V)",
         base6 + [c_sin_f1, c_cf_doble, lambda s: c_cref(s, 0.1), lambda s: c_umbral(s, 22.1, None, ""), c_zov22]),
        ("N10_rg15", "N10 con R_G 1,5 kΩ en lugar de R_GS 10 kΩ (mismo efecto en la simulación; agrega un tipo de pieza)",
         base6 + [c_sin_f1, c_cf_doble, lambda s: c_cref(s, 0.1), _umb("N10"), c_zov22, c_rg15]),
        ("N10_deb", "N10 con D_eb BAV70 (sin el transitorio de V_EB inversa de Q_c)",
         base6 + [c_sin_f1, c_cf_doble, lambda s: c_cref(s, 0.1), _umb("N10"), c_zov22, c_rgs10, c_deb]),
    ]
    n5 = out["N5"]; alt = {}
    for k, d, ch in ALT_C1:
        _, ev = disenar(ch)
        alt[k] = dict(desc=d, costo_aceptada=ev["costo_aceptada"], dC_pct=100 * (ev["costo_aceptada"] / n5["costo_aceptada"] - 1),
                      P=ev["P"], J=ev["esperado_usuario"], config_id=ev["placa"]["config_id"])
    out["_alternativas_c1"] = alt
    def _ca(x, n): return f"{x:.{n}f}".replace(".", ",")
    def _1en(p): return "1 en " + f"{1 / p:,.0f}".replace(",", ".")
    def _tc(t):
        for a_, b_ in (("_", r"\_"), ("%", r"\%"), ("µ", r"\textmu{}"), ("×", r"$\times$"), ("Ω", r"$\Omega$"), ("≈", r"$\approx$")):
            t = t.replace(a_, b_)
        return t
    L = [r"{\footnotesize\setlength{\tabcolsep}{3pt}\begin{tabular}{>{\raggedright}p{6.8cm}rrrrl}",
         r"\toprule Diseño o alternativa & Aceptada (USD) & vs N5 & P3 & $J$ (USD) & Config.\\\midrule"]
    for k in ("N5", "N6", "N7", "N8", "N9", "N10"):
        v = out[k]
        L.append(rf"\textbf{{{k}}}{' (anterior)' if k == 'N5' else ' (rediseño)'} & {_ca(v['costo_aceptada'], 4)} & "
                 rf"{_ca(100 * (v['costo_aceptada'] / n5['costo_aceptada'] - 1), 2)}~\% & {_1en(v['P']['P3'])} & {_ca(v['esperado_usuario'], 3)} & "
                 rf"\texttt{{{v['placa']['config_id']}}}\\")
    L.append(r"\midrule")
    for k, v in alt.items():
        L.append(rf"{_tc(v['desc'])} & {_ca(v['costo_aceptada'], 4)} & {_ca(v['dC_pct'], 2)}~\% & {_1en(v['P']['P3'])} & {_ca(v['J'], 3)} & "
                 rf"\texttt{{{v['config_id']}}}\\")
    L.append(r"\bottomrule\end{tabular}}")
    open(os.path.join(HERE, "tab_B_c1_alternativas.tex"), "w").write("\n".join(L) + "\n")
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
    orden = ["A", "A′", "N2", "N5", "N6", "N7", "N8", "N9", "N10", "B", "C", "V3", "D"]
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
    for k in ["A", "A′", "N2", "N5", "N6", "N7", "N8", "N9", "N10", "B", "C", "D"]:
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
    for k in ["A", "A′", "N2", "N5", "N6", "N7", "N8", "N9", "N10", "B", "C", "D"]:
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
