"""Búsqueda exhaustiva de diseños: todas las combinaciones de los cambios cuantificados de disenos_B.py.

Pregunta: ¿los diseños A–D son óptimos, o hay combinaciones mejores con los mismos cambios y el mismo modelo?
Usa disenos_B.evaluar() sin modificarlo (costo a 1000 u por placa aceptada, P1–P4, J con los k del usuario, I²t de
peor caso a 55 s). Recorre:
  C_F: híbrido ZK / aluminio FK (AEC-Q200) / aluminio RST (uso general)
  habilitación: par Q5A–Q5B / Q5 simple / sin habilitación
  llaves: P-MOS alto + Q4 (V3) / dos N-MOS del lado bajo
  bloqueo de carga: sí / no;   protección de entrada (PTC + TVS): sí / no
  llaves dobles en paralelo: cualquier subconjunto de {Q2, Q1, Q4, Q_in} que exista en la combinación
Escribe optimizacion_B.json y tab_B_opt.tex.
"""
import itertools, json, os
import numpy as np
import disenos_B as D

HERE = os.path.dirname(os.path.abspath(__file__))
CF = {"ZK": None, "FK": "fk", "RST": "gen"}
HAB = {"par": None, "simple": D.c_q5_simple, "sin": D.c_sin_hab}
FILA = {"Q2": "Q2", "Q1": "Q1", "Q4": "Q4", "Q_in": "Q_in (llave de carga)"}

def combos():
    for cf, hab, bajo, bloq, prot in itertools.product(CF, HAB, (False, True), (True, False), (True, False)):
        disp = [q for q in ("Q2", "Q1", "Q4", "Q_in") if not (q == "Q4" and bajo) and not (q == "Q_in" and not bloq)]
        for n in range(len(disp) + 1):
            for par in itertools.combinations(disp, n):
                yield dict(cf=cf, hab=hab, llaves_bajo=bajo, bloqueo=bloq, proteccion=prot, paralelo=list(par))

def cambios(c):
    ch = []
    if CF[c["cf"]]:
        ch.append(lambda s, k=CF[c["cf"]]: D.c_cf(s, k))
    if HAB[c["hab"]]:
        ch.append(HAB[c["hab"]])
    if c["llaves_bajo"]:
        ch.append(D.c_llaves_bajo)
    if not c["bloqueo"]:
        ch.append(D.c_sin_umbral)
    if not c["proteccion"]:
        ch.append(D.c_sin_prot)
    for q in ("Q2", "Q1", "Q4", "Q_in"):          # mismo orden que D en disenos_B.py
        if q in c["paralelo"]:
            ch.append(lambda s, q=q: D.c_paralelo(s, q, FILA[q]))
    return ch

def evaluar(c):
    st = D.base()
    for f in cambios(c):
        f(st)
    ev = D.evaluar(st)
    return dict(c, costo=ev["costo_aceptada"], P=ev["P"], J=ev["esperado_usuario"], i2t_v50=ev["energia"]["V50"]["I2t_peor_A2ms"],
                consumo_max_uA=ev["consumo_max_uA"], riesgos=len(ev["riesgos_sin_cuantificar"]), requisitos_perdidos=ev["requisitos_que_no_cumple"])

def pareto(xs, f1, f2):
    """No dominados al minimizar f1 y f2."""
    xs = sorted(xs, key=lambda x: (f1(x), f2(x))); out = []; best = float("inf")
    for x in xs:
        if f2(x) < best - 1e-15:
            out.append(x); best = f2(x)
    return out

def nombre(c):
    p = [f"C_F {c['cf']}", {"par": "Q5 par", "simple": "Q5 simple", "sin": "sin habilitación"}[c["hab"]]]
    if c["llaves_bajo"]:
        p.append("llaves N lado bajo")
    if not c["bloqueo"]:
        p.append("sin bloqueo")
    if not c["proteccion"]:
        p.append("sin protección")
    if c["paralelo"]:
        p.append("paralelo " + "+".join(c["paralelo"]))
    return ", ".join(p)

