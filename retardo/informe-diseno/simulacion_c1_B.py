"""Simulación de la consigna C1 (tensión de entrada de 0 a 40 V) para los diseños del rediseño A3B.19 (N6–N9) y N10 (A3B.20, baterías de taladro).

Usa la misma red que simulacion_B.py (placa completa, construida desde la lista de materiales de disenos_B.py, con los
modelos ajustados a las hojas de datos) y cambia solo la fuente de línea. Escenarios:

1. barrido sostenido (C1.1 se juzga en régimen permanente: valor 2 ms antes del final; el máximo transitorio se informa aparte): escalón de 0 a V (1 ms) y 1,0 s sostenido, V = 0, 2, …, 40 V, las dos polaridades, C_F descargado,
   en tres sorteos (típico, frío −20 °C y caliente +35 °C con piezas en esquina). Se miden los máximos de cada pieza contra
   su máximo absoluto (o recomendado) de hoja: V_KA del TL431, V_CE de Q_c y Q_ov, V_EB inversa de Q_c, V_DS y V_GS de Q_in,
   V de C_F y C_loc, V_IN de U2, y la potencia y la energía de Q_in (contra su curva de potencia de pulso único).
2. rampa lenta: 0 → 40 V en 20 s y 40 → 0 V en 20 s (C_F descargado al inicio): V_CF máxima y estado al final.
3. umbrales: por bisección sobre la tensión de un escalón sostenido 0,3 s, en N_MC sorteos de Monte Carlo (tolerancias y
   temperatura de −20 a +35 °C, como simulacion_B.py): U_bloq (la mayor tensión que no carga nada: V_CF máx. < 1 V) y U_op
   (la menor que carga completo: V_CF a 0,3 s ≥ V_línea − 2,0 V) para la subtensión; U_SOB_op (la mayor que carga completo) y
   U_SOB_bloq (la menor que no carga nada) para la sobretensión.
4. tiempo de subida: rampa lineal de 0 a 25 V y de 0 a 40 V en 1, 3, 5, 10, 20 y 50 ms (sorteo típico): V_CF máxima antes de
   que actúe el bloqueo por sobretensión (C_REF retarda la habilitación del TL431).
5. zona de umbral: rejilla de líneas (paso 20 mV arriba, 50 mV abajo) con el pulso de 300 ms de la aplicación, en las esquinas
   de umbral alto (V_ref 2,524 V, I_ref 6,5 µA, diodos máximos, C_F +20 %, −20 y 35 °C) y bajo (V_ref 2,466 V, I_ref 0, diodos
   mínimos, C_F −20 %): U_op en esquina (desde donde todo carga completo), U_bloq en esquina y líneas con carga parcial y
   arranque de U4 (accionamiento con poca energía). También N8 con R_UH 1 MΩ (alternativa evaluada).
Salida: simulacion_c1_B.json. Registro de casos: simulacion_c1_B_casos.jsonl (permite retomar).
"""
import json, math, os, sys, time, hashlib
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import simulacion_B as S

DIS_C1 = ["N6", "N7", "N8", "N9", "N10"]
N_MC = int(os.environ.get("N_MC_C1", "24"))
TR_MS = (1, 3, 5, 10, 20, 50)   # escenario 4: escalones de 0 a 25 y 40 V con esos tiempos de subida (rampa lineal)
CHK = os.path.join(HERE, "simulacion_c1_B_casos.jsonl")

# máximos de hoja contra los que se compara (fuente en el informe, tabla de la consigna C1)
LIMITES = {"VKA_TL431": (36.0, "recomendado (SLVS543S tabla 6.4); máx. absoluto 37 V (tabla 6.1)"),
           "VCE_Qc": (65.0, "V_CEO BC846B"), "VCE_Qov": (65.0, "V_CEO BC846B"), "VEB_Qc": (5.0, "V_EBO 6 V (BV_EBO ≥ 5 V) BC846B"),
           "VDS_Qin": (60.0, "V_DS PJM2309PSA"), "VGS_Qin": (20.0, "V_GS ±20 V PJM2309PSA"),
           "V_CF": (25.0, "tensión nominal KNSCHA RVT 25 V"), "V_LOC": (25.0, "C_loc 25 V; U2 HT7533: 30 V"),
           "VR_D6": (70.0, "V_R BAV70"), "V_F1": (60.0, "V_max JK-mSMD030-60 (N7)")}

