"""Memoria de cálculo de P1–P4 de la revisión B (A3B).

Parte del modelo FMEA de A3 fila por fila con TODOS sus factores (modelo_fmea_A3_neutro.json, textos en el
vocabulario de este informe; escenarios geo / lo / hi), verifica que cada fila se reproduce con sus factores,
y aplica los cambios de la revisión B, cada uno con su motivo (lista CAMBIOS). Ningún factor queda oculto:
la tabla de la memoria imprime λ, n, f, c, mitigación, factor de escenario, horas y p de cada fila.

Fórmula por fila (igual que el modelo de A3):
    p = λ[FIT]·10⁻⁹ · f · c · m · w · h              (modos con tasa de falla; λ = n·λ_pieza)
    p = p_dir · m · w · e                            (modos con probabilidad directa)
  λ: media geométrica del rango de la familia (geo), o su extremo (lo / hi)
  n: cantidad de piezas; f: fracción del modo; c: probabilidad de que el modo produzca el efecto
  m: mitigación (0,01 por medida); w: factor de escenario (paramétrico 0,01); e: factor de fabricación
  h = 3 años × 8760 h / 60 (almacenamiento con factor 1/60) + 40 s de uso = 438,01 h

Juntas de soldadura (reemplaza la fila de A3, cuyo origen citado no contenía el dato):
    P_juntas = (N_smd·DPMO_smd + N_mano·DPMO_mano) · f_marg · f_campo · (1 − E_ESS)
  N: juntas cuya apertura impide el accionamiento (datos_placa.py); DPMO: defectos por millón de oportunidades
  SMD: 572 por millón de juntas (Oresjo 2007, IPC: 14 empresas, 3700 millones de juntas, rayos X 3D después de
  AOI o inspección visual; 327 reparados + 245 indicadores de proceso); 300 como escenario de proceso actual
  (lazo cerrado de pasta e inspección óptica; estimación, no dato publicado); 10 000 el peor sitio de 1999.
  A mano: 4000 (agujero pasante por ola, Prasad/Oresjo 1999; aproximación). f_marg: fracción de los defectos
  que pasan la prueba funcional: 0,5 (0,3–0,6), de la tabla 3 de Oresjo 2007 (poco estaño 31,1 %, pieza
  desalineada 23,4 %, levantada 6,3 %: 61 % «muy probablemente pasan la prueba eléctrica»; 31 % solo poco estaño); f_campo: probabilidad de que un defecto marginal se abra en 3 años
  y en el uso (supuesto); E_ESS: eficacia del cribado ambiental (0 en el caso base).

Escribe: resultados_prob_B.json, tab_B_memoria.tex, tab_B_cambios.tex, tab_B_juntas.tex, tab_B_subsis.tex,
tab_B_mejoras.tex, figuras/B_pareto_p3.png, figuras/B_juntas.png, figuras/B_comparacion.png
"""
import json, math, os, copy
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from datos_placa import COMPONENTES, resumen

HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, "figuras")
plt.rcParams.update({"font.size": 11, "legend.fontsize": 9, "font.family": "DejaVu Sans", "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})
# Modelo FMEA de A3 con todos sus factores, con los textos ya en el vocabulario del informe (los números no cambian)
EX = json.load(open(os.path.join(HERE, "modelo_fmea_A3_neutro.json")))
H = 3 * 8760 / 60 + 40 / 3600
EFS = ("P1", "P2", "P3", "P4")

# ------------------------------------------------------------------ verificación de la exportación
def p_row(r):
    if r["lam"] is not None:
        return r["lam"] * 1e-9 * r["frac"] * r["cond_ef"] * r["mitF"] * r["wf"] * r["horas"] * r["extraF"]
    if r["p_dir"] is not None:
        return r["p_dir"] * r["mitF"] * r["wf"] * r["extraF"]
    return None
verif = {}
for case, g in EX["cases"].items():
    bad = 0
    for r in g["rows"]:
        if r["p"] and r["ef"] in EFS and r["ref"] != "Elemento calefactor":
            if abs(p_row(r) / r["p"] - 1) > 1e-9:
                bad += 1
    tot = {e: sum(r["p"] for r in g["rows"] if r["ef"] == e and r["p"]) + sum(c["p"] for c in g["calc"] if c["ef"] == e)
           for e in EFS}
    verif[case] = {"filas_que_no_cierran": bad,
                   "totales_recalculados": tot, "totales_exportados": g["tot"],
                   "cierra": all(abs(tot[e] - g["tot"][e]) <= 1e-12 + 1e-9 * g["tot"][e] for e in EFS)}
assert all(v["filas_que_no_cierran"] == 0 and v["cierra"] for v in verif.values()), verif

# ------------------------------------------------------------------ modelo de juntas
pl = resumen()
# V2b (A3B.10): cables pasados y doblados en el agujero antes de soldar (terminación mecánica). MIL-HDBK-217F N1,
# pág. A-10, G_B: soldadura a mano con envoltura 0,00014 / sin envoltura 0,0026 fallas por 10^6 h. Se aplica esa razón
# al término de juntas a mano (supuesto: el cable doblado equivale a «con envoltura»).
F_TERM = 0.00014 / 0.0026
JUNTAS = {
    "geo": dict(dpmo_smd=572, dpmo_mano=4000, f_marg=0.5, f_campo=10 ** -2.5, E=0.0, f_term=F_TERM),
    "lo": dict(dpmo_smd=300, dpmo_mano=1400, f_marg=0.3, f_campo=1e-3, E=0.0, f_term=F_TERM),
    "hi": dict(dpmo_smd=10000, dpmo_mano=10000, f_marg=0.6, f_campo=1e-2, E=0.0, f_term=F_TERM),
}
def p_juntas(prm, n_smd=pl["criticas_smd"], n_mano=pl["criticas_mano"]):
    return ((n_smd * prm["dpmo_smd"] + n_mano * prm["dpmo_mano"] * prm.get("f_term", 1.0))
            * 1e-6 * prm["f_marg"] * prm["f_campo"] * (1 - prm["E"]))

# ------------------------------------------------------------------ cambios de la revisión B
def fam_lam(g, fam):
    for r in g["rows"]:
        if r["fam"] == fam and r["lam"] and r["n"] == 1:
            return r["lam"]
    raise KeyError(fam)

def nueva(g, blk, ref, modo, ef, fam, n, frac, cond, mec, lat=None):
    return dict(blk=blk, ref=ref, modo=modo, mec=mec, ef=ef, lat=lat, fam=fam, n=n, lam=n * fam_lam(g, fam), frac=frac,
                cond_dato=cond, cond_ef=cond, mit=[], mitF=1, extraF=1, wf=1, p_dir=None, p_rango=None,
                fsrc=None, psrc=None, horas=H, p=None, nuevo=True)

CAMBIOS = []   # (id, descripción, motivo)
def aplicar(case):
    g = copy.deepcopy(EX["cases"][case]); rows = g["rows"]
    log = []
    def find(ref, modo_sub):
        hits = [r for r in rows if r["ref"] == ref and modo_sub in r["modo"]]
        assert len(hits) == 1, (ref, modo_sub, len(hits)); return hits[0]
    # B1: juntas
    r = find("Juntas", "Defecto de soldadura")
    prm = JUNTAS[case]
    r.update(p_dir=p_juntas(prm), extraF=1, psrc="oresjo07",
             mec=f"{pl['criticas_smd']} juntas SMD críticas × {prm['dpmo_smd']} DPMO + {pl['criticas_mano']} a mano × "
                 f"{prm['dpmo_mano']} DPMO; f_marg {prm['f_marg']}; f_campo {prm['f_campo']:.2g}")
    log.append("B1")
    # B2: ESD latente: la prueba de cada llave detecta el corto franco, no el daño parcial
    for q in ("Q1", "Q2"):
        r = find(q, "ESD"); r.update(mitF=0.1, mit=["key(0,1)"])
    log.append("B2")
    # B3 (A3B.6): el retardo de habilitación pasa de U3 TPS3808 + C7 a un RC discreto (C_H, R_H) sobre la gate de Q5
    for x in [x for x in rows if x["ref"] in ("U3", "U3, C7", "C7")]:
        rows.remove(x)
    # V3 (A3B.10): Q5 pasa a ser un par en serie (Q5A, Q5B) con las gates juntas en N_H
    rows.append(nueva(g, "cnt", "Q5A o Q5B", "Corto drain-source o conduce siempre (uno)", "N", "fet", 2, 0.56, 1.0,
                      "El otro transistor del par libera HAB: sin efecto (se pierde la redundancia)."))
    rows.append(nueva(g, "cnt", "Q5A o Q5B", "Abierto o no conduce", "L", "fet", 2, 0.27, 1.0,
                      "Libera HAB desde el arranque: se pierde el tiempo mínimo de 4 s (latente)."))
    rows.append(nueva(g, "cnt", "Q5A o Q5B", "Deriva de V_th", "P3", "fet", 2, 0.17, 0.1,
                      "V_th bajo alarga la liberación; si pasa el primer WAKE, no acciona. Se toma 10 % de la deriva."))
    p1q = fam_lam(g, "fet") * 1e-9 * H * 0.56
    r2 = nueva(g, "cnt", "Q5A y Q5B", "Los dos en corto o conduciendo", "P3", "fet", 2, 1.0, 1.0,
               f"HAB a masa. Producto de las dos probabilidades por uso ({p1q:.2e} cada una).")
    r2.update(lam=None, p_dir=p1q ** 2); rows.append(r2)
    rows.append(nueva(g, "cnt", "R_H", "Abierto", "P3", "res", 1, 0.59, 1.0,
                      "La gate de Q5 no se descarga: HAB queda a masa."))
    rows.append(nueva(g, "cnt", "R_H", "Corto", "L", "res", 1, 0.05, 1.0,
                      "La gate de Q5 no sube: se pierde el tiempo mínimo (latente)."))
    rows.append(nueva(g, "cnt", "C_H", "Corto", "P3", "mlcc", 1, 0.49, 1.0,
                      "Gate de Q5 a VDD: HAB a masa; además 2,75 µA por R_H."))
    rows.append(nueva(g, "cnt", "C_H", "Abierto", "L", "mlcc", 1, 0.22, 1.0,
                      "Q5 nunca conduce: se pierde el tiempo mínimo (latente)."))
    r = find("U4 + U3", "Pin de salida en corto")
    r.update(ref="U4 + Q5", modo="Pin de salida en corto y retardo discreto inoperante")
    log.append("B3")
    # B4: TL431 en conducción permanente: con el sensado aislado sigue drenando C_F por R_GS + R_G (1,3 mA)
    r = find("U_in TL431 (umbral de carga)", "Conduce siempre")
    r.update(cond_ef=0.5, mec="La mitad del modo es corto cátodo–ánodo: drena C_F por R_GS + R_G (≈ 1,3 mA) en segundos.")
    log.append("B4")
    # B5: piezas nuevas del sensado aislado
    rows.append(nueva(g, "ent", "D6 BAV70", "Un diodo abierto", "P3", "sig", 2, 0.24, 0.5,
                      "Sin sensado en una polaridad: no carga (la polaridad de la línea es indistinta: c = 0,5)."))
    rows.append(nueva(g, "ent", "D6 BAV70", "Un diodo en corto", "P3", "sig", 2, 0.16, 0.5,
                      "Une un nodo de alterna con V_SEN: en una polaridad el pulso queda cargado por el otro diodo."))
    rows.append(nueva(g, "ent", "R_GS, R_U2", "Corto", "P3", "res", 2, 0.05, 1.0,
                      "Gate unida a source o REF a masa: Q_in no conduce."))
    log.append("B5")
    # B6: RC de DONE
    rows.append(nueva(g, "cnt", "R_DN", "Abierto", "P3", "res", 1, 0.59, 1.0,
                      "DONE queda en 0: sin flanco, sin primer WAKE (SNAS679 §8.3.1)."))
    rows.append(nueva(g, "cnt", "R_DN", "Corto", "P3", "res", 1, 0.05, 0.5,
                      "DONE alto desde el arranque: comportamiento no documentado; se toma la mitad como no accionamiento."))
    rows.append(nueva(g, "cnt", "C_DN", "Corto", "P3", "mlcc", 1, 0.49, 1.0,
                      "DONE a masa: sin primer WAKE; además 3,3 µA por R_DN."))
    rows.append(nueva(g, "cnt", "C_DN", "Abierto", "P3", "mlcc", 1, 0.22, 0.5,
                      "Flanco durante la lectura de R_EXT: no documentado; se toma la mitad como no accionamiento."))
    log.append("B6")
    # B7: variante equivocada (en A3 era la cadena de R_T): se reparte P2 / P4
    rr = [x for x in rows if x["ref"] == "Cadena R_T"]
    for x in rr:
        rows.remove(x)
    for ef in ("P2", "P4"):
        rows.append(dict(blk="fab", ref="R_T (variante)", modo=f"Resistor de la otra variante ({'V30 en V50' if ef=='P2' else 'V50 en V30'})",
                         mec="El banco compara el T medido con la etiqueta; queda el error de rotulado.", ef=ef, lat=None, fam=None,
                         n=1, lam=None, frac=None, cond_dato=None, cond_ef=None, mit=[], mitF=1, extraF=1, wf=1,
                         p_dir=0.5e-7 if case == "geo" else (0.5e-8 if case == "lo" else 0.5e-6), p_rango=[0.5e-8, 0.5e-6],
                         fsrc=None, psrc="sup", horas=H, p=None, nuevo=True))
    log.append("B7")
    # B8: fuga de C_F tras almacenamiento: sin dato → fila S (no cuantificada)
    rows.append(dict(blk="alm", ref="C_F", modo="Fuga alta al primer uso tras almacenamiento (corriente de recuperación)",
                     mec="Catálogo ZK: tras almacenamiento prolongado la fuga aumenta y al aplicar tensión aparece una corriente de recuperación; "
                         "no da valor. Admisible a 60 s: 9,6–18,6 µA en total (sección Energía).",
                     ef="S", lat=None, fam=None, n=1, lam=None, frac=None, cond_dato=None, cond_ef=None, mit=[], mitF=1,
                     extraF=1, wf=1, p_dir=None, p_rango=None, fsrc=None, psrc="zk", horas=H, p=None, nuevo=True))
    log.append("B8")
    # B9: modos de U4 renormalizados (A3 sumaba 50 + 25 + 25 + 5 = 105 %): «sin salida» pasa a 45 %
    r = find("U4 TPL5010-Q1", "Sin salida"); r.update(frac=0.45, modo="Sin salida (45 %)")
    log.append("B9")
    # B10: U2 sin power-good: se quita la fila y se renormaliza el resto del reparto de TI (÷ 0,9)
    rows.remove(find("U2 LDO", "power-good"))
    for x in rows:
        if x["ref"] in ("U2 LDO", "U2 + D5") and x["frac"]:
            x["frac"] = x["frac"] / 0.9
    log.append("B10")
    # B11: textos heredados de A3 (MCU, ACT_A, t0–t2) reescritos para la placa B (sin microcontrolador)
    T0 = "desde la carga"
    for (ref, sub, mec) in (
        ("D2", "Abierto", "U2 sin entrada: U4 no se alimenta y C_H no lleva la gate de Q5."),
        ("D2", "Corto", "VDD cae junto con C_F durante el accionamiento: U4 puede reiniciarse y cortar el WAKE antes de 20 ms."),
        ("U2 LDO", "Sin salida", "U4 sin alimentación: no hay WAKE."),
        ("U2 LDO", "Salida alta", "≈ 11 V en VDD (U4 7 V máx.): el daño puede dejar WAKE en estado indefinido; la gate de Q5 sigue a VDD por C_H (causa común)."),
        ("U2 LDO", "fuera de especificación", "VDD fuera del rango de U4: sin arranque o el WAKE no supera el umbral de Q2 → no acciona."),
        ("D5", "Corto", "VDD en corto: U4 no arranca."),
        ("R6", "Corto", "HAB/ACT_B no pueden subir la gate de Q2."),
        ("Q4", "Corto drain-source", "Q1 (P-MOS) encendido " + T0 + "; combina con Q2 encendido."),
        ("R9", "Abierto", "ACT_B no llega a la gate de Q2."),
        ("PCB", "drain de Q1 a GND", "El puente queda sobre C_F: acciona " + T0 + "."),
        ("Línea", "ESD o EOS", "Daño de U4 y de Q5 (causa común) o de la TVS."),
        ("Pulso", "Rebote o segundo pulso", "Un segundo pulso más de 5 % de T después del primero reinicia U4 (y recarga C_H): el accionamiento es tardío."),
    ):
        find(ref, sub)["mec"] = mec
    find("Pulso", "Rebote")["modo"] = "Rebote o segundo pulso que reinicia la cuenta"
    for x in rows:
        if x["ref"] == "J1":
            x["ref"] = "J1, J4"
            x["mec"] = (x["mec"] or "") + " Agrupa las 4 juntas a mano críticas: 2 de J1 (línea) y 2 de J4 (elemento calefactor); se asigna a la entrada por convención."
    find("U4 + Q5", "Pin de salida en corto")["mec"] = "Mismo modo con el retardo discreto sin bloquear: acciona desde la carga (mitigación 0,01 supuesta)."
    log.append("B11")
    # B12 (A3B.11, auditoría de arquitectura): el modo P2 «pin de salida en corto» de U4 y la combinación P1
    # «U4 + Q5» comparten el mismo evento de U4. Se hacen excluyentes: la fila P2 lleva el complemento (1 − 0,01)
    # de la mitigación que usa la fila P1, para que el mismo evento no se cuente dos veces.
    r = find("U4 TPL5010-Q1", "Pin de salida en corto al nivel activo")
    r.update(mitF=0.99, mit=["1 − 0,01 (excluye la combinación U4 + Q5 de P1)"],
             mec=(r["mec"] or "") + " Excluye el caso con el retardo discreto inoperante, que se cuenta en P1 (fila U4 + Q5).")
    log.append("B12")
    # recálculo
    for r in rows:
        if r["ef"] in EFS:
            if r["ref"] == "Elemento calefactor":
                r["p"] = 0.0
            else:
                r["p"] = p_row(r) if (r["lam"] is not None or r["p_dir"] is not None) else 0.0
    PQ = {q: sum(r["p"] or 0 for r in rows if r["lat"] == q) + 0 for q in ("Q1", "Q2")}
    # filas latentes con p calculada (ef 'L'): p_row también aplica
    for r in rows:
        if r["ef"] in ("L", "N"):
            r["p"] = p_row(r) if (r["lam"] is not None or r["p_dir"] is not None) else 0.0
    PQ = {q: sum(r["p"] or 0 for r in rows if r["lat"] == q and r["ef"] == "L") for q in ("Q1", "Q2")}
    calc = copy.deepcopy(g["calc"])
    for c_ in calc:
        if c_["ref"] == "Q1 + U1":
            c_.update(ref="Q1 + U4", modo="Q1 encendido y WAKE/ACT_B trabado en alto", f="1,9 × 10⁻⁵ × 0 × 0,01")
        if c_["ref"] == "Q2 + U1":
            c_.update(ref="Q2 + U4", modo="Q2 encendido y WAKE trabado en alto", f="9,4 × 10⁻⁶ × 0")
        if c_["ref"] == "R5 + R6":
            c_.update(ref="R10 + R6", modo="Las gates de Q4 y Q2 flotantes")
        if c_["ref"] == "Varios" and "t1 a t2" in c_["modo"]:
            c_["modo"] = "Causa común que aparece durante la cuenta (de la carga al primer WAKE)"
        if c_["ref"] == "C_F":
            c_["f"] = "Monte Carlo de la sección Energía, sin fuga de C_F (la fuga es la fila B8)"
        if c_["ref"] == "Q1 + Q2":
            c_["p"] = PQ["Q1"] * PQ["Q2"]; c_["f"] = f"P(Q1) × P(Q2) = {PQ['Q1']:.2e} × {PQ['Q2']:.2e}"
    tot = {e: sum(r["p"] for r in rows if r["ef"] == e and r["p"]) + sum(c_["p"] for c_ in calc if c_["ef"] == e) for e in EFS}
    return dict(rows=rows, calc=calc, tot=tot, PQ=PQ, log=log)

CAMBIOS = [
    ("B1", "Juntas: modelo paramétrico con conteo de juntas críticas; se quita el factor de fabricación ×0,1",
     "El dato citado en A3 (200–600 por millón de juntas) no está en la fuente; el ×0,1 no tenía respaldo."),
    ("B2", "ESD latente en Q1/Q2: mitigación de la prueba de llaves ×0,1 en vez de ×0",
     "La prueba de cada llave detecta un corto franco, no un daño parcial que progresa."),
    ("B3", "Retardo de habilitación discreto (Q5, R_H, C_H) en lugar de U3 TPS3808 y C7 (A3B.6)",
     "U3 costaba 1,12 USD (LCSC 24/12/2026) y tenía 0,1 s de margen sobre 4 s; el RC discreto cuesta 0,09 USD, da 0,48 s y quita 2,4–5 µA."),
    ("B4", "TL431 en conducción permanente: c = 0,5 en vez de 0,1",
     "Un corto cátodo–ánodo drena C_F por R_GS + R_G en segundos."),
    ("B5", "Filas nuevas del sensado aislado: D6 (BAV70), cortos de R_GS y R_U2", "Piezas nuevas o modos que A3 no tenía."),
    ("B6", "Filas nuevas del RC de DONE (R_DN, C_DN)", "Piezas nuevas."),
    ("B7", "Cadena de R_T reemplazada por «variante equivocada» (P2 y P4)", "La placa tiene un solo R_T por variante."),
    ("B8", "Fuga de C_F tras almacenamiento como fila no cuantificada (S)", "El catálogo avisa el efecto pero no da valor."),
    ("B9", "U4: «sin salida» 45 % en vez de 50 %", "El reparto de A3 sumaba 105 % (revisión A3B.4)."),
    ("B10", "U2: se quita la fila de power-good y se renormaliza el reparto (÷ 0,9)", "El HT7533-1 no tiene power-good."),
    ("B11", "Textos de mecanismo y combinaciones reescritos para la placa B", "Quedaban MCU, U1, R5, ACT_A y t0–t2 de A3."),
    ("B12", "U4, pin de salida en corto (P2): × 0,99, excluyente con la combinación U4 + Q5 de P1 (A3B.11)",
     "La auditoría de arquitectura A3B.10 señaló que el mismo evento podía estar en P2 y en P1."),
]
OUT = {c: aplicar(c) for c in ("geo", "lo", "hi")}
G = OUT["geo"]

# ------------------------------------------------------------------ escenarios de mejora (sobre geo)
def tot_with(jprm=None, extra_P3=0.0, n_smd=None, n_mano=None):
    t = dict(G["tot"])
    jr = [r for r in G["rows"] if r["ref"] == "Juntas"][0]
    prm = dict(JUNTAS["geo"]); prm.update(jprm or {})
    newj = p_juntas(prm, n_smd if n_smd is not None else pl["criticas_smd"], n_mano if n_mano is not None else pl["criticas_mano"])
    t["P3"] = t["P3"] - jr["p"] + newj + extra_P3
    return t, newj
NPIL = int(math.ceil(-math.log(0.05) / 250e-6 / (pl["juntas_smd"] + pl["piezas_smd"])))
j_firing = sum(c["crit"] for c in COMPONENTES if c["ref"] in ("Q1", "Q2", "J4", "C_F"))
MEJ = []
base_t, base_j = tot_with()
MEJ.append(("Revisión B, caso base (sin cribado)", base_j, base_t["P3"]))
t, j = tot_with({"E": 0.9}); MEJ.append(("+ ESS (ciclado térmico y vibración) con eficacia 0,9 (supuesto)", j, t["P3"]))
t, j = tot_with({"E": 0.9, "dpmo_mano": JUNTAS["geo"]["dpmo_smd"]}); MEJ.append(("+ terminales SMD o a presión en J1 y J4 (DPMO como SMD)", j, t["P3"]))
t, j = tot_with({"E": 0.9, "dpmo_mano": JUNTAS["geo"]["dpmo_smd"], "dpmo_smd": 250})
MEJ.append((f"+ lote piloto con DPMO medido ≤ 250 ({NPIL} placas sin defectos; {pl['juntas_smd'] + pl['piezas_smd']} oportunidades por placa)", j, t["P3"]))
t, j = tot_with({"E": 0.0, "f_campo": 1e-2}); MEJ.append(("Sensibilidad: f_campo = 0,01 (extremo alto)", j, t["P3"]))
t, j = tot_with({"f_campo": 1e-3}); MEJ.append(("Sensibilidad: f_campo = 0,001 (extremo bajo)", j, t["P3"]))
t, j = tot_with({"dpmo_smd": 300}); MEJ.append(("Escenario: proceso actual con DPMO SMD 300 (estimación; sin cribado)", j, t["P3"]))
t, j = tot_with({"dpmo_smd": 1100}); MEJ.append(("Sensibilidad: DPMO SMD 1100 (estudio de 1999, A3B.6)", j, t["P3"]))
# DPMO medida con lote piloto: oportunidades por placa = juntas + piezas
opp = pl["juntas_smd"] + pl["piezas_smd"]
n_boards_piloto = int(math.ceil(-math.log(0.05) / (250e-6) / opp))

# ------------------------------------------------------------------ figuras
def tag(r):
    return f"{r['ref']}: {r['modo']}"
p3 = sorted([r for r in G["rows"] if r["ef"] == "P3" and r["p"]], key=lambda r: -r["p"])
top = p3[:12]; rest = sum(r["p"] for r in p3[12:])
fig, ax = plt.subplots(figsize=(7.2, 4.4))
lab = [tag(r)[:58] for r in top] + [f"resto ({len(p3)-12} filas)"]
val = [r["p"] for r in top] + [rest]
col = ["#b0502a" if r["ref"] == "Juntas" else ("#6b4fa0" if r.get("nuevo") else "#1f6f8b") for r in top] + ["#999999"]
ax.barh(range(len(val)), val, color=col); ax.set_yticks(range(len(val))); ax.set_yticklabels(lab, fontsize=8); ax.invert_yaxis()
for i, v in enumerate(val):
    ax.text(v, i, f" {v/G['tot']['P3']*100:.0f} %", va="center", fontsize=8)
ax.set_xlabel("probabilidad por uso"); ax.set_xlim(0, max(val) * 1.15)
ax.ticklabel_format(axis="x", style="sci", scilimits=(0, 0))
ax.set_title(f"Aportes a P3 (total {G['tot']['P3']:.2e})".replace("e-0", "·10⁻").replace(".", ","), loc="left")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "B_pareto_p3.png"), dpi=200); plt.close()