if __name__ == "__main__":
    T = [evaluar(c) for c in combos()]
    # control: las combinaciones de V3, A–D y N2 (adoptado) reproducen disenos_B.json
    DB = json.load(open(os.path.join(HERE, "disenos_B.json")))
    ref = {"V3": dict(cf="ZK", hab="par", llaves_bajo=False, bloqueo=True, proteccion=True, paralelo=[]),
           "A": dict(cf="RST", hab="sin", llaves_bajo=True, bloqueo=False, proteccion=False, paralelo=[]),
           "A′": dict(cf="RST", hab="sin", llaves_bajo=True, bloqueo=True, proteccion=True, paralelo=[]),
           "B": dict(cf="RST", hab="simple", llaves_bajo=False, bloqueo=True, proteccion=True, paralelo=[]),
           "C": dict(cf="FK", hab="par", llaves_bajo=False, bloqueo=True, proteccion=True, paralelo=[]),
           "D": dict(cf="ZK", hab="par", llaves_bajo=False, bloqueo=True, proteccion=True, paralelo=["Q2", "Q1", "Q4", "Q_in"]),
           "N2": dict(cf="RST", hab="par", llaves_bajo=True, bloqueo=True, proteccion=True, paralelo=[])}
    for k, c in ref.items():
        x = next(t for t in T if all(t[a] == b for a, b in c.items()))
        assert abs(x["J"] - DB[k]["esperado_usuario"]) < 1e-9 and abs(x["costo"] - DB[k]["costo_aceptada"]) < 1e-9, k
        x["diseno"] = k
    # requisito del usuario (24/12/2026): pueden darse sub y sobretensiones → bloqueo y protección obligatorios
    ok = [t for t in T if t["bloqueo"] and t["proteccion"]]
    fr_J = pareto(ok, lambda x: x["costo"], lambda x: x["J"])
    fr_P3 = pareto(ok, lambda x: x["costo"], lambda x: x["P"]["P3"])
    # restricción adicional de diseño: sin llaves del lado bajo (riesgo no cuantificado: cables a V_CF bajo agua)
    ok2 = [t for t in ok if not t["llaves_bajo"]]
    fr_J2 = pareto(ok2, lambda x: x["costo"], lambda x: x["J"])
    for f in (fr_J, fr_P3, fr_J2):
        for x in f:
            x["nombre"] = nombre(x)
    def dominan(k):
        d = next(t for t in T if t.get("diseno") == k)
        return [t for t in ok if t["costo"] <= d["costo"] + 1e-12 and t["J"] < d["J"] - 1e-9 and t["P"]["P1"] <= d["P"]["P1"] * (1 + 1e-9)]
    dom = {k: sorted(dominan(k), key=lambda t: t["J"])[:3] for k in ref}
    for v in dom.values():
        for x in v:
            x["nombre"] = nombre(x)
    R = dict(n_combinaciones=len(T), n_con_bloqueo_y_proteccion=len(ok), frente_costo_J=fr_J, frente_costo_P3=fr_P3,
             frente_costo_J_sin_llaves_bajo=fr_J2, dominan_con_igual_o_mejor_P1=dom, todas=T)
    json.dump(R, open(os.path.join(HERE, "optimizacion_B.json"), "w"), indent=1, ensure_ascii=False)
    print(len(T), len(ok))
    for nm, f in (("frente costo-J", fr_J), ("frente costo-J sin lado bajo", fr_J2), ("frente costo-P3", fr_P3)):
        print("==", nm)
        for x in f:
            print(f"  {x['costo']:.3f} J {x['J']:.3f} P1 {x['P']['P1']:.2e} P3 {x['P']['P3']:.3e} I2t {x['i2t_v50']:.2f}  {x['nombre']}")
    for k, v in dom.items():
        print("== mejores que", k)
        for x in v:
            print(f"  {x['costo']:.3f} J {x['J']:.3f} P1 {x['P']['P1']:.2e} P3 {x['P']['P3']:.3e} I2t {x['i2t_v50']:.2f}  {x['nombre']}")

    # ---------------------------------------------------------------- tabla del informe: diseños actuales y candidatos nuevos
    def busca(**c):
        c.setdefault("paralelo", []); c.setdefault("bloqueo", True); c.setdefault("proteccion", True)
        return next(t for t in T if all(t[a] == b for a, b in c.items()))
    filas = [("A$'$", busca(cf="RST", hab="sin", llaves_bajo=True)),
             ("N1 = A$'$ + Q5 simple", busca(cf="RST", hab="simple", llaves_bajo=True)),
             ("N2 = A$'$ + Q5 par", busca(cf="RST", hab="par", llaves_bajo=True)),
             ("B", busca(cf="RST", hab="simple", llaves_bajo=False)),
             ("N4 = B con Q5 par", busca(cf="RST", hab="par", llaves_bajo=False)),
             ("C", busca(cf="FK", hab="par", llaves_bajo=False)),
             ("N3 = V3 con llaves N", busca(cf="ZK", hab="par", llaves_bajo=True)),
             ("V3", busca(cf="ZK", hab="par", llaves_bajo=False)),
             ("D", busca(cf="ZK", hab="par", llaves_bajo=False, paralelo=["Q2", "Q1", "Q4", "Q_in"]))]
    def c2(x, n=2):
        return f"{x:.{n}f}".replace(".", ",")
    def unoen(p):
        x = 1 / p
        if x >= 1e6:
            return "1 en " + f"{float(f'{x / 1e6:.3g}'):g}".replace(".", ",") + " mill."
        return "1 en " + f"{int(float(f'{x:.3g}')):,}".replace(",", "\\,")
    o = [r"\begin{tabular}{@{}llrrllrr@{}}", r"\toprule Diseño & $C_F$ / habilitación / llaves & Aceptada & $J$ & P1 & P3 & \Itt{} V50 & Pareto\\",
         r" & & (USD) & (USD) & & & (\Asms) & costo–$J$\\\midrule"]
    fr = {id(x) for x in fr_J}
    for nm, x in filas:
        conf = f"{x['cf']} / {dict(par='par', simple='simple', sin='no')[x['hab']]} / {'N bajo' if x['llaves_bajo'] else 'P alto + Q4'}"
        if x["paralelo"]:
            conf += " / dobles"
        o.append(f"{nm} & {conf} & {c2(x['costo'])} & {c2(x['J'])} & {unoen(x['P']['P1'])} & {unoen(x['P']['P3'])} & {c2(x['i2t_v50'])} & "
                 + ("sí" if id(x) in fr else "no") + r"\\")
    o.append(r"\bottomrule\end{tabular}")
    open(os.path.join(HERE, "tab_B_opt.tex"), "w").write("\n".join(o) + "\n")
    print("\n".join(o))
