"""Variantes de C_F con electrolíticos de aluminio más grandes o en paralelo (pregunta del usuario, 24/12/2026).

Idea a verificar: la ESR de un electrolítico baja con la capacidad (tan δ casi fija), así que uno o varios electrolíticos
baratos podrían dar más energía que el híbrido de V3 por menos costo. Contra la idea: con 10,8 V el bloqueo de carga
limita la corriente de carga, así que un C_F más grande tarda más en cargar y el pulso de 300 ms puede no alcanzar.

Datos de cada pieza (hojas de KNSCHA bajadas de LCSC el 24/12/2026, precios de LCSC al tramo de 500–1000 u):
  RST470UF25V032 (C4747956): 470 µF 25 V, tan δ 0,16, fuga 0,01CV, Z(−25)/Z(20) ≤ 2, estante: fuga ≤ 200 % del límite
  189RV0032 (C7471894): 680 µF 25 V ø10 × 10,5, tan δ 0,18, fuga 170 µA, sin Z a 100 kHz, 2000 h; estante: fuga ≤ límite
  189RV0033 (C7471895): 680 µF 25 V ø10 × 10,5, baja impedancia: tan δ 0,14, Z 0,09 Ω a 100 kHz, 3000 h
  189RV0034 (C7471896): 1000 µF 25 V ø10 × 10,5, baja impedancia: tan δ 0,14, Z 0,06 Ω a 100 kHz, 2000 h;
                        Z(−25)/Z(20) ≤ 2; estante 1000 h a 105 °C: fuga ≤ límite inicial
Referencias: V3 (híbrido ZK) y C (Panasonic FK 470 µF).

Topología fija: la de V3 (bloqueo de carga, protección, par Q5, P-MOS alto + Q4); solo cambia C_F. Usa el simulador
de simulacion_B.py sin cambios: reemplaza la capacidad nominal de C_F y su ESR (mismo método que simulacion_B.esr_cf:
entre el valor a alta frecuencia y tan δ/(ωC) a 120 Hz, que sube hasta × 2 a −25 °C; sin dato a alta frecuencia se toma
la mitad del valor a 120 Hz). Con n piezas en paralelo: C × n, ESR / n.

Escenarios por variante: nominal a 12 V; 10,8 V típico; esquina de 10,8 V (umbral alto, C_F +20 %, PTC 15 Ω, diodos
altos, −20 y 35 °C) hasta el accionamiento; N_MC_CF sorteos del Monte Carlo de simulacion_B (el informe usa 10); pulso
mínimo a 10,8 V; fuga crítica de C_F. Escribe variantes_cf_B.json; registro de casos en variantes_cf_B_casos.jsonl
(permite retomar).

Modos:  (sin argumentos)  opciones de C_F con la PTC actual
        ptc               C_F × PTC F1 (Bourns MF-MSMF010/020/030) -> variantes_ptc_B.json
        sens              un factor por vez en la esquina de 10,8 V a 35 °C -> variantes_sens_B.json
        tablas            tab_B_cf.tex y tab_B_ptc.tex para el informe
Resultado: con la PTC actual (R_1max 15 Ω) la carga a 10,8 V en la esquina queda limitada y un C_F grande entrega menos;
con R_1max 3 Ω la capacidad compensa (ver informe, sección «Más capacidad en lugar de un capacitor de baja ESR»).
"""
import hashlib, json, math, os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import simulacion_B as S
import disenos_B as D

HERE = os.path.dirname(os.path.abspath(__file__))
CHK = os.path.join(HERE, "variantes_cf_B_casos.jsonl")
N_MC = int(os.environ.get("N_MC_CF", "16"))
W120 = 2 * math.pi * 120