_B = {}
def red(dis):
    if not _B:
        _B.update(S.boms())
        import disenos_B as DB          # alternativa evaluada en el escenario 5: N8 con histéresis de subtensión R_UH 1 MΩ
        st, _ = DB.disenar([k for k in DB.DIS if k[0] == "N8"][0][2] + [lambda s: DB.c_hist_uv(s, 1.0)])
        _B["N8_RUH"] = [dict(c, cant=c.get("cant", 1)) for c in st["bom"]]
        for RM in (4.7, 10.0):          # valores más altos (menos fuga sobre C_F)
            st, _ = DB.disenar([k for k in DB.DIS if k[0] == "N8"][0][2] + [lambda s, R=RM: DB.c_hist_uv(s, R)])
            _B[f"N8_RUH{RM:g}"] = [dict(c, cant=c.get("cant", 1)) for c in st["bom"]]
    return _B[dis]

# escenario 5 (A3B.19): zona de umbral en las esquinas extremas, con el pulso de 300 ms de la aplicación
ESQ_ALTA = dict(tl=dict(vref=2.524, kvka=0.0027, ioff=5e-7, iref=6.5e-6), CF=470e-6 * 1.2, R_F1=15.0, d=dict(D1=1.0, D6=1.0, D2=1.0))
ESQ_BAJA = dict(tl=dict(vref=2.466, kvka=0.0014, ioff=5e-7, iref=0.0), CF=470e-6 * 0.8, R_F1=0.7, d=dict(D1=0.0, D6=0.0, D2=0.0))
def pulso(V, tp=0.3):
    return f"0 0 1m {V:.4f} {tp:.4f} {V:.4f} {tp + 1e-3:.4f} 0"
def p_esq(dis, cual, T):
    base = "N8" if dis.startswith("N8_RUH") else dis
    p = S.esquina(base, "V30", [77, 1 if cual == "alta" else 2], dict(ESQ_ALTA if cual == "alta" else ESQ_BAJA, Tp=0.3), T=T)
    p["dis"] = base
    return p

def linea(L, pwl):
    """Reemplaza la fuente de línea de la fase 1 por un PWL dado y fija la línea cerrada."""
    out = []
    for ln in L:
        if ln.startswith("Vline "):
            out.append(f"Vline lsrc IN_B PWL({pwl})")
        elif ln.startswith("Sline ") or ln.startswith("Vcline "):
            continue
        else:
            out.append(ln)
    if not any(x.startswith("Rline ") for x in out):
        out.append("Rline lsrc IN_A 1m")
    return out

