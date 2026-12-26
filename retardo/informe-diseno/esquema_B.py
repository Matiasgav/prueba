"""Esquemático completo de la revisión B, en tres hojas.

Hoja 1: entrada, bloqueo de carga y almacenamiento. Hoja 2: alimentación del control, temporizador, DONE,
habilitación (par en serie Q5A–Q5B con R_H y C_H, y lazo J5). Hoja 3: llaves y elemento calefactor. Las redes con el mismo nombre (V_CF, VDD, WAKE, HAB,
AC_A, IN_B, K) están unidas. Las conexiones coinciden con la columna «red» de datos_placa.py.
En violeta: piezas nuevas o con valor cambiado respecto de A3.
Escribe las hojas de cada diseño (A3B.16), con el sufijo de la variante de la hoja:
  hoja 1: B_esq_entrada.png (V3), _N2 (N2, A′, B: RST), _N5 (RST y PTC MF-MSMF030), _C (FK), _D (Q_in doble), _A (sin bloqueo ni protección);
  hoja 2: B_esq_control.png (par Q5A–Q5B: V3, N2, C, D), _B (Q5 simple), _A (sin habilitación: A, A′);
  hoja 3: B_esq_llaves.png (P alto: V3, B, C), _D (llaves dobles), _N2 (N + N bajo: N2 y N5), _A (N + N bajo sin Q5: A, A′).
"""
import os
import schemdraw
import schemdraw.elements as elm

HERE = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.join(HERE, "figuras")
schemdraw.config(fontsize=10, lw=1.2)
NEW = "#6b4fa0"
K_ = "black"

def W(d, *pts, color=K_):
    for a, b in zip(pts[:-1], pts[1:]):
        d += elm.Line().endpoints(a, b).color(color)
def dot(d, p):
    d += elm.Dot().at(p)
def tag(d, p, name, loc="right"):
    d += elm.Dot(open=True).at(p).label(name, loc=loc, fontsize=10)
def gnd(d, p, drop=0.6):
    W(d, p, (p[0], p[1] - drop)); d += elm.Ground().at((p[0], p[1] - drop))
def part(d, e, a, b, lab, loc=None, color=K_, ofst=None):
    e = e.endpoints(a, b).color(color)
    if a[0] == b[0] and lab:          # vertical: rótulo al costado, centrado en altura
        d += e
        side = -1 if loc in ("left", "top") else 1
        d += elm.Label().at((a[0] + side * 0.55, (a[1] + b[1]) / 2)).label(
            lab, color=color, fontsize=9, halign="right" if side < 0 else "left", valign="center")
        return e
    kw = {}
    if loc: kw["loc"] = loc
    if ofst is not None: kw["ofst"] = ofst
    d += e.label(lab, color=color, fontsize=9, **kw)
    return e
def ictitle(d, ic, text):
    d += elm.Label().at((ic.center[0], ic.center[1])).label(text, fontsize=9, valign="center")