fig, ax = plt.subplots(1, 2, figsize=(7.4, 3.2))
fc = np.logspace(-3, -2, 50)
for dp, ls in ((300, ":"), (572, "-"), (10000, "--")):
    pj = [p_juntas(dict(JUNTAS["geo"], dpmo_smd=dp, f_campo=f)) for f in fc]
    ax[0].loglog(fc, pj, ls, color="#b0502a", label=f"DPMO SMD {dp}")
ax[0].axhline(G["tot"]["P3"] - [r for r in G["rows"] if r["ref"] == "Juntas"][0]["p"], color="#1f6f8b", lw=1)
ax[0].text(1.05e-3, (G["tot"]["P3"] - base_j) * 1.25, "resto de P3", color="#1f6f8b", fontsize=8)
ax[0].set_xlabel("f_campo (supuesto)"); ax[0].set_ylabel("P_juntas"); ax[0].legend(fontsize=8)
names = ["base", "+ESS", "+J1/J4", "+piloto"]
ax[1].bar(names, [m[2] for m in MEJ[:4]], color="#1f6f8b"); ax[1].bar(names, [m[1] for m in MEJ[:4]], color="#b0502a", label="juntas")
for i, m in enumerate(MEJ[:4]):
    ax[1].text(i, m[2] * 1.08, f"1 en\n{1/m[2]:,.0f}".replace(",", "."), ha="center", va="bottom", fontsize=8)