def medir(bom, p, pwl, tstop, paso="1m"):
    p = dict(p); p["linea_abierta"] = 0; p["Tp"] = tstop
    L, subs, _ = S.netlist(bom, p, "normal", fase=1)
    L = linea(L, pwl)
    refs = {c["ref"]: S.red_de(c) for c in bom}
    nq = S.nn(refs["R_s"]["1"])                 # nodo entre Q_in (o F1) y R_s
    rs = 4.7
    nd = S.nn(refs["Q_in"]["D"])
    L += [f"Bpq pq 0 V = (V(V_R)-V({nd}))*(V({nq})-V(V_CF))/{rs}",
          f"Bvka vka 0 V = V(N_K)", "Bveb veb 0 V = V(N_K)-V(N_CB)", "Bvceqc vceqc 0 V = V(G_Q)-V(N_K)", "Bvceov vceov 0 V = V(N_CB)",
          f"Bvds vds 0 V = V(V_R)-V({nd})", "Bvgs vgs 0 V = V(V_R)-V(G_IN)", "Bvd6 vd6 0 V = V(V_SEN)-min(V(IN_A),V(IN_B))",
          f"Birs irs 0 V = (V({nq})-V(V_CF))/{rs}"]
    if "F1" in refs:
        L.append(f"Bvf1 vf1 0 V = V({S.nn(refs['F1']['1'])})-V({S.nn(refs['F1']['2'])})")
    ms = ["meas tran vcf_max MAX v(V_CF)", f"meas tran vcf_fin FIND v(V_CF) AT={tstop - 1e-3:.4f}", "meas tran vloc_max MAX v(V_LOC)",
          "meas tran vka_max MAX v(vka)", "meas tran veb_max MAX v(veb)", "meas tran vceqc_max MAX v(vceqc)", "meas tran vceov_max MAX v(vceov)",
          "meas tran vds_max MAX v(vds)", "meas tran vgs_max MAX v(vgs)", "meas tran vgs_min MIN v(vgs)", "meas tran vd6_max MAX v(vd6)",
          "meas tran pq_max MAX v(pq)", "meas tran eq INTEG v(pq)", "meas tran irs_max MAX v(irs)",
          f"meas tran tpor WHEN v(VDD)={p['u4']['vpor']:.3f} RISE=1"]
    if "F1" in refs:
        ms.append("meas tran vf1_max MAX v(vf1)")
    # régimen permanente (C1.1): valores al final del escalón
    tf = f"{tstop - 2e-3:.4f}"
    ms += [f"meas tran {a}_fin FIND v({a}) AT={tf}" for a in ("vka", "veb", "vceqc", "vceov", "vds", "vgs", "vd6")]
    if "F1" in refs:
        ms.append(f"meas tran vf1_fin FIND v(vf1) AT={tf}")
    # tiempo con V_EB inversa de Q_c sobre 5 V (transitorio de encendido)
    L += ["Bpe pe 0 V = 1/(1+exp(-(V(veb)-5)/0.02))"]
    ms.append("meas tran t_veb5 INTEG v(pe)")
    # tiempo con potencia de Q_in > 1 W (para comparar con la curva de pulso único)
    L += ["Bp1 p1 0 V = 1/(1+exp(-(V(pq)-1)/0.02))"]     # suave: un escalón (?:) traba el paso de tiempo
    ms.append("meas tran t_p1 INTEG v(p1)")
    txt = S.armar(L, subs, f".tran 50u {tstop:.4f} 0 {paso} uic", [], ["run"] + ms)
    m, _, e = S.correr(txt, timeout=90)
    m["err"] = e[:2]
    return m

def escalon(V, pol, t=1.0):
    V = V * pol
    return f"0 0 1m {V:.4f} {t:.4f} {V:.4f}"

def _clave(*a):
    return "|".join(str(x) for x in a)

def cargar_registro():
    h = {}
    if os.path.exists(CHK):
        for ln in open(CHK, encoding="utf-8"):
            d = json.loads(ln); h[d["clave"]] = d["res"]
    return h

def p_de(dis, i):
    """Sorteo i del Monte Carlo de umbrales (0: típico; 1: frío, piezas en esquina baja; 2: caliente, esquina alta)."""
    h = int(hashlib.sha256(("c1" + dis).encode()).hexdigest()[:6], 16)
    if i == 0:
        return S.esquina(dis, "V30", 1, {}, nominal=True)
    return S.muestra(np.random.default_rng([h, i]), dis, "V30")

def esquinas_barrido(dis):
    """Tres juegos para el barrido sostenido: típico, frío con V_ref y zener bajos, caliente con V_ref y zener altos."""
    t = S.esquina(dis, "V30", 1, {}, nominal=True)
    f = S.esquina(dis, "V30", 1, {}, nominal=True, T=-20.0)
    f["tl"] = dict(f["tl"], vref=2.466); f["zov"] = dict(f["zov"], bv=18.8, nbv=8.0)
    c = S.esquina(dis, "V30", 1, {}, nominal=True, T=35.0)
    c["tl"] = dict(c["tl"], vref=2.524); c["zov"] = dict(c["zov"], bv=21.2, nbv=3.0)
    return {"tipico": t, "frio": f, "caliente": c}

def tarea_barrido(dis, nombre, p, V, pol):
    return _clave("barrido", dis, nombre, V, pol), ("medir", dis, p, escalon(V, pol, 1.0), 1.0)

def correr_tarea(args):
    kind, dis, p, pwl, tstop = args
    return medir(red(dis), p, pwl, tstop)