# ================================================================ hoja 1
def hoja1(archivo, cf_txt, cf_color=K_, bloqueo=True, proteccion=True, qin_doble=False, f1_txt=None):
  """Hoja 1. bloqueo=False: sin TL431, Q_in, divisor ni D6 (carga directa por R_s, diseño A). proteccion=False: sin F1 ni D3.
  qin_doble: Q_in y Q_inb en paralelo (D)."""
  with schemdraw.Drawing(file=os.path.join(FIG, archivo), dpi=220, show=False) as d:
    tag(d, (0, 9), "IN A", "left"); tag(d, (0, 0), "IN B", "left")
    if proteccion:
        part(d, elm.Fuse(), (0, 9), (3, 9), f1_txt or "F1 PTC\n30 V, 0,1 A", "top", NEW if f1_txt else K_)
    else:
        W(d, (0, 9), (3, 9))
    part(d, elm.Resistor(), (3, 9), (6, 9), "R_s 4,7 Ω\nanti-pulso", "top")
    dot(d, (6, 9)); d += elm.Label().at((6, 9.55)).label("AC_A", fontsize=9)
    W(d, (6, 9), (8, 9)); W(d, (0, 0), (8, 0))
    if proteccion:
        part(d, elm.Zener(), (8, 9), (8, 0), "D3\nSMBJ15CA\n(bidir.)", "bottom")
        dot(d, (8, 9)); dot(d, (8, 0))
    # puente
    A1, P, A2, M = (10, 4.5), (12, 6.5), (14, 4.5), (12, 2.5)
    for a, b in ((A1, P), (A2, P), (M, A1), (M, A2)):
        d += elm.Diode().endpoints(a, b)
    d += elm.Label().at((12, 4.5)).label("D1\nMB10S", fontsize=9)
    W(d, (8, 9), (10, 9), A1); W(d, (8, 0), (15.5, 0), (15.5, 4.5), A2)
    gnd(d, M, 0.5)
    if bloqueo:
        # V_R y Q_in
        W(d, P, (12, 9), (18, 9)); d += elm.Label().at((13.6, 9.5)).label("V_R", fontsize=9)
        q = elm.PFet().theta(90).at((18, 9)); d += q
        d += elm.Label().at((18.75, 8.1)).label("Q_in AO3401A", fontsize=9)
        W(d, q.drain, (30, 9)); d += elm.Label().at((24.5, 9.5)).label("V_CF", fontsize=10)
        if qin_doble:   # Q_inb en paralelo: mismas source, drain y gate (por arriba, sobre la red de gate)
            qb = elm.PFet().theta(90).at((18, 5.6)).color(NEW); d += qb
            d += elm.Label().at((18.75, 4.6)).label("Q_inb AO3401A\n(en paralelo con Q_in)", fontsize=9, color=NEW)
            W(d, (17, 9), (17, 5.6), qb.source, color=NEW); dot(d, (17, 9))
            W(d, qb.drain, (22.5, qb.drain[1]), (22.5, 9), color=NEW); dot(d, (22.5, 9))
            W(d, qb.gate, (qb.gate[0], 7.6), (16.5, 7.6), (16.5, 12), color=NEW); dot(d, (16.5, 12))
            d += elm.Label().at((17.2, 7.2)).label("gate", fontsize=8, color=NEW)
        tag(d, (30, 9), "V_CF")
        # red de gate
        dot(d, (16, 9))
        part(d, elm.Resistor(), (16, 9), (16, 12), "R_GS\n3,3 kΩ", "left")
        W(d, (16, 12), (18.75, 12), q.gate); dot(d, (18.75, 12))
        part(d, elm.Resistor(), (18.75, 12), (22.5, 12), "R_G 3,3 kΩ", "top")
        tag(d, (22.5, 12), "K (de U_in)")
    else:
        W(d, P, (12, 9), (30, 9), color=NEW); d += elm.Label().at((20, 9.5)).label("V_CF (carga directa por R_s, sin bloqueo)", fontsize=9, color=NEW)
        tag(d, (30, 9), "V_CF")
    # almacenamiento
    for x in (24, 27):
        dot(d, (x, 9))
    part(d, elm.Capacitor(polar=True), (24, 9), (24, 6), cf_txt, "bottom", cf_color)
    gnd(d, (24, 6), 0.4)
    part(d, elm.Resistor(), (27, 9), (27, 6), "R_bleed\n10 MΩ", "bottom")
    gnd(d, (27, 6), 0.4)
    if not bloqueo:
        return
    # sensado aislado (redes por nombre)
    ox = 33
    tag(d, (ox, 12), "AC_A", "left"); tag(d, (ox, 9.5), "IN B", "left")
    part(d, elm.Diode(), (ox, 12), (ox + 3, 12), "D6a", "top", NEW)
    part(d, elm.Diode(), (ox, 9.5), (ox + 3, 9.5), "D6b  (D6 = BAV70)", "bottom", NEW)
    W(d, (ox + 3, 9.5), (ox + 3, 12), color=NEW); dot(d, (ox + 3, 12))
    W(d, (ox + 3, 12), (ox + 5, 12)); d += elm.Label().at((ox + 4, 12.5)).label("V_SEN", fontsize=9)
    part(d, elm.Resistor(), (ox + 5, 12), (ox + 5, 8.5), "R_U1\n24,9 kΩ 1 %", "left", NEW)
    dot(d, (ox + 5, 8.5))
    part(d, elm.Resistor(), (ox + 5, 8.5), (ox + 5, 5), "R_U2\n10,0 kΩ 1 %", "left", NEW)
    gnd(d, (ox + 5, 5), 0.4)
    u = elm.Ic(pins=[elm.IcPin(name="REF", side="left"), elm.IcPin(name="K", side="top"), elm.IcPin(name="A", side="bottom")],
               size=(2.4, 2.0), label="").right().anchor("REF").at((ox + 7, 8.5))
    d += u
    d += elm.Label().at((u.center[0] + 2.3, u.center[1])).label("U_in\nTL431B", fontsize=9)
    W(d, (ox + 5, 8.5), u.REF)
    W(d, u.K, (u.K[0], 12)); tag(d, (u.K[0], 12), "K")
    gnd(d, u.A, 0.4)
    d += elm.Label().at((ox + 5.5, 2.6)).label("Umbral de línea ≈ 2,495 V × 3,49 + I_REF·R_U1 + 0,95 V ≈ 9,7 V (9,23–10,22 V)", fontsize=9)

