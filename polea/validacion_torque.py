#!/usr/bin/env python3
"""
Validación a 0,3 N·m de la polea XL 7 dientes impresa en PETG.

Cada supuesto está marcado con [S]. Los valores de material del PETG
impreso son conservadores y varían mucho con la impresora y los parámetros.
"""
import math

T = 0.30                 # N·m, par a transmitir
N, p = 7, 5.08
Dp = N * p / math.pi     # 11,319 mm
r_p = Dp / 2 / 1000
wrap = math.radians(170)
theta_p = 2 * math.pi / N
teeth_mesh = 3

print(f"Dp = {Dp:.3f} mm")
Fe = T / r_p
print(f"1) Tensión efectiva Fe = T / (Dp/2) = {Fe:.1f} N\n")

# ---------------------------------------------------------------- correa
# [S] tensión de trabajo de correa XL de neopreno: 125 N por 25,4 mm de ancho
#     (hoja de datos de un fabricante de correas XL de neopreno).
# [S] factor por dientes engranados (convención de catálogo): 6 o más -> 1,0;
#     5 -> 0,8; 4 -> 0,6; 3 -> 0,4.
TA_PER_MM = 125 / 25.4
K_TIM = 0.4
print("2) Correa (capacidad de catálogo, vida larga)")
for name, b in (("1/4\"", 6.35), ("3/8\"", 9.53), ("17 mm", 17.0)):
    Ta = TA_PER_MM * b
    print(f"   {name}: tensión de trabajo {Ta:.0f} N; con 3 dientes {Ta*K_TIM:.0f} N "
          f"-> Fe/capacidad = {Fe/Ta:.1f}x a {Fe/(Ta*K_TIM):.1f}x")
print()

# ------------------------------------------------- carga por diente y PETG
# [S] reparto desigual: el diente más cargado lleva el 50 % de Fe.
F_tooth = 0.5 * Fe
t_root = 2.33            # ancho del diente de la polea a r = 4,0 mm (del modelo)
h_arm = 0.9              # brazo: del fondo (r 3,88) al centro de contacto (r ~4,8)
flank = 1.3              # altura de flanco en contacto
SIG_PETG = 10.0          # [S] tensión admisible PETG impreso para 24 h (creep), MPa
print(f"3) Diente de la polea en PETG (diente más cargado: {F_tooth:.1f} N)")
for name, b in (("1/4\"", 6.35), ("3/8\"", 9.53), ("17 mm", 17.0)):
    sig = 6 * F_tooth * h_arm / (b * t_root ** 2)
    tau = 1.5 * F_tooth / (b * t_root)
    pc = F_tooth / (flank * b)
    print(f"   correa {name}: flexión {sig:.1f} MPa, corte {tau:.1f} MPa, "
          f"presión de flanco {pc:.1f} MPa -> CS flexión {SIG_PETG/sig:.1f}")
print()

# ------------------------------------------------------ salto de dientes
# Modelo de cuña: el flanco a 25° empuja la correa hacia afuera; la
# tensión local de la correa la retiene a lo largo de un paso angular.
# [S] rozamiento correa-PETG mu = 0,2 (bajo, conservador).
# [S] factor 3 por deformación del diente de goma (los ensayos muestran
#     salto antes que el modelo rígido).
phi = math.radians(25)
mu = 0.2
k = (math.sin(phi) - mu * math.cos(phi)) / (math.cos(phi) + mu * math.sin(phi))
Fr = k * F_tooth
T_min = Fr / theta_p
T2_req = 3 * T_min
Tst_req = T2_req + Fe / 2
print("4) Salto de dientes")
print(f"   empuje radial del diente más cargado: {Fr:.1f} N (k = {k:.3f})")
print(f"   tensión mínima en el ramal flojo: rígido {T_min:.1f} N, con factor 3 -> {T2_req:.1f} N")
print(f"   tensión de montaje por ramal necesaria Tst >= {Tst_req:.0f} N -> usar 50-60 N")
for Tst in (50, 55, 60):
    print(f"     Tst {Tst} N: T1 = {Tst+Fe/2:.0f} N, T2 = {Tst-Fe/2:.0f} N, "
          f"carga radial en el eje = {2*Tst*math.sin(wrap/2):.0f} N")
print("   control: en el centro del ramal, una fuerza de Tst/16 debe flechar 1/64 de su largo")
print(f"     (Tst 55 N -> {55/16:.1f} N ~ {55/16/9.81*1000:.0f} g, 1,6 mm por cada 100 mm de ramal)\n")