def lote(tareas, workers=4):
    hecho = cargar_registro()
    pend = [(k, a) for k, a in tareas if k not in hecho]
    if pend:
        with ProcessPoolExecutor(workers) as ex, open(CHK, "a", encoding="utf-8") as f:
            fu = {ex.submit(correr_tarea, a): k for k, a in pend}
            for n, x in enumerate(as_completed(fu), 1):
                k = fu[x]
                try:
                    r = x.result()
                except Exception as e:
                    r = dict(err=[repr(e)])
                hecho[k] = r
                f.write(json.dumps(dict(clave=k, res=r), ensure_ascii=False, default=float) + "\n"); f.flush()
                if n % 10 == 0 or n == len(pend):
                    print(f"  {n}/{len(pend)} {time.strftime('%H:%M:%S')}", flush=True)
    return {k: hecho[k] for k, _ in tareas}

# ---------------------------------------------------------------- umbrales por bisección (en paralelo por sorteo)
def carga_completa(m, V):
    return (m.get("vcf_fin") or 0) >= V - 2.0

def nada(m):
    return (m.get("vcf_max") or 0) < 1.0 and m.get("tpor") is None

def biseccion(dis, i, p, lo, hi, f_lo, n=8, tag=""):
    """lo cumple f_lo, hi no; devuelve (lo, hi, [(V, medición)])."""
    hist = []
    for _ in range(n):
        x = (lo + hi) / 2
        m = medir(red(dis), p, escalon(x, p["pol"], 0.3), 0.3)
        hist.append((x, {k: m.get(k) for k in ("vcf_max", "vcf_fin", "tpor", "pq_max", "eq", "err")}))
        lo, hi = (x, hi) if f_lo(m, x) else (lo, x)
    return lo, hi, hist

def umbrales_uno(args):
    dis, i = args
    p = p_de(dis, i)
    rk = S.red_de([c for c in red(dis) if c["ref"] == "R_U1"][0])
    r1 = S.valor([c for c in red(dis) if c["ref"] == "R_U1"][0]["desc"])
    vu = 2.495 * (1 + r1 / 10e3) + 0.6
    a = biseccion(dis, i, p, vu - 2.0, vu + 2.0, lambda m, V: nada(m))                # U_bloq: lo = no carga
    b = biseccion(dis, i, p, vu + 2.0, vu - 2.0, lambda m, V: carga_completa(m, V))   # U_op: lo = carga completo
    c22 = "BZT52C22" in [c for c in red(dis) if c["ref"] == "D_ov"][0]["desc"]     # N10: zener de 22 V, ventana 2 V más arriba
    c = biseccion(dis, i, p, 16.0 + 2 * c22, 26.0 + 2 * c22, lambda m, V: carga_completa(m, V))   # U_SOB_op
    d = biseccion(dis, i, p, 28.0 + 2 * c22, 16.0 + 2 * c22, lambda m, V: nada(m))                # U_SOB_bloq
    # carga en U_op (lo que deja en C_F la menor línea que carga completo)
    return dict(dis=dis, i=i, T=p["T"], pol=p["pol"], U_bloq=a[0], U_op=b[0], U_SOB_op=c[0], U_SOB_bloq=d[0],
                vcf_en_U_op=b[2][-1][1]["vcf_fin"] if b[2] else None,
                hist=dict(U_bloq=a[2], U_op=b[2], U_SOB_op=c[2], U_SOB_bloq=d[2]))

def umbrales(dis, n=N_MC, workers=4):
    hecho = cargar_registro()
    tareas = [(_clave("umbral", dis, i), (dis, i)) for i in range(n)]
    pend = [(k, a) for k, a in tareas if k not in hecho]
    if pend:
        with ProcessPoolExecutor(workers) as ex, open(CHK, "a", encoding="utf-8") as f:
            fu = {ex.submit(umbrales_uno, a): k for k, a in pend}
            for n_, x in enumerate(as_completed(fu), 1):
                k = fu[x]
                try:
                    r = x.result()
                except Exception as e:
                    r = dict(err=[repr(e)])
                hecho[k] = r
                f.write(json.dumps(dict(clave=k, res=r), ensure_ascii=False, default=float) + "\n"); f.flush()
                print(f"  umbral {k} {time.strftime('%H:%M:%S')}", flush=True)
    return [hecho[k] for k, _ in tareas]