# id: (descripción, lcsc, usd por pieza, n en paralelo, C por pieza, tan δ, Z alta frecuencia o None, fuga máx. por pieza µA,
#      estante, envase, AEC-Q200)
CF = {
    "ZK470":     ("Híbrido Panasonic EEHZK1E471P (V3)", "C_V3", 0.3854, 1, 470e-6, None, None, 117.5, "≤ límite", "ø10 × 10,2", True),
    "FK470":     ("Panasonic EEEFK1E471P (C)", "C248607", 0.1893, 1, 470e-6, 0.14, 0.08, 117.5, "≤ límite", "ø10 × 10,2", True),
    "RST470":    ("KNSCHA RST470UF25V032 (B)", "C4747956", 0.0443, 1, 470e-6, 0.16, None, 117.5, "≤ 200 % del límite", "ø8 × 10,5", False),
    "2xRST470":  ("2 × KNSCHA RST470UF25V032", "C4747956", 0.0443, 2, 470e-6, 0.16, None, 117.5, "≤ 200 % del límite", "2 × ø8 × 10,5", False),
    "RV32_680":  ("KNSCHA 189RV0032, 680 µF", "C7471894", 0.0895, 1, 680e-6, 0.18, None, 170.0, "≤ límite", "ø10 × 10,5", False),
    "RV33_680":  ("KNSCHA 189RV0033, 680 µF baja Z", "C7471895", 0.1391, 1, 680e-6, 0.14, 0.09, 170.0, "≤ límite", "ø10 × 10,5", False),
    "RV34_1000": ("KNSCHA 189RV0034, 1000 µF baja Z", "C7471896", 0.1704, 1, 1000e-6, 0.14, 0.06, 250.0, "≤ límite", "ø10 × 10,5", False),
    "2xRV32":    ("2 × KNSCHA 189RV0032, 1360 µF", "C7471894", 0.0895, 2, 680e-6, 0.18, None, 170.0, "≤ límite", "2 × ø10 × 10,5", False),
}
ORDEN = list(CF)

def esr(cf, T, u):
    """ESR total del banco (Ω) para la temperatura T y la fracción u del intervalo."""
    d, _, _, n, C, td, zhf = CF[cf][:7]
    if cf == "ZK470":
        return S.esr_cf("ZK", T, u)
    hi = td / (W120 * C) * (1 + max(0.0, (20 - T) / 45))
    lo = zhf if zhf is not None else td / (W120 * C) / 2
    return (lo + u * (hi - lo)) / n

ACTUAL = threading.local()
_esr0, _tipo0 = S.esr_cf, S.tipo_cf
def _tipo(bom):
    d = [c for c in bom if c["ref"] == "C_F"][0]["desc"]
    return d.split("[cf:")[1].split("]")[0] if "[cf:" in d else _tipo0(bom)
def _esr(t, T, u):
    return esr(t, T, u) if t in CF else _esr0(t, T, u)
S.tipo_cf = _tipo; S.esr_cf = _esr
# Opción de solver adicional (solo se usa si las cuatro de simulacion_B no convergen): gmin y rshunt mayores.
S.OPCIONES.append(".options tnom=25 method=gear reltol=1e-3 abstol=1e-8 vntol=1e-5 itl4=500 gmin=1e-9 rshunt=1e12")
# Si aun así no converge, se repite el caso con paso máximo de 50 µs en la fase de carga (en vez de 1 ms).
_armar = S.armar
def _armar_paso(L, subs, tran, meas, control=None):
    if getattr(ACTUAL, "paso_fino", False):
        tran = tran.replace(" 0 1m uic", " 0 50u uic")
    return _armar(L, subs, tran, meas, control)
S.armar = _armar_paso

def bom_de(cf, dis="V3"):
    b = json.loads(json.dumps(S.boms()[dis]))
    c = [x for x in b if x["ref"] == "C_F"][0]
    c["desc"] = c["desc"] + f" [cf:{cf}]"
    return b

def escala(p, cf):
    n, C = CF[cf][3], CF[cf][4]
    p["CF"] = p["CF"] * n * C / 470e-6
    return p

_LOCK = threading.Lock()
def _hecho():
    h = {}
    if os.path.exists(CHK):
        for ln in open(CHK, encoding="utf-8"):
            d = json.loads(ln)
            if not any("too small" in e.lower() or e == "timeout" for x in d["res"] for e in x.get("err", [])):
                h[d["clave"]] = d["res"]
    return h

def uno(clave, args):
    with _LOCK:
        h = _hecho()
    if clave in h:
        return h[clave]
    try:
        res = S.caso(args)
        if any("too small" in e.lower() for x in res for e in x.get("err", [])):
            ACTUAL.paso_fino = True
            try:
                res = S.caso(args)
                for x in res:
                    x["paso_fino"] = True
            finally:
                ACTUAL.paso_fino = False
    except Exception as e:
        res = [dict(err=[f"excepción: {e!r}"])]
    with _LOCK, open(CHK, "a", encoding="utf-8") as f:
        f.write(json.dumps(dict(clave=clave, res=res), ensure_ascii=False, default=float) + "\n")
    print(f"  {clave} {time.strftime('%H:%M:%S')}", flush=True)
    return res