RST = "C_F\n470 µF 25 V\nRST470UF25V032"
hoja1("B_esq_entrada.png", "C_F\n470 µF 25 V\nEEHZK1E471P")                       # V3
hoja1("B_esq_entrada_N2.png", RST, NEW)                                           # N2, A′ y B
hoja1("B_esq_entrada_C.png", "C_F\n470 µF 25 V\nEEEFK1E471P (AEC-Q200)", NEW)     # C
hoja1("B_esq_entrada_D.png", "C_F\n470 µF 25 V\nEEHZK1E471P", qin_doble=True)     # D
hoja1("B_esq_entrada_A.png", RST, NEW, bloqueo=False, proteccion=False)           # A
hoja1("B_esq_entrada_N5.png", RST, NEW, f1_txt="F1 MF-MSMF030-2\n30 V, 0,3 A, ≤ 3 Ω")   # N5 (vigente)

# ================================================================ hoja 2
def hoja2(archivo, hab="par"):
  """Hoja 2. hab: «par» (Q5A–Q5B, V3), «simple» (Q5, R_H 1,2 MΩ, B) o «no» (sin retardo de habilitación, A y A′)."""
  with schemdraw.Drawing(file=os.path.join(FIG, archivo), dpi=220, show=False) as d:
      tag(d, (0, 10), "V_CF", "left")
      part(d, elm.Resistor(), (0, 10), (3, 10), "R_D2 100 Ω", "top")
      part(d, elm.Diode(), (3, 10), (6, 10), "D2 BAS116H", "top")
      dot(d, (7, 10)); W(d, (6, 10), (8.5, 10))
      d += elm.Label().at((7.4, 10.5)).label("V_LOC", fontsize=9)
      part(d, elm.Capacitor(), (7, 10), (7, 7), "C_loc\n10 µF", "left"); gnd(d, (7, 7), 0.4)
      u2 = elm.Ic(pins=[elm.IcPin(name="VIN", side="left"), elm.IcPin(name="VOUT", side="right"), elm.IcPin(name="GND", side="bottom")],
                  size=(3.4, 2.4), label="").right().anchor("VIN").at((8.5, 10))
      d += u2
      d += elm.Label().at((u2.center[0], u2.center[1] + 1.7)).label("U2 HT7533-1", fontsize=9)
      gnd(d, u2.GND, 0.4)
      W(d, u2.VOUT, (29, 10)); d += elm.Label().at((14.2, 10.5)).label("VDD 3,3 V", fontsize=10)
      for x, lab, kind in ((13, "C4\n1 µF", "c"), (15.5, "C5\n100 nF", "c"), (18, "D5\n4,7 V", "z"), (20.5, "C_U4\n100 nF", "c")):
          dot(d, (x, 10))
          if kind == "z":
              part(d, elm.Zener(), (x, 7), (x, 10), lab, "right")
          else:
              part(d, elm.Capacitor(), (x, 10), (x, 7), lab, "right")
          gnd(d, (x, 7), 0.4)
      dot(d, (23, 10))
      part(d, elm.Resistor(), (23, 10), (23, 7), "R_DN\n1 MΩ", "right", NEW); dot(d, (23, 7))
      part(d, elm.Capacitor(), (23, 7), (23, 4), "C_DN\n4,7 µF", "right", NEW); gnd(d, (23, 4), 0.4)
      u4 = elm.Ic(pins=[elm.IcPin(name="DELAY", pin="3", side="left", slot="1/3"), elm.IcPin(name="DONE", pin="4", side="left", slot="2/3"),
                        elm.IcPin(name="VDD", pin="1", side="left", slot="3/3"),
                        elm.IcPin(name="RSTn", pin="6", side="right", slot="1/2"), elm.IcPin(name="WAKE", pin="5", side="right", slot="2/2"),
                        elm.IcPin(name="GND", pin="2", side="bottom")],
                  size=(4.6, 4.0), label="").right().anchor("VDD").at((29, 10))
      d += u4
      d += elm.Label().at((u4.center[0], u4.center[1] + 2.5)).label("U4 TPL5010", fontsize=9)
      W(d, (23, 7), (25.5, 7), (25.5, u4.DONE[1]), u4.DONE, color=NEW)
      dl = (27.3, u4.DELAY[1]); W(d, u4.DELAY, dl)
      part(d, elm.Resistor(), dl, (dl[0], dl[1] - 3), "R_T 0,1 %\n16,7 kΩ (30 s)\n20,5 kΩ (50 s)", "left", NEW)
      gnd(d, (dl[0], dl[1] - 3), 0.3)
      gnd(d, u4.GND, 0.4)
      d += elm.NoConnect().at(u4.RSTn)
      W(d, u4.WAKE, (u4.WAKE[0] + 1.5, u4.WAKE[1])); tag(d, (u4.WAKE[0] + 1.5, u4.WAKE[1]), "WAKE")
      if hab != "no":
          # retardo de habilitación discreto: C_H de VDD a N_H, R_H de N_H a masa, Q5 mantiene HAB a masa
          dot(d, (27, 10)); W(d, (27, 10), (27, 13.5), (40, 13.5))
          part(d, elm.Capacitor(), (40, 13.5), (40, 10.5), "C_H\n10 µF", "left", NEW)
          nh = (40, 10.5); dot(d, nh)
          d += elm.Label().at((40.9, 11.0)).label("N_H", fontsize=9, color=NEW)
          part(d, elm.Resistor(), nh, (40, 7.0), "R_H\n1,3 MΩ" if hab == "par" else "R_H\n1,2 MΩ", "left", NEW); gnd(d, (40, 7.0), 0.4)
          q5 = elm.NFet().right().reverse().anchor("drain").at((44.5, 12.5)); d += q5
          gx = 42.5
          W(d, nh, (gx, nh[1]), color=NEW); dot(d, (gx, nh[1]))
          W(d, (gx, nh[1]), (gx, q5.gate[1]), q5.gate, color=NEW)
      if hab == "par":
          # V3 (A3B.10): par en serie Q5A (arriba) y Q5B (abajo), gates juntas en N_H
          ns = (q5.source[0], q5.source[1] - 0.5); W(d, q5.source, ns, color=NEW); dot(d, ns)
          d += elm.Label().at((ns[0] + 0.9, ns[1])).label("N_S5", fontsize=9, color=NEW)
          q5b = elm.NFet().right().reverse().anchor("drain").at((ns[0], ns[1] - 0.5)); d += q5b
          W(d, ns, q5b.drain, color=NEW)
          W(d, (gx, nh[1]), (gx, q5b.gate[1]), q5b.gate, color=NEW)
          d += elm.Label().at((q5.center[0] + 1.6, q5.center[1])).label("Q5A\nAO3400A", fontsize=9, color=NEW)
          d += elm.Label().at((q5b.center[0] + 1.6, q5b.center[1])).label("Q5B\nAO3400A", fontsize=9, color=NEW)
          gnd(d, q5b.source, 0.4)
      elif hab == "simple":
          d += elm.Label().at((q5.center[0] + 1.6, q5.center[1])).label("Q5\nAO3400A", fontsize=9, color=NEW)
          gnd(d, q5.source, 0.4)
      else:
          q5 = type("p", (), {"drain": (44.5, 12.5)})
          d += elm.Label().at((44.5, 9.5)).label("sin retardo de habilitación:\nHAB solo queda a masa\npor el lazo J5", fontsize=9, color=NEW)
      ax_ = (q5.drain[0], q5.drain[1] + 1.0)
      if hab != "no":
          W(d, q5.drain, ax_); dot(d, ax_)
      W(d, ax_, (ax_[0], ax_[1] + 2.0)); tag(d, (ax_[0], ax_[1] + 2.0), "HAB (gate de Q2)")
      part(d, elm.Resistor(), ax_, (ax_[0] + 4.5, ax_[1]), "R_L 100 Ω", "bottom")
      j5 = (ax_[0] + 4.5, ax_[1])
      d += elm.Dot(open=True).at(j5).label("J5", loc="top", fontsize=9)
      rd = "#b3261e"
      for a, b in ((j5, (j5[0] + 1.5, j5[1])), ((j5[0] + 1.5, j5[1]), (j5[0] + 1.5, j5[1] - 3)), ((j5[0] + 1.5, j5[1] - 3), (j5[0], j5[1] - 3))):
          d += elm.Line().endpoints(a, b).linestyle("--").color(rd)
      d += elm.Dot(open=True).at((j5[0], j5[1] - 3))
      gnd(d, (j5[0], j5[1] - 3), 0.4)
      d += elm.Label().at((j5[0] + 1.0, j5[1] - 4.9)).label("lazo de habilitación:\nse abre por la\ncondición externa", fontsize=8, color=rd)