def zona(dis, R0):
    """Escenario 5: rejilla de líneas en la zona del umbral, pulso de 300 ms, esquinas de umbral alto (−20 y 35 °C) y bajo."""
    ta = []
    hi = [round(R0["U_op_max"] - 0.2 + 0.02 * k, 3) for k in range(31)]
    lo = [round(R0["U_bloq_min"] - 0.5 + 0.05 * k, 3) for k in range(13)]
    for T in (-20.0, 35.0):
        for V in hi:
            ta.append((_clave("zona", dis, "alta", T, V), ("medir", dis, p_esq(dis, "alta", T), pulso(V), 0.35)))
        for V in lo:
            ta.append((_clave("zona", dis, "baja", T, V), ("medir", dis, p_esq(dis, "baja", T), pulso(V), 0.35)))
    res = lote(ta)
    pts = []
    for k, v in res.items():
        _, _, cual, T, V = k.split("|"); V = float(V)
        full = (v.get("vcf_fin") or 0) >= V - 2.0
        pts.append(dict(esquina=cual, T=float(T), V=V, vcf_max=v.get("vcf_max"), vcf_fin=v.get("vcf_fin"), tpor=v.get("tpor"),
                        completa=full, nada=(v.get("vcf_max") or 0) < 1.0, parcial_con_arranque=bool(v.get("tpor")) and not full))
    alta = [x for x in pts if x["esquina"] == "alta"]; baja = [x for x in pts if x["esquina"] == "baja"]
    no_full = [x["V"] for x in alta if not x["completa"]]
    U_op_esq = min([x["V"] for x in alta if x["V"] > max(no_full, default=-1)], default=None)
    U_bloq_esq = max([x["V"] for x in baja if all(y["nada"] for y in baja if y["V"] <= x["V"])], default=None)
    parc = sorted({x["V"] for x in pts if x["parcial_con_arranque"]})
    return dict(puntos=sorted(pts, key=lambda x: (x["esquina"], x["T"], x["V"])), U_op_esquina=U_op_esq, U_bloq_esquina=U_bloq_esq,
                lineas_parcial_con_arranque=parc, ancho_parcial_con_arranque=(max(parc) - min(parc)) if parc else 0.0)