def tareas(cf):
    b = bom_de(cf); h = int(hashlib.sha256("V3".encode()).hexdigest()[:6], 16); t = []
    p = escala(S.esquina("V3", "V30", 1, {}, nominal=True), cf)
    t.append((f"nominal|{cf}", (b, p, "normal", S.VARS)))
    p = escala(S.esquina("V3", "V30", 1, dict(Vp=10.8), nominal=True), cf)
    t.append((f"t10_8|{cf}", (b, p, "normal", S.VARS)))
    for i, T in enumerate((-20.0, 35.0)):           # mismas esquinas que simulacion_B (carga_10_8V, i = 0 y 1)
        ex = dict(Vp=10.8, Tp=0.300, tl=dict(vref=2.524, kvka=0.0027, ioff=5e-7, iref=6.5e-6), CF=470e-6 * 1.2, R_F1=15.0,
                  d=dict(D1=1.0, D6=1.0, D2=1.0))
        p = escala(S.esquina("V3", "V30", [h, 3000 + i], ex, T=T), cf)
        t.append((f"esq10_8|{cf}|{i}", (b, p, "normal", S.VARS)))
    for i in range(N_MC):                            # mismos sorteos que los primeros del Monte Carlo de V3
        p = escala(S.muestra(np.random.default_rng([h, 1000 + i]), "V3", "V30"), cf)
        t.append((f"mc|{cf}|{i}", (b, p, "normal", S.VARS)))
    return t

# ----------------------------------------------------------------- PTC de menor resistencia (F1)
# Hoja Bourns MF-MSMF (tabla de características a 23 °C): R_min y R_1max; precio LCSC por 1500 (verificado 25/12/2026).
PTC = {  # id: (modelo, LCSC, R_min Ω, R_1max Ω, I_hold A, I_trip A, V_max V, USD)
    "MSMF010": ("MF-MSMF010-2", "C12430", 0.70, 15.0, 0.10, 0.30, 60, 0.0383),
    "MSMF020": ("MF-MSMF020-2", "C35456", 0.40, 6.0, 0.20, 0.40, 30, 0.0414),
    "MSMF030": ("MF-MSMF030-2", "C12604", 0.30, 3.0, 0.30, 0.60, 30, 0.0483),
}
CF_PTC = ["ZK470", "RST470", "RV32_680", "2xRST470", "RV34_1000"]
N_MC_PTC = int(os.environ.get("N_MC_PTC", "5"))

def r_ptc(r, ptc):
    """Lleva un valor sorteado log-uniforme en [0,7; 15] Ω al mismo cuantil del rango de la otra PTC."""
    _, _, a, b, *_ = PTC[ptc]
    u = math.log(r / 0.7) / math.log(15.0 / 0.7)
    return a * (b / a) ** min(max(u, 0.0), 1.0)

def tareas_ptc(cf, ptc):
    b = bom_de(cf); h = int(hashlib.sha256("V3".encode()).hexdigest()[:6], 16); t = []
    _, _, rmin, rmax, *_ = PTC[ptc]
    if ptc != "MSMF010":                             # con MSMF010 son las esquinas esq10_8 ya corridas
        for i, T in enumerate((-20.0, 35.0)):
            ex = dict(Vp=10.8, Tp=0.300, tl=dict(vref=2.524, kvka=0.0027, ioff=5e-7, iref=6.5e-6), CF=470e-6 * 1.2, R_F1=rmax,
                      d=dict(D1=1.0, D6=1.0, D2=1.0))
            p = escala(S.esquina("V3", "V30", [h, 3000 + i], ex, T=T), cf)
            t.append((f"ptc|{ptc}|esq10_8|{cf}|{i}", (b, p, "normal", S.VARS)))
        for i in range(N_MC_PTC):
            p = escala(S.muestra(np.random.default_rng([h, 1000 + i]), "V3", "V30"), cf)
            p["R_F1"] = r_ptc(p["R_F1"], ptc)
            t.append((f"ptc|{ptc}|mc|{cf}|{i}", (b, p, "normal", S.VARS)))
    for i, T in enumerate((-20.0, 35.0)):           # 9,0 V con umbral mínimo y PTC en R_min: no debe cargar
        ex = dict(Vp=9.0, Tp=0.300, tl=dict(vref=2.466, kvka=0.0014, ioff=5e-7, iref=0.0), R_F1=rmin)
        p = escala(S.esquina("V3", "V30", [h, 2000 + i], ex, T=T), cf)
        t.append((f"ptc|{ptc}|no9|{cf}|{i}", (b, p, "solo_carga", S.VARS)))
    return t