hoja2("B_esq_control.png")                    # V3, N2, C, D
hoja2("B_esq_control_B.png", "simple")        # B
hoja2("B_esq_control_A.png", "no")            # A, A′

# ================================================================ hoja 3
def paralelo(d, q, dx, tipo, nombre, gate_y, via, lab_dx=2.0, lab_dy=0.0):
    """Segunda pieza en paralelo con q (D): misma orientación, desplazada dx; une drain con drain, source con source y
    gate con gate. La gate se lleva por la altura «via», por encima o por debajo de q; los cruces sin punto no se conectan."""
    e = (elm.PFet() if tipo == "P" else elm.NFet()).right().reverse().anchor("drain").at((q.drain[0] + dx, q.drain[1])).color(NEW)
    d += e
    d += elm.Label().at((e.center[0] + lab_dx, e.center[1] + lab_dy)).label(nombre + "\n(en paralelo)", fontsize=9, color=NEW)
    W(d, q.drain, e.drain, color=NEW); dot(d, q.drain)
    W(d, q.source, e.source, color=NEW); dot(d, q.source)
    gx = e.gate[0] - 0.5; hx = q.gate[0] - 0.6
    W(d, e.gate, (gx, gate_y), (gx, via), (hx, via), (hx, gate_y), color=NEW); dot(d, (hx, gate_y))