def main():
    t0 = time.time()
    R = dict(limites=LIMITES, n_mc=N_MC, disenos={})
    for dis in DIS_C1:
        print(dis, flush=True)
        ta = []
        for nom, p in esquinas_barrido(dis).items():
            for V in range(0, 41, 2):
                for pol in (1, -1):
                    ta.append(tarea_barrido(dis, nom, p, V, pol))
        p = S.esquina(dis, "V30", 1, {}, nominal=True)
        ta.append((_clave("rampa", dis, "subida"), ("medir", dis, p, "0 0 20 40", 20.0)))
        ta.append((_clave("rampa", dis, "subida_bajada"), ("medir", dis, p, "0 0 20 40 40 0", 40.0)))
        for tr in TR_MS:            # tiempo de subida de la línea (ms) hasta 25 y 40 V, sorteo típico
            for Vf in (25, 40):
                pw = f"0 0 {tr/1e3:.4g} {Vf}"
                ta.append((_clave("subida", dis, tr, Vf), ("medir", dis, p, pw, 0.6)))
        res = lote(ta)
        bar = {}
        for k, v in res.items():
            parts = k.split("|")
            if parts[0] == "barrido":
                bar.setdefault(parts[2], []).append(dict(V=float(parts[3]), pol=int(parts[4]), **{a: v.get(a) for a in (
                    "vcf_max", "vcf_fin", "vloc_max", "vka_max", "veb_max", "vceqc_max", "vceov_max", "vds_max", "vgs_max", "vgs_min",
                    "vd6_max", "pq_max", "eq", "irs_max", "tpor", "vf1_max", "t_p1", "err",
                    "vka_fin", "veb_fin", "vceqc_fin", "vceov_fin", "vds_fin", "vgs_fin", "vd6_fin", "vf1_fin", "t_veb5")}))
        mx = {}
        for nom, xs in bar.items():
            for a, lim in (("vka_max", "VKA_TL431"), ("vceqc_max", "VCE_Qc"), ("vceov_max", "VCE_Qov"), ("veb_max", "VEB_Qc"),
                           ("vds_max", "VDS_Qin"), ("vgs_max", "VGS_Qin"), ("vcf_max", "V_CF"), ("vloc_max", "V_LOC"),
                           ("vd6_max", "VR_D6"), ("vf1_max", "V_F1")):
                vals = [(x.get(a), x["V"], x["pol"]) for x in xs if x.get(a) is not None]
                af = a.replace("_max", "_fin")
                fin = [(x.get(af), x["V"], x["pol"]) for x in xs if x.get(af) is not None]
                if vals:
                    v, V, pol = max(vals)
                    d = dict(esquina=nom, max=v, en_V=V, pol=pol, limite=LIMITES[lim][0], cumple_transitorio=v <= LIMITES[lim][0])
                    if fin:
                        vf, Vf, polf = max(fin)
                        d.update(permanente=vf, perm_en_V=Vf, cumple=vf <= LIMITES[lim][0])
                    else:
                        d["cumple"] = v <= LIMITES[lim][0]
                    mx.setdefault(lim, []).append(d)
            mx.setdefault("VEB_Qc_t_sobre_5V", []).append(dict(esquina=nom, ms=1e3 * max((x.get("t_veb5") or 0) for x in xs)))
            pq = [(x.get("pq_max") or 0, x.get("eq") or 0, x.get("t_p1") or 0, x["V"]) for x in xs]
            mx.setdefault("Qin_potencia", []).append(dict(esquina=nom, pq_max_W=max(pq)[0], en_V=max(pq)[3],
                                                         e_max_mJ=1e3 * max(y[1] for y in pq), t_sobre_1W_ms=1e3 * max(y[2] for y in pq)))
        um = umbrales(dis)
        R0 = dict(U_op_max=max(u["U_op"] for u in um if not u.get("err")), U_bloq_min=min(u["U_bloq"] for u in um if not u.get("err")))
        R["disenos"][dis] = dict(zona=zona(dis, R0))
        if dis == "N8":
            R["N8_RUH_zona"] = zona("N8_RUH", R0)
            R["N8_RUH_altas"] = {f"{RM:g}": zona(f"N8_RUH{RM:g}", R0) for RM in (4.7, 10.0)}
        ok = [u for u in um if not u.get("err")]
        R["disenos"][dis].update(barrido=bar, maximos=mx,
                                 rampa={k.split("|")[2]: v for k, v in res.items() if k.startswith("rampa|")},
                                 subida=[dict(tr_ms=float(k.split("|")[2]), V=float(k.split("|")[3]), vcf_max=v.get("vcf_max"),
                                              tpor=v.get("tpor"), err=v.get("err")) for k, v in res.items() if k.startswith("subida|")],
                                 umbrales=um,
                                 resumen=dict(n=len(ok), U_bloq_min=min(u["U_bloq"] for u in ok), U_bloq_max=max(u["U_bloq"] for u in ok),
                                              U_op_min=min(u["U_op"] for u in ok), U_op_max=max(u["U_op"] for u in ok),
                                              U_SOB_op_min=min(u["U_SOB_op"] for u in ok), U_SOB_op_max=max(u["U_SOB_op"] for u in ok),
                                              U_SOB_bloq_min=min(u["U_SOB_bloq"] for u in ok), U_SOB_bloq_max=max(u["U_SOB_bloq"] for u in ok),
                                              ancho_sub_max=max(u["U_op"] - u["U_bloq"] for u in ok),
                                              ancho_sob_max=max(u["U_SOB_bloq"] - u["U_SOB_op"] for u in ok),
                                              caida_min_V=min(u["U_op"] - u["vcf_en_U_op"] for u in ok if u.get("vcf_en_U_op")),
                                              caida_max_V=max(u["U_op"] - u["vcf_en_U_op"] for u in ok if u.get("vcf_en_U_op"))))
        print(dis, R["disenos"][dis]["resumen"], flush=True)
    R["minutos"] = (time.time() - t0) / 60
    json.dump(R, open(os.path.join(HERE, "simulacion_c1_B.json"), "w"), indent=1, ensure_ascii=False, default=float)

if __name__ == "__main__":
    main()