def main_ptc():
    T = [t for ptc in PTC for cf in CF_PTC for t in tareas_ptc(cf, ptc)]
    with ThreadPoolExecutor(4) as ex:
        res = dict(zip([k for k, _ in T], ex.map(lambda kv: uno(*kv), T)))
    base = json.load(open(os.path.join(HERE, "variantes_cf_B.json")))["resultados"]
    R = {}
    for ptc in PTC:
        for cf in CF_PTC:
            def g(k, var="V50", campo="i2t"):
                return next((x.get(campo) for x in res.get(k, []) if x.get("var") == var), None)
            if ptc == "MSMF010":
                esq = [dict(vcf_fin=e["vcf_fin"], i2t_V50=e["i2t_V50"]) for e in base[cf]["esquina_10_8"]]
                mcmin = base[cf]["mc"]["i2t_min"]["V50"]
            else:
                esq = [dict(vcf_fin=g(f"ptc|{ptc}|esq10_8|{cf}|{i}", campo="vcf_fin"), i2t_V50=g(f"ptc|{ptc}|esq10_8|{cf}|{i}"))
                       for i in range(2)]
                mcmin = min((g(f"ptc|{ptc}|mc|{cf}|{i}") or 0) for i in range(N_MC_PTC))
            no9 = [dict(vcf_fin=g(f"ptc|{ptc}|no9|{cf}|{i}", campo="vcf_fin"), tpor=g(f"ptc|{ptc}|no9|{cf}|{i}", campo="tpor"))
                   for i in range(2)]
            err = sum(1 for k, v in res.items() if f"|{ptc}|" in k and k.endswith(tuple(f"|{cf}|{i}" for i in range(20)))
                      for x in v if x.get("err"))
            R[f"{ptc}|{cf}"] = dict(ptc=ptc, cf=cf, esquina_10_8=esq, mc_i2t_min_V50=mcmin, no_carga_9V=no9, errores=err,
                                    usd_CF_F1=base[cf]["usd_CF"] + PTC[ptc][7], **costo(cf, ptc))
            r = R[f"{ptc}|{cf}"]
            print(f"{ptc} {cf:10s} esq {[(e['vcf_fin'], e['i2t_V50']) for e in esq]} mcmin {mcmin} "
                  f"9V {[(n['vcf_fin'], n['tpor']) for n in no9]} err {err}", flush=True)
    json.dump(dict(ptc=PTC, cf=CF_PTC, n_mc=N_MC_PTC, resultados=R), open(os.path.join(HERE, "variantes_ptc_B.json"), "w"),
              indent=1, ensure_ascii=False, default=float)

def biseccion(f_ok, lo, hi, n, log=False):
    hist = []
    for _ in range(n):
        x = math.sqrt(lo * hi) if log else (lo + hi) / 2
        clave, args, ok = f_ok(x); r = uno(clave, args); bueno = ok(r)
        hist.append(dict(x=x, cumple=bueno)); lo, hi = (x, hi) if bueno else (lo, x)
    return dict(limite_cumple=lo, limite_no_cumple=hi, pasos=hist)

def pulso_minimo(cf):
    b = bom_de(cf)
    def f(x):
        p = escala(S.esquina("V3", "V30", 1, dict(Vp=10.8, Tp=x), nominal=True), cf)
        return f"pulso|{cf}|{x:.5f}", (b, p, "solo_carga", ["V30"]), (lambda r: (r[0].get("vcf_fin") or 0) >= 9.5)
    return biseccion(f, 0.600, 0.005, 8)

def fuga_critica(cf):
    b = bom_de(cf)
    def f(x):
        p = escala(S.esquina("V3", "V50", 1, dict(Ilk_CF=x * 1e-6, Vp=10.8), nominal=True), cf)
        return (f"fuga|{cf}|{x:.4f}", (b, p, "normal", ["V50"]),
                (lambda r: (S.i2t_de(r, "V50") or 0) >= 3.0 and r[0].get("tact") is not None))
    return biseccion(f, 1.0, 400.0, 8, log=True)

CAMBIOS_TOPOLOGIA = {"V3": [], "N2": [D.c_llaves_bajo]}   # cambios de cada diseño salvo el de C_F