# ----------------------------------------------- prisioneros, agujero redondo
# [S] rosca M2 en PETG impreso: área de corte = pi*d*L*0,6, tau = 15 MPa.
# [S] rozamiento punta de copa-acero 0,25 y eje-PETG 0,25.
d, L = 2.0, 3.4
F_strip = math.pi * d * L * 0.6 * 15
F_pre = F_strip / 2
sep = math.radians(360 / N * 2)       # 102,86°
R = 2 * F_pre * math.cos(sep / 2)
Tf = (0.25 * 2 * F_pre + 0.25 * R) * 0.002
print("5) Prisioneros M2 en agujero redondo (solo roce)")
print(f"   rosca se barre con ~{F_strip:.0f} N; apriete admisible {F_pre:.0f} N por prisionero "
      f"(par de apriete ~{0.2*F_pre*d/1000*1000:.0f} N·mm)")
print(f"   par por roce: {Tf:.3f} N·m -> CS = {Tf/T:.2f}  (NO ALCANZA)\n")

# ------------------------------------------------------ agujero en D
# Eje con plano de 0,5 mm (cuerda del plano 2c). Giro rígido: presión
# lineal desde el centro del plano hasta su borde, sobre medio plano.
SIG_C = 45.0             # [S] compresión admisible PETG impreso, MPa
c = math.sqrt(2.0 ** 2 - 1.5 ** 2)
pmax = 3 * T * 1000 / (c ** 2 * 19)
print("6) Agujero en D (el par pasa por la forma)")
print(f"   media cuerda del plano {c:.2f} mm; presión máx {pmax:.0f} MPa, media {pmax/2:.0f} MPa "
      f"-> CS {SIG_C/pmax:.1f} (pico) / {SIG_C/(pmax/2):.1f} (media)\n")

# -------------------------------------------------- pegado en agujero redondo
TAU_ADH = 2.0            # [S] epoxi sobre PETG lijado, MPa (conservador)
A = math.pi * 4 * 19
Ta = TAU_ADH * A * 0.002
print("7) Agujero redondo + epoxi")
print(f"   área {A:.0f} mm2 -> {Ta:.2f} N·m -> CS {Ta/T:.1f}")

# ------------------------------------- prisioneros sobre planos a 90° (eje real)
# Eje con dos planos de 0,5 mm a 90°, un M2 apoyado en cada uno.
# Rosca útil 2,23 mm (los agujeros quedan a ±6,4° del centro de diente).
# Además del roce, el plano traba: al girar, el plano empuja la punta hacia
# afuera en el borde de la copa (e ~ 0,5 mm para M2), hasta barrer la rosca.
L90 = 2.23
F_strip90 = math.pi * d * L90 * 0.6 * 15
F_pre90 = F_strip90 / 2
R90 = 2 * F_pre90 * math.cos(math.radians(45))
T_roce = (0.25 * 2 * F_pre90 + 0.25 * R90) * 0.002
e_cup = 0.5
T_traba = 2 * (F_strip90 - F_pre90) * e_cup / 1000
T90 = T_roce + T_traba
print("\n8) Prisioneros M2 sobre los planos a 90° (sin pegar)")
print(f"   rosca se barre con ~{F_strip90:.0f} N; apriete {F_pre90:.0f} N por prisionero")
print(f"   roce {T_roce:.3f} + traba del plano {T_traba:.3f} = {T90:.2f} N·m -> CS {T90/T:.2f}  (NO ALCANZA)")
T_comb = Ta + T_roce
print(f"   con epoxi en el agujero: {T_comb:.2f} N·m -> CS {T_comb/T:.1f}")

# --------------------------------- versión mecanizada en aluminio 6061
# Huecos con broca Ø3,0 en Ø11,00; prisioneros M2 a 90° sobre los planos.
# [S] par de apriete del M2 0,15 N·m; K = 0,2 -> precarga F = T/(K·d).
# [S] corte de rosca en 6061-T6: 145 MPa.
L_al = 2.44
F_pre_al = 0.15 / (0.2 * 0.002)
F_strip_al = math.pi * d * L_al * 0.6 * 145
R_al = 2 * F_pre_al * math.cos(math.radians(45))
T_al = (0.25 * 2 * F_pre_al + 0.25 * R_al) * 0.002
print("\n9) Aluminio 6061, prisioneros M2 a 90° sobre los planos (sin pegar)")
print(f"   precarga {F_pre_al:.0f} N por prisionero; la rosca se barre con ~{F_strip_al:.0f} N")
print(f"   par solo por roce {T_al:.2f} N·m -> CS {T_al/T:.1f} (la traba del plano suma más)")