ax[1].set_yscale("log"); ax[1].set_ylim(1e-6, 1e-3); ax[1].set_ylabel("P3"); ax[1].legend(fontsize=8)
ax[1].set_title("P3 con cada mejora (acumuladas)", fontsize=10)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "B_juntas.png"), dpi=200); plt.close()

A3t = EX["cases"]["geo"]["tot"]
fig, ax = plt.subplots(figsize=(6.6, 3.2))
x = np.arange(4); w = 0.36
lo = OUT["lo"]["tot"]; hi = OUT["hi"]["tot"]
ax.bar(x - w / 2, [A3t[e] for e in EFS], w, color="#999999", label="A3 tal como se informó")
b = [G["tot"][e] for e in EFS]
ax.bar(x + w / 2, b, w, color="#b0502a", label="revisión B (geo; barras lo–hi)",
       yerr=[np.array(b) - [lo[e] for e in EFS], np.array([hi[e] for e in EFS]) - b], capsize=3)
ax.set_yscale("log"); ax.set_xticks(x); ax.set_xticklabels(["P1 antes de t_lím", "P2 temprano", "P3 no activa", "P4 tarde"])
ax.set_ylabel("probabilidad por uso y por placa"); ax.legend(fontsize=9)
ax.set_title("A3 frente a revisión B (lazo J5 sin cuantificar)")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "B_comparacion.png"), dpi=200); plt.close()