def costo(cf, ptc=None, dis="V3"):
    """Costo por placa aceptada y P1–P4 con la topología de dis y este C_F (modelo de disenos_B.py); ptc: cambia F1."""
    st = D.base()
    for f in CAMBIOS_TOPOLOGIA[dis]:
        f(st)
    if ptc:
        m, lc, *_, usd = PTC[ptc]
        D.bom_get(st, "F1").update(desc=f"PTC Bourns {m}", lcsc=lc, usd=usd, usd_src="LCSC 25/12/2026", pkg="1812")
    if cf != "ZK470":
        D.c_cf(st, "fk" if cf == "FK470" else "gen")
        d, lc, usd, n, C = CF[cf][:5]
        c = D.bom_get(st, "C_F"); c.update(desc=d, lcsc=lc, usd=usd, cant=n)
        if n > 1:        # dos en paralelo: un abierto ya no deja sin energía (queda la mitad); los cortos se duplican
            for r in st["rows"]:
                if r["ref"] == "C_F" and r["p"]:
                    if r["modo"] == "Abierto":
                        r["p"] = 0.0
                    elif r["modo"] == "Corto":
                        r["p"] *= 2
                    else:
                        r["p"] *= 2
            c["crit"] = 0
    ev = D.evaluar(st)
    return dict(costo_aceptada=ev["costo_aceptada"], J=ev["esperado_usuario"], P=ev["P"])

def main(cfs):
    T = [t for cf in cfs for t in tareas(cf)]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda kv: uno(*kv), T))
        bis = dict(zip(cfs, ex.map(lambda cf: dict(pulso_minimo=pulso_minimo(cf), fuga_critica=fuga_critica(cf)), cfs)))
    R = {}
    for cf in cfs:
        res = {k: uno(k, a) for k, a in tareas(cf)}
        def g(k, var, campo):
            return next((x.get(campo) for x in res[k] if x.get("var") == var), None)
        mc = [x for k in res if k.startswith("mc|") for x in res[k]]
        err = sum(1 for k in res for x in res[k] if x.get("err"))
        d, lc, usd, n, C, td, zhf, lk, est, pkg, aec = CF[cf]
        R[cf] = dict(desc=d, lcsc=lc, usd_pieza=usd, n=n, C_uF=n * C * 1e6, usd_CF=usd * n, fuga_max_uA=lk * n, estante=est,
                     envase=pkg, aec_q200=aec,
                     esr_20C_ohm=round(esr(cf, 20, 1.0), 3), esr_m20C_ohm=round(esr(cf, -20, 1.0), 3),
                     nominal=dict(vcf_fin=g(f"nominal|{cf}", "V50", "vcf_fin"), i2t_V50=g(f"nominal|{cf}", "V50", "i2t"),
                                  i_carga_pk=g(f"nominal|{cf}", "V50", "i_carga_pk")),
                     tipico_10_8=dict(vcf_fin=g(f"t10_8|{cf}", "V50", "vcf_fin"), i2t_V50=g(f"t10_8|{cf}", "V50", "i2t")),
                     esquina_10_8=[dict(T=res[f"esq10_8|{cf}|{i}"][0].get("T"), vcf_fin=g(f"esq10_8|{cf}|{i}", "V50", "vcf_fin"),
                                        i2t_V50=g(f"esq10_8|{cf}|{i}", "V50", "i2t"), tact_V50=g(f"esq10_8|{cf}|{i}", "V50", "tact"))
                                   for i in range(2)],
                     mc=dict(n=len(mc), en_ventana=sum(1 for x in mc if x.get("tact") is not None and
                                                       abs(x["tact"] - (30 if x["var"] == "V30" else 50)) <= 5),
                             i2t_min={v: min((x.get("i2t") or 0) for x in mc if x.get("var") == v) for v in S.VARS},
                             i2t_mediana={v: float(np.median([(x.get("i2t") or 0) for x in mc if x.get("var") == v])) for v in S.VARS},
                             i_carga_pk_max=max((x.get("i_carga_pk") or 0) for x in mc)),
                     errores=err, biseccion=bis[cf], **costo(cf))
    out = dict(datos=CF, resultados=R, n_mc=N_MC,
               nota="topología de V3; solo cambia C_F. Monte Carlo con los primeros sorteos de V3 de simulacion_B.py.")
    json.dump(out, open(os.path.join(HERE, "variantes_cf_B.json"), "w"), indent=1, ensure_ascii=False, default=float)
    for cf in cfs:
        r = R[cf]
        print(f"{cf:10s} {r['usd_CF']:.3f} C={r['C_uF']:.0f} J={r['J']:.3f} nom {r['nominal']['i2t_V50']} "
              f"t10.8 {r['tipico_10_8']} esq {[(e['vcf_fin'], e['i2t_V50']) for e in r['esquina_10_8']]} "
              f"mc {r['mc']['en_ventana']}/{r['mc']['n']} min {r['mc']['i2t_min']} pulso {r['biseccion']['pulso_minimo']['limite_cumple']:.3f} "
              f"fuga {r['biseccion']['fuga_critica']['limite_cumple']:.1f} err {r['errores']}")