def hoja3_alto(archivo, doble=False):
  """Hoja 3 con Q1 P-MOS del lado alto mandada por Q4 (V3, B, C). doble=True: Q1, Q4 y Q2 con una segunda pieza en paralelo (D)."""
  with schemdraw.Drawing(file=os.path.join(FIG, archivo), dpi=220, show=False) as d:
      tag(d, (0, 15), "V_CF", "left"); W(d, (0, 15), (16, 15))
      q1 = elm.PFet().right().reverse().anchor("source").at((16, 15)); d += q1
      d += elm.Label().at((18.0, q1.center[1])).label("Q1 AO3401A", fontsize=9)
      W(d, q1.gate, (13, q1.gate[1]), (13, 11)); W(d, (5, 11), (13, 11))
      d += elm.Label().at((12.5, 10.5)).label("G1", fontsize=9)
      for x in (6, 8.5, 11):
          dot(d, (x, 15)); dot(d, (x, 11))
      part(d, elm.Capacitor(), (6, 15), (6, 11), "C8\n4,7 nF", "left")
      part(d, elm.Zener(), (8.5, 11), (8.5, 15), "DZ\n10 V", "left")
      part(d, elm.Resistor(), (11, 15), (11, 11), "R7\n100 kΩ", "left", NEW)
      W(d, (5, 11), (6, 11))
      dot(d, (12, 11))
      part(d, elm.Resistor(), (12, 11), (12, 8), "R8 10 kΩ", "right", NEW)
      q4 = elm.NFet().right().reverse().anchor("drain").at((12, 8)); d += q4
      d += elm.Label().at((13.0, q4.center[1] + 1.4) if doble else (14.0, q4.center[1])).label("Q4\nAO3400A", fontsize=9)
      gnd(d, q4.source, 0.4)
      g4 = (9, q4.gate[1]); W(d, q4.gate, g4); dot(d, g4)
      part(d, elm.Resistor(), (5.5, g4[1]), g4, "R11 1 kΩ", "top"); tag(d, (5.5, g4[1]), "WAKE", "left")
      part(d, elm.Resistor(), g4, (9, g4[1] - 2.6), "R10\n100 kΩ", "left"); gnd(d, (9, g4[1] - 2.6), 0.3)
      # elemento calefactor y Q2
      lp = (16, q1.drain[1] - 0.6); W(d, q1.drain, lp)
      d += elm.Dot(open=True).at(lp).label("J4 LOAD+", loc="right", fontsize=9)
      lm = (16, lp[1] - 3.2)
      part(d, elm.Resistor(), lp, lm, "R_E\nelemento\ncalefactor\n1–2 Ω", "left", "#b3261e")
      d += elm.Dot(open=True).at(lm).label("J4 LOAD−", loc="right", fontsize=9)
      W(d, lm, (16, 2.5))
      q2 = elm.NFet().right().reverse().anchor("drain").at((16, 2.5)); d += q2
      d += elm.Label().at((18.0, q2.center[1])).label("Q2 AO3400A", fontsize=9)
      gnd(d, q2.source, 0.4)
      ya = q2.gate[1]
      W(d, q2.gate, (12, ya)); dot(d, (13.5, ya)); dot(d, (12, ya))
      part(d, elm.Resistor(), (9, ya), (12, ya), "R9 1 kΩ", "top"); dot(d, (9, ya))
      part(d, elm.Resistor(), (6, ya), (9, ya), "R12 10 kΩ", "top"); tag(d, (6, ya), "WAKE", "left")
      part(d, elm.Resistor(), (12, ya), (12, ya - 3), "R6\n100 kΩ", "left"); gnd(d, (12, ya - 3), 0.3)
      part(d, elm.Capacitor(), (13.5, ya), (13.5, ya - 3), "C9\n4,7 nF", "right"); gnd(d, (13.5, ya - 3), 0.3)
      W(d, (13.5, ya), (13.5, ya + 1.4)); tag(d, (13.5, ya + 1.4), "HAB (a Q5 y R_L)", "left")
      if doble:
          paralelo(d, q1, 5.0, "P", "Q1b AO3401A", gate_y=q1.gate[1], via=16.2)
          paralelo(d, q4, 3.0, "N", "Q4b AO3400A", gate_y=q4.gate[1], via=q4.source[1] - 0.3, lab_dx=-0.6, lab_dy=-1.5)
          paralelo(d, q2, 5.0, "N", "Q2b AO3400A", gate_y=q2.gate[1], via=q2.drain[1] + 0.6)

hoja3_alto("B_esq_llaves.png")                 # V3, B, C
hoja3_alto("B_esq_llaves_D.png", doble=True)   # D