# ------------------------------------------------------------------ tablas LaTeX
def tex(s):
    s = str(s)
    for a_, b_ in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"), ("$", r"\$"),
                   ("~", r"\textasciitilde{}"), ("⁻", "-"), ("≈", r"$\approx$"), ("→", r"$\to$"), ("≤", r"$\le$"),
                   ("≥", r"$\ge$"), ("×", r"$\times$"), ("∥", r"$\parallel$"), ("µ", r"$\mu$"), ("Ω", r"$\Omega$"),
                   ("·", r"$\cdot$"), ("±", r"$\pm$"), ("–", "--"), ("²", r"$^2$"), ("λ", r"$\lambda$")):
        s = s.replace(a_, b_)
    return s
def sci(v, d=2):
    if v is None:
        return "—"
    if v == 0:
        return "0"
    e = int(math.floor(math.log10(abs(v)))); m = v / 10 ** e
    return f"${m:.{d-1}f}\\cdot10^{{{e}}}$".replace(".", "{,}")
def num(v):
    if v is None:
        return "—"
    if isinstance(v, (int,)) or float(v).is_integer():
        return str(int(v))
    if abs(v) < 0.01:
        return sci(v)
    return f"{v:.3g}".replace(".", "{,}")
BLK = {"ent": "Entrada y bloqueo de carga", "alm": "Almacenamiento", "cnt": "Control (alimentación, temporizador, habilitación)",
       "drv": "Llaves y su manejo", "ini": "Interfaz del elemento calefactor (placa)", "fab": "Fabricación", "hum": "Operación",
       "amb": "Ambiente (sin cuantificar)", "sis": "Sistema y línea (sin cuantificar)"}