# ----------------------------------------------------------------- C_F × PTC sobre otro diseño (N2, adoptado)
CF_DIS = ["RST470", "RV32_680", "2xRST470", "RV34_1000"]
PTC_DIS = ["MSMF010", "MSMF030"]

def tareas_dis(dis, cf, ptc):
    b = bom_de(cf, dis); h = int(hashlib.sha256(dis.encode()).hexdigest()[:6], 16); t = []
    _, _, rmin, rmax, *_ = PTC[ptc]
    for i, T in enumerate((-20.0, 35.0)):           # esquinas de 10,8 V de simulacion_B (mismas semillas del diseño)
        ex = dict(Vp=10.8, Tp=0.300, tl=dict(vref=2.524, kvka=0.0027, ioff=5e-7, iref=6.5e-6), CF=470e-6 * 1.2, R_F1=rmax,
                  d=dict(D1=1.0, D6=1.0, D2=1.0))
        p = escala(S.esquina(dis, "V30", [h, 3000 + i], ex, T=T), cf)
        t.append((f"{dis}|{ptc}|esq10_8|{cf}|{i}", (b, p, "normal", S.VARS)))
    for i in range(N_MC_PTC):                        # primeros sorteos del Monte Carlo del diseño
        p = escala(S.muestra(np.random.default_rng([h, 1000 + i]), dis, "V30"), cf)
        p["R_F1"] = r_ptc(p["R_F1"], ptc)
        t.append((f"{dis}|{ptc}|mc|{cf}|{i}", (b, p, "normal", S.VARS)))
    for i, T in enumerate((-20.0, 35.0)):           # 9,0 V con umbral mínimo y PTC en R_min: no debe cargar
        ex = dict(Vp=9.0, Tp=0.300, tl=dict(vref=2.466, kvka=0.0014, ioff=5e-7, iref=0.0), R_F1=rmin)
        p = escala(S.esquina(dis, "V30", [h, 2000 + i], ex, T=T), cf)
        t.append((f"{dis}|{ptc}|no9|{cf}|{i}", (b, p, "solo_carga", S.VARS)))
    return t

def main_dis(dis):
    T = [t for ptc in PTC_DIS for cf in CF_DIS for t in tareas_dis(dis, cf, ptc)]
    with ThreadPoolExecutor(4) as ex:
        res = dict(zip([k for k, _ in T], ex.map(lambda kv: uno(*kv), T)))
    R = {}
    for ptc in PTC_DIS:
        for cf in CF_DIS:
            pre = f"{dis}|{ptc}|"
            def g(k, var="V50", campo="i2t"):
                return next((x.get(campo) for x in res.get(pre + k, []) if x.get("var") == var), None)
            esq = [dict(T=(-20.0, 35.0)[i], vcf_fin=g(f"esq10_8|{cf}|{i}", campo="vcf_fin"), i2t_V50=g(f"esq10_8|{cf}|{i}"),
                        tact_V50=g(f"esq10_8|{cf}|{i}", campo="tact")) for i in range(2)]
            mc = [x for i in range(N_MC_PTC) for x in res[pre + f"mc|{cf}|{i}"]]
            no9 = [g(f"no9|{cf}|{i}", campo="vcf_fin") for i in range(2)]
            err = sum(1 for k, v in res.items() if k.startswith(pre) and f"|{cf}|" in k for x in v if x.get("err"))
            R[f"{ptc}|{cf}"] = dict(ptc=ptc, cf=cf, esquina_10_8=esq,
                                    mc=dict(n=len(mc), i2t_min_V50=min((x.get("i2t") or 0) for x in mc if x["var"] == "V50"),
                                            en_ventana=sum(1 for x in mc if x.get("tact") is not None and
                                                           abs(x["tact"] - (30 if x["var"] == "V30" else 50)) <= 5)),
                                    no_carga_9V_vcf=no9, errores=err, usd_CF_F1=CF[cf][2] * CF[cf][3] + PTC[ptc][7],
                                    **costo(cf, ptc, dis))
            r = R[f"{ptc}|{cf}"]
            print(f"{dis} {ptc} {cf:10s} esq {[(e['vcf_fin'], e['i2t_V50']) for e in esq]} mc {r['mc']} 9V {no9} "
                  f"J {r['J']:.3f} err {err}", flush=True)
    json.dump(dict(diseno=dis, ptc=PTC_DIS, cf=CF_DIS, n_mc=N_MC_PTC, resultados=R),
              open(os.path.join(HERE, f"variantes_ptc_{dis}.json"), "w"), indent=1, ensure_ascii=False, default=float)