# ================================================================ hoja 3 de N2 (diseño adoptado, A3B.15)
# Dos N-MOS en serie del lado bajo: el elemento queda entre V_CF y LOAD−; Q1 (G1 desde WAKE por R11, R10 a masa) arriba,
# Q2 (HAB) abajo. Sin Q4, R7, R8, DZ ni C8. Redes como en la columna «red» de disenos_B.c_llaves_bajo.
def hoja3_bajo(archivo, hab_txt="HAB (a Q5 y R_L)"):
  with schemdraw.Drawing(file=os.path.join(FIG, archivo), dpi=220, show=False) as d:
      tag(d, (0, 15), "V_CF", "left"); W(d, (0, 15), (16, 15))
      lp = (16, 14.4); W(d, (16, 15), lp)
      d += elm.Dot(open=True).at(lp).label("J4 LOAD+ (V_CF)", loc="right", fontsize=9)
      lm = (16, lp[1] - 3.2)
      part(d, elm.Resistor(), lp, lm, "R_E\nelemento\ncalefactor\n1–2 Ω", "left", "#b3261e")
      d += elm.Dot(open=True).at(lm).label("J4 LOAD−", loc="right", fontsize=9)
      W(d, lm, (16, 9.5))
      q1 = elm.NFet().right().reverse().anchor("drain").at((16, 9.5)).color(NEW); d += q1
      d += elm.Label().at((18.2, q1.center[1])).label("Q1 AO3400A", fontsize=9, color=NEW)
      g1 = (12, q1.gate[1]); W(d, q1.gate, g1); dot(d, g1)
      d += elm.Label().at((12.6, g1[1] + 0.45)).label("G1", fontsize=9)
      part(d, elm.Resistor(), (8.5, g1[1]), g1, "R11 1 kΩ", "top", NEW); tag(d, (8.5, g1[1]), "WAKE", "left")
      part(d, elm.Resistor(), g1, (12, g1[1] - 2.6), "R10\n100 kΩ", "left", NEW); gnd(d, (12, g1[1] - 2.6), 0.3)
      W(d, q1.source, (16, 2.5)); d += elm.Label().at((16.7, (q1.source[1] + 2.5) / 2)).label("N_Q", fontsize=9)
      q2 = elm.NFet().right().reverse().anchor("drain").at((16, 2.5)); d += q2
      d += elm.Label().at((18.0, q2.center[1])).label("Q2 AO3400A", fontsize=9)
      gnd(d, q2.source, 0.4)
      ya = q2.gate[1]
      W(d, q2.gate, (12, ya)); dot(d, (13.5, ya)); dot(d, (12, ya))
      part(d, elm.Resistor(), (9, ya), (12, ya), "R9 1 kΩ", "top"); dot(d, (9, ya))
      part(d, elm.Resistor(), (6, ya), (9, ya), "R12 10 kΩ", "top"); tag(d, (6, ya), "WAKE", "left")
      part(d, elm.Resistor(), (12, ya), (12, ya - 3), "R6\n100 kΩ", "left"); gnd(d, (12, ya - 3), 0.3)
      part(d, elm.Capacitor(), (13.5, ya), (13.5, ya - 3), "C9\n4,7 nF", "right"); gnd(d, (13.5, ya - 3), 0.3)
      W(d, (13.5, ya), (13.5, ya + 1.4)); tag(d, (13.5, ya + 1.4), hab_txt, "left")

hoja3_bajo("B_esq_llaves_N2.png")                          # N2
hoja3_bajo("B_esq_llaves_A.png", "HAB (a R_L; sin Q5)")    # A y A′