def pfmt(r):
    if r["ef"] == "S" or r["p"] is None:
        return "S"
    if r["ref"] == "Elemento calefactor":
        return "excl."
    return sci(r["p"])
out = []
for blk in ("ent", "alm", "cnt", "drv", "ini", "fab", "hum", "amb", "sis"):
    rr = [r for r in G["rows"] if r["blk"] == blk]
    if not rr:
        continue
    out.append(r"\subsubsection*{" + BLK[blk] + "}")
    out.append(r"{\scriptsize\setlength{\tabcolsep}{2.5pt}\begin{longtable}{>{\raggedright}p{2.1cm}>{\raggedright}p{3.5cm}c r r r r r r r r}")
    out.append(r"\toprule Pieza & Modo & Ef. & $\lambda=n\lambda_1$ o $p_{dir}$ & $n$ & $f$ & $c$ & $m$ & $w$ & $e$ & $p$\\\midrule\endhead")
    for r in rr:
        mark = r"$^\star$" if r.get("nuevo") else ""
        lam = num(r["lam"]) if r["lam"] is not None else (sci(r["p_dir"]) if r["p_dir"] is not None else "—")
        out.append(f"{tex(r['ref'])}{mark} & {tex(r['modo'])} & {r['ef']} & {lam} & {r['n'] if r['lam'] is not None else '—'} & "
                   f"{num(r['frac'])} & {num(r['cond_ef'])} & {num(r['mitF'])} & {num(r['wf'])} & {num(r['extraF'])} & "
                   f"{pfmt(r)}\\\\")
    out.append(r"\bottomrule\end{longtable}}")