# ----------------------------------------------------------------- sensibilidad de la esquina de 10,8 V (35 °C)
def main_sens():
    """Un factor por vez sobre la esquina esq10_8 i = 1 (35 °C), solo la carga: ¿qué limita V_CF con C grande?"""
    h = int(hashlib.sha256("V3".encode()).hexdigest()[:6], 16)
    base = dict(Vp=10.8, Tp=0.300, tl=dict(vref=2.524, kvka=0.0027, ioff=5e-7, iref=6.5e-6), CF=470e-6 * 1.2, R_F1=15.0,
                d=dict(D1=1.0, D6=1.0, D2=1.0))
    mods = [("esquina", {}), ("vref 2,510 V", dict(tl=dict(base["tl"], vref=2.510))), ("vref 2,495 V (típ.)", dict(tl=dict(base["tl"], vref=2.495))),
            ("F1 0,7 Ω", dict(R_F1=0.7)), ("diodos típicos", dict(d=dict(D1=0.0, D6=0.0, D2=0.0)))]
    T = []
    for cf in ("ZK470", "RV34_1000"):
        for nom, m in mods:
            ex = dict(base); ex.update(m)
            p = escala(S.esquina("V3", "V30", [h, 3001], ex, T=35.0), cf)
            T.append((f"sens|{cf}|{nom}", (bom_de(cf), p, "solo_carga", ["V50"])))
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda kv: uno(*kv), T))
    R = {k: dict(vcf_fin=r[0].get("vcf_fin"), i_carga_pk=r[0].get("i_carga_pk"), tpor=r[0].get("tpor"), err=r[0].get("err"))
         for (k, _), r in zip(T, res)}
    for k, v in R.items():
        print(k, v, flush=True)
    json.dump(R, open(os.path.join(HERE, "variantes_sens_B.json"), "w"), indent=1, ensure_ascii=False, default=float)

# ----------------------------------------------------------------- tablas del informe
def _f(x, d=2):
    return "—" if x is None else f"{x:.{d}f}".replace(".", ",")