# ================================================================ hoja 1 de N6, N7 y N8 (A3B.19, consigna C1), en dos partes
def hoja1_c1(archivo, cf_txt, f1=False, dos_cf=False, rgs="3,3 kΩ"):
  """Hoja 1a, potencia: puente directo, Q_in de 60 V, (F1 y) R_s después de Q_in, C_F. La gate va a G_Q (hoja 1b)."""
  N = NEW
  with schemdraw.Drawing(file=os.path.join(FIG, archivo), dpi=220, show=False) as d:
    tag(d, (0, 9), "IN A", "left"); tag(d, (0, 0), "IN B", "left")
    A1, P, A2, M = (3, 4.5), (5, 6.5), (7, 4.5), (5, 2.5)
    for a, b in ((A1, P), (A2, P), (M, A1), (M, A2)):
        d += elm.Diode().endpoints(a, b)
    d += elm.Label().at((5, 4.5)).label("D1\nMB10S", fontsize=9)
    W(d, (0, 9), (1.5, 9), (1.5, 4.5), A1); W(d, (0, 0), (8.5, 0), (8.5, 4.5), A2)
    gnd(d, M, 0.5)
    W(d, P, (5, 9), (11, 9)); d += elm.Label().at((6.3, 9.5)).label("V_R", fontsize=9)
    q = elm.PFet().theta(90).at((11, 9)).color(N); d += q
    d += elm.Label().at((12.3, 7.6)).label("Q_in PJM2309PSA\n60 V, V_GS ±20 V", fontsize=9, color=N)
    x = q.drain[0]
    W(d, (x, 9), (x + 1, 9)); x += 1; d += elm.Label().at((x - 0.3, 9.5)).label("N_QD", fontsize=8)
    if f1:
        part(d, elm.Fuse(), (x, 9), (x + 3.5, 9), "F1 JK-mSMD030-60\n60 V, 0,3 A", "top", N); x += 3.5
    part(d, elm.Resistor(), (x, 9), (x + 3, 9), "R_s 4,7 Ω\nanti-pulso", "top"); x += 3
    xe = x + (11 if dos_cf else 8)
    W(d, (x, 9), (xe, 9)); d += elm.Label().at((x + 1.0, 9.5)).label("V_CF", fontsize=10)
    xc = x + 2
    dot(d, (xc, 9)); part(d, elm.Capacitor(polar=True), (xc, 9), (xc, 6), cf_txt, "right", N); gnd(d, (xc, 6), 0.4)
    if dos_cf:
        dot(d, (xc + 3.5, 9)); part(d, elm.Capacitor(polar=True), (xc + 3.5, 9), (xc + 3.5, 6), "C_Fb\n(igual)", "right", N); gnd(d, (xc + 3.5, 6), 0.4)
    xb = xc + (7 if dos_cf else 3.5)
    dot(d, (xb, 9)); part(d, elm.Resistor(), (xb, 9), (xb, 6), "R_bleed\n10 MΩ", "right"); gnd(d, (xb, 6), 0.4)
    tag(d, (xe, 9), "V_CF (hojas 2 y 3)")
    dot(d, (9, 9))
    part(d, elm.Resistor(), (9, 9), (9, 12.5), "R_GS\n" + rgs, "left")
    W(d, (9, 12.5), (q.gate[0], 12.5), q.gate); dot(d, (q.gate[0], 12.5))
    d += elm.Label().at((q.gate[0] + 0.7, 12.95)).label("G_IN", fontsize=8)
    part(d, elm.Resistor(), (q.gate[0], 12.5), (q.gate[0] + 4, 12.5), "R_G 3,3 kΩ", "top")
    tag(d, (q.gate[0] + 4, 12.5), "G_Q (hoja 1b)")
    tag(d, (0, 15.5), "IN A", "left"); tag(d, (0, 14.2), "IN B", "left")
    part(d, elm.Diode(), (0, 15.5), (3, 15.5), "D6a", "top")
    part(d, elm.Diode(), (0, 14.2), (3, 14.2), "D6b   (D6 = BAV70, sensado en la línea)", "bottom")
    W(d, (3, 14.2), (3, 15.5)); dot(d, (3, 15.5)); W(d, (3, 15.5), (5, 15.5)); tag(d, (5, 15.5), "V_SEN (hoja 1b)")