out.append(r"\subsubsection*{Combinaciones y filas calculadas}")
out.append(r"{\scriptsize\begin{longtable}{>{\raggedright}p{2.0cm}>{\raggedright}p{5.2cm}c>{\raggedright}p{4.6cm}r}")
out.append(r"\toprule Piezas & Modo & Ef. & Cálculo & $p$\\\midrule")
for c_ in G["calc"]:
    out.append(f"{tex(c_['ref'])} & {tex(c_['modo'])} & {c_['ef']} & {tex(c_['f'])} & {sci(c_['p'])}\\\\")
out.append(r"\bottomrule\end{longtable}}")
open(os.path.join(HERE, "tab_B_memoria.tex"), "w").write("\n".join(out))

out = [r"{\small\begin{tabular}{l>{\raggedright}p{6.2cm}>{\raggedright\arraybackslash}p{6.2cm}}", r"\toprule Id & Cambio & Motivo\\\midrule"]
for i, d_, m_ in CAMBIOS:
    out.append(f"{i} & {tex(d_)} & {tex(m_)}\\\\")
out.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_cambios.tex"), "w").write("\n".join(out))

out = [r"{\small\begin{tabular}{>{\raggedright}p{4.6cm}rrr>{\raggedright\arraybackslash}p{4.4cm}}",
       r"\toprule Parámetro & lo & geo & hi & Origen\\\midrule"]
rowsj = [("Juntas SMD críticas, $N_{smd}$", pl["criticas_smd"], pl["criticas_smd"], pl["criticas_smd"], "conteo pieza por pieza (tabla \\ref{tab:bom})"),
         ("Juntas a mano críticas, $N_{mano}$", pl["criticas_mano"], pl["criticas_mano"], pl["criticas_mano"], "J1 y J4"),
         ("DPMO SMD", 300, 572, 10000, "572: estudio 2007 \\cite{oresjo07}; 300: proceso actual (estimación); 10\\,000: peor sitio de 1999 \\cite{oresjo}"),
         ("DPMO a mano", 1400, 4000, 10000, "ola en agujero pasante 4000 \\cite{oresjo}; supuesto para mano"),
         ("$f_{marg}$: defecto que pasa la prueba", 0.3, 0.5, 0.6, "tabla 3 de \\cite{oresjo07}: 31~\\% poco estaño; 61~\\% con desalineada y levantada"),
         ("$f_{campo}$: marginal que se abre", "$10^{-3}$", "$3{,}2\\cdot10^{-3}$", "$10^{-2}$", "supuesto"),
         ("$E_{ESS}$", 0, 0, 0, "sin crédito en el caso base"),
         ("$P_{juntas}$", sci(OUT["lo"]["rows"][[r["ref"] for r in OUT["lo"]["rows"]].index("Juntas")]["p"]), sci(base_j),
          sci(OUT["hi"]["rows"][[r["ref"] for r in OUT["hi"]["rows"]].index("Juntas")]["p"]), "ecuación de la sección")]
for a_ in rowsj:
    out.append(" & ".join(str(x).replace(".", "{,}") if isinstance(x, float) else str(x) for x in a_) + r"\\")
out.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_juntas.tex"), "w").write("\n".join(out))

agg = {}
for r in G["rows"]:
    if r["p"]:
        agg.setdefault(r["blk"], {}).setdefault(r["ef"], 0.0); agg[r["blk"]][r["ef"]] += r["p"]
out = [r"{\small\begin{tabular}{lrrrr}", r"\toprule Subsistema & P1 & P2 & P3 & P4\\\midrule"]
for blk in ("ent", "alm", "cnt", "drv", "ini", "fab"):
    a_ = agg.get(blk, {})
    out.append(f"{BLK[blk]} & " + " & ".join(sci(a_[e]) if a_.get(e) else "—" for e in EFS) + r"\\")
cal = {e: sum(c_["p"] for c_ in G["calc"] if c_["ef"] == e) for e in EFS}
out.append("Combinaciones & " + " & ".join(sci(cal[e]) if cal[e] else "—" for e in EFS) + r"\\\midrule")
out.append(r"\textbf{Total} & " + " & ".join(sci(G["tot"][e]) for e in EFS) + r"\\")
out.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_subsis.tex"), "w").write("\n".join(out))

out = [r"{\small\begin{tabular}{>{\raggedright}p{9.4cm}rrr}", r"\toprule Escenario & $P_{juntas}$ & P3 & 1 en\\\midrule"]
for n_, j_, p_ in MEJ:
    out.append(f"{tex(n_)} & {sci(j_)} & {sci(p_)} & {1/p_:,.0f}".replace(",", ".") + r"\\")
out.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_mejoras.tex"), "w").write("\n".join(out))

# ---- conteo de filas por etiqueta (filas del FMEA y filas calculadas por separado)
EF_ALL = ("P1", "P2", "P3", "P4", "L", "N", "S")
cnt = {e: {"pos": 0, "cero": 0, "S": 0, "calc_pos": 0, "calc_cero": 0} for e in EF_ALL}
for r in G["rows"]:
    k = "S" if (r["ef"] == "S" or r["p"] is None) else ("pos" if r["p"] > 0 else "cero")
    cnt[r["ef"]][k] += 1
for c_ in G["calc"]:
    cnt[c_["ef"]]["calc_pos" if c_["p"] > 0 else "calc_cero"] += 1
out = [r"{\small\begin{tabular}{lrrrrrr}", r"\toprule Etiqueta & FMEA $p>0$ & FMEA $p=0$ & FMEA S & Calc. $p>0$ & Calc. $p=0$ & Total\\",
       r" & & (exclusión o no aplica) & (sin dato) & & (no aplica) & \\\midrule"]