def tablas():
    A = json.load(open(os.path.join(HERE, "variantes_cf_B.json")))["resultados"]
    B = json.load(open(os.path.join(HERE, "variantes_ptc_B.json")))["resultados"]
    o = [r"\begin{tabular}{@{}llrrrrrrrrr@{}}",
         r"\toprule $C_F$ & LCSC & USD & $C$ & ESR 20/−20~°C & \multicolumn{4}{c}{\Itt{} V50 (\Asms)} & Pulso & Fuga\\",
         r"\cmidrule(lr){6-9} & & & (µF) & (Ω) & 12~V & 10,8~V & esquina ($V_{CF}$) & MC mín. & mín. (ms) & crít./cat. (µA)\\\midrule"]
    for cf, r in A.items():
        e = min(r["esquina_10_8"], key=lambda x: x["i2t_V50"])
        b = r["biseccion"]
        o.append(f"{r['desc'].replace(' (V3)', '').replace(' (C)', '').replace(' (B)', '')} & {r['lcsc'] if r['lcsc'] != 'C_V3' else 'C242138'} & "
                 f"{_f(r['usd_CF'], 3)} & {r['C_uF']:.0f} & {('híbrido' if cf == 'ZK470' else _f(r['esr_20C_ohm']) + '/' + _f(r['esr_m20C_ohm']))} & "
                 f"{_f(r['nominal']['i2t_V50'], 1)} & {_f(r['tipico_10_8']['i2t_V50'], 1)} & {_f(e['i2t_V50'], 1)} ({_f(e['vcf_fin'], 1)}~V) & "
                 f"{_f(r['mc']['i2t_min']['V50'], 1)} & {b['pulso_minimo']['limite_cumple'] * 1e3:.0f} & "
                 f"{b['fuga_critica']['limite_cumple']:.0f}/{r['fuga_max_uA']:.0f}\\\\")
    o += [r"\bottomrule", r"\end{tabular}"]
    open(os.path.join(HERE, "tab_B_cf.tex"), "w").write("\n".join(o) + "\n")
    o = [r"\begin{tabular}{@{}llrrrrrrr@{}}",
         r"\toprule $C_F$ & F1 ($R_{1max}$) & $C_F$ + F1 & Aceptada & $J$ & \multicolumn{2}{c}{Esquina 10,8~V (peor)} & MC mín. & 9,0~V\\",
         r"\cmidrule(lr){6-7} & & (USD) & (USD) & (USD) & $V_{CF}$ (V) & \Itt{} V50 (\Asms) & (\Asms) & $V_{CF}$ máx. (mV)\\\midrule"]
    for cf in CF_PTC:
        for ptc in PTC:
            r = B[f"{ptc}|{cf}"]
            e = min(r["esquina_10_8"], key=lambda x: x["i2t_V50"])
            o.append(f"{CF[cf][0].replace(' (V3)', '').replace(' (B)', '') if ptc == 'MSMF010' else ''} & {PTC[ptc][0]} ({_f(PTC[ptc][3], 0)}~Ω) & "
                     f"{_f(r['usd_CF_F1'], 3)} & {_f(r['costo_aceptada'])} & {_f(r['J'])} & {_f(e['vcf_fin'])} & {_f(e['i2t_V50'], 1)} & "
                     f"{_f(r['mc_i2t_min_V50'], 1)} & {_f(max(n['vcf_fin'] for n in r['no_carga_9V']) * 1e3, 1)}\\\\")
        o.append(r"\addlinespace" if cf != CF_PTC[-1] else "")
    o += [r"\bottomrule", r"\end{tabular}"]
    open(os.path.join(HERE, "tab_B_ptc.tex"), "w").write("\n".join(o).replace("\n\n", "\n") + "\n")
    f = os.path.join(HERE, "variantes_ptc_N2.json")
    if os.path.exists(f):
        N = json.load(open(f))["resultados"]
        o = [r"\begin{tabular}{@{}llrrrrrrrr@{}}",
             r"\toprule $C_F$ & F1 ($R_{1max}$) & $C_F$ + F1 & Aceptada & $J$ & \multicolumn{2}{c}{Esquina 10,8~V (peor)} & \multicolumn{2}{c}{MC (5 sorteos)} & 9,0~V\\",
             r"\cmidrule(lr){6-7}\cmidrule(lr){8-9} & & (USD) & (USD) & (USD) & $V_{CF}$ (V) & \Itt{} V50 (\Asms) & ventana & \Itt{} mín. (\Asms) & $V_{CF}$ máx. (mV)\\\midrule"]
        for cf in CF_DIS:
            for ptc in PTC_DIS:
                r = N[f"{ptc}|{cf}"]
                e = min(r["esquina_10_8"], key=lambda x: x["i2t_V50"] or 0)
                o.append(f"{CF[cf][0].replace(' (B)', '') if ptc == PTC_DIS[0] else ''} & {PTC[ptc][0]} ({_f(PTC[ptc][3], 0)}~Ω) & "
                         f"{_f(r['usd_CF_F1'], 3)} & {_f(r['costo_aceptada'])} & {_f(r['J'])} & {_f(e['vcf_fin'])} & {_f(e['i2t_V50'], 1)} & "
                         f"{r['mc']['en_ventana']}/{r['mc']['n']} & {_f(r['mc']['i2t_min_V50'], 1)} & {_f(max(r['no_carga_9V_vcf']) * 1e3, 1)}\\\\")
            if cf != CF_DIS[-1]:
                o.append(r"\addlinespace")
        o += [r"\bottomrule", r"\end{tabular}"]
        open(os.path.join(HERE, "tab_B_ptc_N2.tex"), "w").write("\n".join(o) + "\n")

if __name__ == "__main__":
    if sys.argv[1:] == ["ptc"]:
        main_ptc()
    elif len(sys.argv) == 3 and sys.argv[1] == "dis":
        main_dis(sys.argv[2])
    elif sys.argv[1:] == ["sens"]:
        main_sens()
    elif sys.argv[1:] == ["tablas"]:
        tablas()
    else:
        main(sys.argv[1:] or ORDEN)