def hoja1b_c1(archivo, r_u1="24,9 kΩ 1 %", c_ref="100 nF", deb=False, ruh=False, zov="D_ov BZT52C20\n18,8–21,2 V"):
  """Hoja 1b: umbral de subtensión (divisor, C_REF, TL431), cascodo Q_c y bloqueo de sobretensión (D_ov, Q_ov, R_hy)."""
  N = NEW
  with schemdraw.Drawing(file=os.path.join(FIG, archivo), dpi=220, show=False) as d:
    Y = 13
    tag(d, (0, Y), "V_SEN", "left"); W(d, (0, Y), (24, Y))
    part(d, elm.Resistor(), (2, Y), (2, 8), "R_U1\n" + r_u1, "left", N); dot(d, (2, Y)); dot(d, (2, 8))
    part(d, elm.Resistor(), (2, 8), (2, 4), "R_U2\n10,0 kΩ 1 %", "left"); gnd(d, (2, 4), 0.4)
    W(d, (2, 8), (5, 8)); dot(d, (5, 8)); d += elm.Label().at((3.0, 7.6)).label("REF", fontsize=8)
    if ruh:     # N7–N9: histéresis de subtensión, de N_QD (drain de Q_in) a REF
        dot(d, (3.6, 8)); part(d, elm.Resistor(), (3.6, 8), (3.6, 11.4), "R_UH\n1 MΩ", "right", N); tag(d, (3.6, 11.4), "N_QD (hoja 1a)", "right")
    part(d, elm.Capacitor(), (5, 8), (5, 4), "C_REF\n" + c_ref, "right", N); gnd(d, (5, 4), 0.4)
    u = elm.Ic(pins=[elm.IcPin(name="REF", side="left"), elm.IcPin(name="K", side="top"), elm.IcPin(name="A", side="bottom")],
               size=(2.0, 1.8), label="").right().anchor("REF").at((8, 8)); d += u
    W(d, (5, 8), u.REF)
    d += elm.Label().at((u.center[0], u.center[1] - 1.8)).label("U_in TL431B", fontsize=9)
    gnd(d, u.A, 0.4)
    kx = u.K[0]
    qc = elm.BjtNpn(circle=True).theta(0).anchor("emitter").at((kx, u.K[1] + 0.8)).color(N); d += qc
    W(d, u.K, qc.emitter); d += elm.Label().at((kx + 0.6, u.K[1] + 0.4)).label("N_K", fontsize=8)
    d += elm.Label().at((kx + 2.0, qc.center[1])).label("Q_c BC846B\n(cascodo)", fontsize=9, color=N)
    W(d, qc.collector, (qc.collector[0], 11.6)); tag(d, (qc.collector[0], 11.6), "G_Q", "right")
    W(d, qc.base, (qc.base[0] - 0.8, qc.base[1]), color=N); tag(d, (qc.base[0] - 0.8, qc.base[1]), "N_CB", "left")
    if deb:     # N9: D_eb (BAV70, ánodos unidos) de N_K a N_CB
        ym = (u.K[1] + qc.emitter[1]) / 2; dot(d, (kx, ym))
        part(d, elm.Diode(), (kx, ym), (kx + 2.4, ym), "D_eb BAV70\n(ánodos unidos)", "bottom", N)
        tag(d, (kx + 2.4, ym), "N_CB", "right")
    xr = 14.5
    dot(d, (xr, Y)); part(d, elm.Resistor(), (xr, Y), (xr, 9.6), "R_cb\n100 kΩ", "right", N); tag(d, (xr, 9.6), "N_CB", "right")
    qo = elm.BjtNpn(circle=True).theta(0).anchor("base").at((25, 6)).color(N); d += qo
    W(d, qo.collector, (qo.collector[0], 8.2)); tag(d, (qo.collector[0], 8.2), "N_CB", "right")
    gnd(d, qo.emitter, 0.4)
    d += elm.Label().at((qo.center[0] + 1.6, qo.center[1])).label("Q_ov\nBC846B", fontsize=9, color=N)
    yob = 6
    W(d, (13, yob), qo.base, color=N); dot(d, (16, yob)); dot(d, (19, yob)); dot(d, (22, yob))
    d += elm.Label().at((23.2, yob + 0.35)).label("N_OB", fontsize=8)
    part(d, elm.Resistor(), (22, yob), (22, yob - 3.3), "R_be\n10 kΩ", "right", N); gnd(d, (22, yob - 3.3), 0.4)
    dot(d, (19, Y))
    part(d, elm.Zener(), (19, 9.6), (19, Y), zov, "right", N)
    part(d, elm.Resistor(), (19, 9.6), (19, yob), "R_z 10 kΩ", "right", N)
    part(d, elm.Resistor(), (16, yob), (13, yob), "R_hy 1 MΩ\n(histéresis)", "bottom", N)
    tag(d, (13, yob), "G_Q", "left")
    d += elm.Label().at((12, 0.6)).label("Subtensión: Q_in conduce si V_REF > 2,495 V (línea ≈ 2,495 V·(1 + R_U1/R_U2) + caídas de D6 y D1); "
                                          "C_REF estabiliza el lazo y retarda la habilitación" + ("; R_UH da histéresis (cierre de golpe)." if ruh else "."), fontsize=9)
    d += elm.Label().at((12, -0.2)).label("Sobretensión: D_ov conduce, Q_ov satura, Q_c se corta (el TL431 deja de tirar de G_Q) "
                                           "y Q_in se abre; R_hy lo traba. Q_c limita además V_KA del TL431.", fontsize=9)

RVT = "C_F\n470 µF 25 V\nKNSCHA RVT\n225RV0038"
hoja1_c1("B_esq_entrada_N6.png", RVT, dos_cf=True); hoja1b_c1("B_esq_umbral_N6.png")
hoja1_c1("B_esq_entrada_N7.png", RVT, f1=True);     hoja1b_c1("B_esq_umbral_N7.png", "35,7 kΩ 1 %", "1 µF")
hoja1_c1("B_esq_entrada_N8.png", RVT);              hoja1b_c1("B_esq_umbral_N8.png", "35,7 kΩ 1 %", "1 µF")
hoja1b_c1("B_esq_umbral_N9.png", "35,7 kΩ 1 %", "1 µF", deb=True)     # N9: hoja 1a igual a N8
hoja1_c1("B_esq_entrada_N10.png", RVT, dos_cf=True, rgs="10 kΩ")
hoja1b_c1("B_esq_umbral_N10.png", "21,5 kΩ 1 %", "100 nF", zov="D_ov BZT52C22\n20,8–23,3 V")   # N10: hoja 1a igual a N6