# ---------------- 10) Polea para la oruga: 3 prisioneros por plano, PETG, sin pegar
# Por plano: un prisionero sobre el rebaje del eje y dos M2,5 en dientes
# (limados a 2,0 mm). Ángulos de los de diente medidos desde el del rebaje:
# plano 1 +96,3° y −109,4°; plano 2 +109,2° y −96,5°.
# Rosca que trabaja = parte del prisionero que queda fuera del agujero del eje
# (r > 2 mm), limitada por el largo de rosca del agujero.
# Se aprietan los de diente hasta que el del rebaje queda con la mitad de su
# capacidad de rosca. Par = roce de las 3 puntas y del agujero + traba del
# prisionero del rebaje contra el plano con lo que le queda de rosca.
def plano_oruga(dp, Lp, depth, hole_p, ep, ang2, mu, tau, d2=2.5, L2=2.0):
    eng_p = min(hole_p, 2 - depth + Lp - 2)          # r_punta + L − 2
    eng_p = min(hole_p, (2 - depth) + Lp - 2)
    eng_2 = min(3.41, L2)
    Fps = math.pi * dp * eng_p * 0.6 * tau
    F2s = math.pi * d2 * eng_2 * 0.6 * tau
    Fp = Fps / 2
    u = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in ang2]
    k = -sum(c for c, s_ in u)
    F2 = min(Fp / k, F2s / 2) if k > 0 else F2s / 2
    side = abs(sum(s_ for c, s_ in u)) * F2
    Tr = mu * (Fp + 2 * F2 + side) * 0.002
    Tt = (Fps - Fp) * ep / 1000
    return eng_p, Tr + Tt
print("\n10) Oruga: 3 prisioneros por plano, PETG, sin pegar")
OPC = (("A · rebajes del CAD (0,9 mm): M2,5x2,5 en rebajes + 4 M2,5 limados a 2,0 en dientes", 2.5, 2.5, 0.92, 2.06, 0.75),
       ("B · rebajes a 1,2 mm: M3x3 en rebajes + 4 M2,5 limados a 2,0 en dientes", 3.0, 3.0, 1.2, 2.01, 1.0))
for txt, dp, Lp, depth, hole, ep in OPC:
    out = []
    for mu, tau in ((0.25, 15), (0.30, 25)):
        T_tot = 0
        for ang2 in ((96.32, -109.39), (109.18, -96.54)):
            eng, Tp = plano_oruga(dp, Lp, depth, hole, ep, ang2, mu, tau)
            T_tot += Tp
        out.append(T_tot)
    print(f"   {txt}: rosca en el rebaje {eng:.2f} mm; par {out[0]:.2f} N·m (CS {out[0]/T:.1f}, conservador) "
          f"a {out[1]:.2f} N·m (CS {out[1]/T:.1f}, PETG bien impreso)")

# ---------------- 11) Polea con buje metálico (solución definitiva)
# Buje de aluminio 6061 Ø6,0 × Ø4,0 × 19, dos M2,5×2,5 a 90° roscados en el
# buje (pared 1,0 mm) apoyados en los rebajes del eje. El buje pasa el par al
# PETG por un plano a 2,45 mm del eje.
# [S] corte de rosca en aluminio: 120 MPa (conservador para 6061-T6).
# [S] apriete 0,15 N·m por prisionero -> precarga F = T/(0,2·d).
eng = 1.0
F_strip = math.pi * 2.5 * eng * 0.6 * 120
F_pre = 0.15 / (0.2 * 0.0025)
R_b = 2 * F_pre * math.cos(math.radians(45))
T_roce = (0.25 * 2 * F_pre + 0.25 * R_b) * 0.002
T_traba = 2 * (F_strip - F_pre) * 0.75 / 1000
T_buje = T_roce + T_traba
c_flat = math.sqrt(3.0 ** 2 - 2.45 ** 2)
p_flat = 3 * T * 1000 / (c_flat ** 2 * 19)
print("\n11) Polea PETG con buje de aluminio y 2× M2,5 en los rebajes")
print(f"   rosca en aluminio se barre con ~{F_strip:.0f} N; precarga {F_pre:.0f} N")
print(f"   par eje-buje: roce {T_roce:.2f} + traba del rebaje {T_traba:.2f} = {T_buje:.2f} N·m -> CS {T_buje / T:.1f}")
print(f"   par buje-PETG por el plano: presión máx {p_flat:.1f} MPa (media {p_flat / 2:.1f}) -> CS {45 / p_flat:.1f} (pico) / {90 / p_flat:.1f} (media)")
