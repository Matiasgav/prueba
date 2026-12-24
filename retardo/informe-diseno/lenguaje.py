"""Vocabulario del informe de la revisión B: descripción centrada en el sistema.

La carga es un elemento calefactor resistivo (1–2 Ω) que el sistema alimenta con un pulso de
corriente al cumplirse el retardo. Este módulo traduce los nombres heredados del modelo de A3
(exportado en modelo_fmea_A3_export.json) al vocabulario del informe. Los números no cambian.
"""
import re

REGLAS = [
    # frases primero
    (r"temporizador, armado", "temporizador, habilitación"),
    (r"[Rr]etardo de armado", lambda m: m.group(0)[0] + "etardo de habilitación"),
    (r"# ---- armado", "# ---- habilitación"),
    (r"[Ll]azo de armado", lambda m: ("L" if m.group(0)[0] == "L" else "l") + "azo de habilitación"),
    (r"Liberación del armado", "Liberación de la habilitación"),
    (r"liberan el armado", "liberan la habilitación"),
    (r"Dañado por ESD en el armado", "Dañado por ESD en el ensamblado"),
    (r"proceso de armado", "proceso de ensamblado"),
    (r"placa armada", "placa ensamblada"),
    (r"perdidas en el armado", "perdidas en el ensamblado"),
    (r"Armado SMD", "Ensamblado SMD"),
    (r"armado U3", "habilitación U3"),
    (r"\barmado\b", "ensamblado"),
    (r"\bArmado\b", "Ensamblado"),
    (r"\barma antes\b", "habilita antes"),
    (r"\bARM\b", "HAB"),
    (r"FIRE_A", "ACT_A"), (r"FIRE_B", "ACT_B"),
    (r"camino de disparo", "camino de potencia"),
    (r"orden de disparo", "orden de accionamiento"),
    (r"juntas_camino_disparo", "juntas_camino_potencia"),
    (r"primer_disparo", "primer_accionamiento"),
    (r"No disparo temprano", "Sin accionamiento temprano"),
    (r"no disparo", "no accionamiento"),
    (r"no dispara\b", "no acciona"),
    (r"\bdispara\b", "acciona"),
    (r"\bdisparar\b", "accionar"),
    (r"\bdisparos\b", "accionamientos"),
    (r"\bdisparo\b", "accionamiento"),
    (r"\bDispara\b", "Acciona"),
    (r"abierto o disparado sin reponerse", "abierto o actuado sin reponerse"),
    (r"\bdisparado\b", "actuado"),
    (r"\bDisparo\b", "Accionamiento"),
    (r"estímulo ≥ all-fire", "estímulo ≥ mínimo de activación"),
    (r"[Aa]ll-fire", lambda m: ("E" if m.group(0)[0] == "A" else "e") + "stímulo mínimo de activación"),
    (r"no-fuego", "no activación"), (r"no-fire", "no activación"),
    (r"cables del iniciador", "cables del elemento calefactor"),
    (r"\biniciadores\b", "elementos calefactores"),
    (r"\biniciador\b", "elemento calefactor"),
    (r"\bIniciador\b", "Elemento calefactor"),
    (r"\btobera\b", "V30"), (r"\bTobera\b", "V30"),
    (r"\bgarganta\b", "V50"), (r"\bGarganta\b", "V50"),
]


def neutro(s):
    if not isinstance(s, str):
        return s
    for a, b in REGLAS:
        s = re.sub(a, b, s)
    return s


def neutro_obj(o):
    if isinstance(o, dict):
        return {neutro(k): neutro_obj(v) for k, v in o.items()}
    if isinstance(o, list):
        return [neutro_obj(v) for v in o]
    return neutro(o)


if __name__ == "__main__":
    import sys
    for f in sys.argv[1:]:
        t = open(f, encoding="utf-8").read()
        open(f, "w", encoding="utf-8").write(neutro(t))
        print("ok", f)