for e in EF_ALL:
    c_ = cnt[e]; t = sum(c_.values())
    out.append(f"{e} & {c_['pos']} & {c_['cero']} & {c_['S']} & {c_['calc_pos']} & {c_['calc_cero']} & {t}\\\\")
tt = {k: sum(cnt[e][k] for e in EF_ALL) for k in ("pos", "cero", "S", "calc_pos", "calc_cero")}
out.append(r"\midrule Total & " + " & ".join(str(tt[k]) for k in ("pos", "cero", "S", "calc_pos", "calc_cero")) + f" & {sum(tt.values())}\\\\")
out.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_conteo.tex"), "w").write("\n".join(out))
ceros = [tag(r) for r in G["rows"] if r["ef"] in EFS and r["p"] == 0]
# ---- filas S
NECESITA = {"Más sensible": "dato de no activación del elemento calefactor (fuera de alcance)",
            "fisura": "vibración y choque del perfil real; lote piloto con ESS",
            "RF inducida": "ensayo de inmunidad conducida y radiada con los cables",
            "ESD o EOS": "ensayos IEC 61000-4-2 y 61000-4-5",
            "Pulso ausente": "especificación del pulso del cliente (fuera de alcance)",
            "Rebote": "ensayo con doble pulso y cortes",
            "Polaridad invertida": "ensayo de sobretensión sostenida",
            "Fuga alta al primer uso": "ensayo de estante acelerado de C_F (sección Capacitor)"}
out = [r"{\small\begin{tabular}{>{\raggedright}p{2.2cm}>{\raggedright}p{5.6cm}>{\raggedright\arraybackslash}p{6.4cm}}", r"\toprule Pieza & Situación & Qué falta para cuantificarla\\\midrule"]
for r in G["rows"]:
    if r["ef"] == "S":
        nec = next((v for k, v in NECESITA.items() if k in r["modo"]), "—")
        out.append(f"{tex(r['ref'])} & {tex(r['modo'])} & {tex(nec)}\\\\")
out.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_S.tex"), "w").write("\n".join(out))
# ---- lote piloto: cota según qué se cuenta como oportunidad
pil = []
for lab, per in (("Juntas críticas (SMD + a mano)", pl["criticas_smd"] + pl["criticas_mano"]),
                 ("Todas las juntas (SMD + a mano)", pl["juntas_smd"] + pl["juntas_mano"]),
                 ("Piezas SMD + juntas SMD (definición de Prasad)", pl["piezas_smd"] + pl["juntas_smd"])):
    n_ = NPIL * per; pil.append((lab, per, n_, (1 - 0.05 ** (1 / n_)) * 1e6))
out = [r"{\small\begin{tabular}{>{\raggedright}p{6.6cm}rrr}", r"\toprule Oportunidad que se cuenta & Por placa & " + str(NPIL) + r" placas & DPMO máx. (95~\%)\\\midrule"]
for lab, per, n_, u in pil:
    out.append(f"{tex(lab)} & {per} & {n_:,}".replace(",", ".") + f" & {u:.0f}\\\\")
out.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_piloto.tex"), "w").write("\n".join(out))
res = {"verificacion_export": verif, "conteo": cnt, "ceros": ceros, "piloto": pil, "cambios": CAMBIOS, "placa": pl, "juntas": JUNTAS,
       "tot": {c: OUT[c]["tot"] for c in OUT}, "A3_tot": {c: EX["cases"][c]["tot"] for c in EX["cases"]},
       "PQ": G["PQ"], "juntas_p": {c: [r for r in OUT[c]["rows"] if r["ref"] == "Juntas"][0]["p"] for c in OUT},
       "juntas_frac_P3": base_j / G["tot"]["P3"], "mejoras": MEJ, "piloto_placas_para_DPMO_250": n_boards_piloto,
       "oportunidades_por_placa": opp, "juntas_camino_potencia": j_firing,
       "top_P3": [(tag(r), r["p"]) for r in p3[:15]],
       "top": {e: [(tag(r), r["p"]) for r in sorted([r for r in G["rows"] if r["ef"] == e and r["p"]], key=lambda r: -r["p"])[:6]] for e in EFS},
       "S": [tag(r) for r in G["rows"] if r["ef"] == "S"],
       "n_filas": len(G["rows"]), "n_por_efecto": {e: sum(1 for r in G["rows"] if r["ef"] == e) for e in ("P1", "P2", "P3", "P4", "L", "N", "S")}}
json.dump(res, open(os.path.join(HERE, "resultados_prob_B.json"), "w"), indent=1, ensure_ascii=False)
# filas finales del caso geo, para variantes_B.py
json.dump({"H_h": H, "juntas": JUNTAS, "placa": pl, "PQ": G["PQ"], "tot": G["tot"],
           "rows": [{k: r.get(k) for k in ("blk", "ref", "modo", "ef", "lat", "fam", "lam", "frac", "cond_ef", "p")} for r in G["rows"]],
           "calc": [{k: c_.get(k) for k in ("ref", "modo", "ef", "p")} for c_ in G["calc"]]},
          open(os.path.join(HERE, "filas_B_geo.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: res[k] for k in ("tot", "A3_tot", "PQ", "juntas_p", "juntas_frac_P3", "mejoras", "piloto_placas_para_DPMO_250",
                                      "oportunidades_por_placa", "n_filas", "n_por_efecto", "top")}, indent=1, ensure_ascii=False))
print(verif["geo"])
