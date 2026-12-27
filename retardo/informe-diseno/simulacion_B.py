"""Simulación eléctrica (ngspice) de cada diseño (V3, A, A′, B, C, D) con modelos de las hojas de datos.

Qué hace
  1. Toma la lista de materiales de cada diseño de disenos_B.py (campo «red» de cada pieza) y arma la red SPICE pieza por
     pieza. Comprueba la conectividad: cada red debe tener al menos dos terminales y llegar a GND.
  2. Cada pieza usa un modelo con los parámetros de su hoja de datos (tabla MOD más abajo, con la fuente de cada número).
     Lo que la hoja no da se marca «supuesto» en MOD y se varía en un rango declarado.
  3. Corre escenarios: funcionamiento nominal, Monte Carlo de tolerancias y temperatura, no carga con 9,0 V, carga con
     10,8 V, lazo J5 cerrado, WAKE forzado desde el arranque (barrera de habilitación), fuga crítica de C_F y duración
     mínima del pulso.
  4. Escribe simulacion_B.json, figuras y tablas LaTeX.

Cómo se resuelve el TPL5010 (U4)
  No hay modelo SPICE del fabricante. Se modela su comportamiento de la hoja de datos SNAS651A: consumo (35–50 nA; 200–400 µA
  durante la lectura de R_EXT, 100–120 ms), arranque (POR cuando VDD supera el umbral; lectura de R_EXT; RSTn 320 ms),
  intervalo T_IP de la ecuación de R_EXT con sus errores, WAKE de 20 ms con la resistencia de salida de la tabla 7.5.
  La simulación se hace en dos pasadas con los mismos parámetros: la primera (0 a fin del pulso + 50 ms) mide el instante
  en que VDD cruza el umbral de POR; la segunda corre el circuito completo con WAKE y el consumo de U4 ubicados a partir de
  ese instante. El circuito analógico es determinista, así que el instante es el mismo en las dos pasadas.

Requiere ngspice (probado con ngspice-42) y los archivos ajuste_mosfet.json
(ajuste_mosfet.py) y mlcc_samsung.json (curvas de Samsung Electro-Mechanics leídas de las páginas de producto).
"""
import json, os, re, subprocess, tempfile, sys, math, hashlib, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FIG = os.path.join(HERE, "figuras")
NGSPICE = os.environ.get("NGSPICE", "ngspice")

MOSF = json.load(open(os.path.join(HERE, "ajuste_mosfet.json")))
SEM = json.load(open(os.path.join(HERE, "mlcc_samsung.json")))
RB = json.load(open(os.path.join(HERE, "resultados_B.json")))

# ------------------------------------------------------------------ tiempo del TPL5010 (SNAS651A ec. 1, 10–100 s)
A_, B_, C_ = 0.1972, -19.3450, 692.1201
def T_of_R(R):
    x = R / 100.0
    return (A_ * x * x + B_ * x + C_) / 100.0
RT = {"V30": 16.7e3, "V50": 20.5e3}          # E192 de calculo_B.py (tabla de R_T)
TV = {"V30": 30.0, "V50": 50.0}

# ------------------------------------------------------------------ modelos y rangos (fuente de cada número)
MOD = {
    "AO3400A": "Alpha & Omega AO3400A rev. 3.1: V_GS(th) 0,65/1,05/1,45 V a 250 µA; R_DS(on) típ./máx. 24/48 mΩ a 2,5 V, "
               "19/32 mΩ a 4,5 V; I_DSS ≤ 1 µA a 30 V; C_iss 630 pF, C_rss 50 pF, C_oss 75 pF; R_g 1,5–4,5 Ω; figuras 1, 3, 4, 5 y 6",
    "AO3401A": "Alpha & Omega AO3401A rev. 3.1: V_GS(th) −0,5/−0,9/−1,3 V; R_DS(on) 60/85 mΩ a −2,5 V, 47/60 mΩ a −4,5 V; "
               "I_DSS ≤ 1 µA; C_iss 645 pF, C_rss 55 pF, C_oss 80 pF; R_g 4–12 Ω; figuras 1, 3, 4, 5 y 6",
    "TL431": "modelo de comportamiento ajustado a TI SLVS543S (TL431BI): ganancia 55 dB y cruce por 1 en ≈ 1,2 MHz (figuras 6-10 y "
             "6-11), V_ref 2,483–2,507 V (tabla 6.12), deriva ±17 mV (supuesto del informe), ΔV_ref/ΔV_KA −1,4/−2,7 mV/V, "
             "I_ref 2/4 µA + I_I(dev) ≤ 2,5 µA, I_off 0,1/0,5 µA, I_min 0,4/0,7 mA; el modelo PSpice del fabricante (SLVM071B) "
             "no converge en este circuito y se usó solo como referencia",
    "HT7533": "Holtek HT75xx-1 rev. 2.30: V_OUT 3,201–3,399 V; I_SS 2,5/4,0 µA; caída 25/55 mV a 1 mA; regulación de línea ≤ 0,2 %/V",
    "TPL5010": "TI SNAS651A tablas 7.5 y 7.6: I_DD 35/50 nA; 200/400 µA durante la lectura de R_EXT (100/120 ms); t_RSTn 320 ms y "
               "t_WAKE 20 ms (típicos; ±10 % supuesto); V_OH ≥ VDD − 0,7 V a 1 mA (≤ 700 Ω); oscilador ±0,5 %; ajuste ±0,6 %; "
               "±0,4 %/V; ±400 ppm/°C; envejecimiento 0,24 %; umbral de POR 1,5–1,8 V (supuesto: la hoja da 1,8 V como mínimo de operación)",
    "MB10S": "onsemi MB10S rev. 3: V_F ≤ 1,0 V a 0,5 A; figura 5 (típica); fuga figura 2 (≈ 0,03 µA típ. a 25 °C) a 5 µA (máx. a 1000 V)",
    "BAV70": "onsemi BAV70L: V_F ≤ 715/855/1000/1250 mV a 1/10/50/150 mA; figura 2 típica; I_R figura 3 (≈ 2,5 nA a 25 °C)",
    "BAS116H": "Nexperia BAS116H rev. 3: V_F ≤ 0,90/1,00/1,10/1,25 V a 1/10/50/150 mA; figura 1 típica; I_R 3 pA típ., 5 nA máx.",
    "PTC": "Bourns MF-MSMF010/33X (representativo de «PTC 30 V, I_hold 0,1 A», a elegir): R_min 0,7 Ω, R_1max 15 Ω; paso a alta resistencia en ≤ 1,5 s a 0,5 A. N5: MF-MSMF030-2, R_min 0,30 Ω, R_1max 3,0 Ω",
    "MLCC": "Samsung Electro-Mechanics, curvas de polarización y temperatura de CL21A106KAYNNN, CL31A106KBHNNN, CL10A105KB8NNN y "
            "CL21B475KOFNNN (esta última como representativa de C_DN, a elegir); tolerancia ±10 % (código K); aislamiento "
            "≥ 500 MΩ·µF (supuesto de catálogo, como en el informe)",
    "ZK": "Panasonic ZK (ABA0000C1229): 470 µF ±20 %; ESR 20 mΩ a 100 kHz; tan δ 0,14 a 120 Hz (0,395 Ω equivalentes); "
          "−40 °C: ESR ≤ 0,3 Ω a 100 kHz tras ensayo de vida",
    "FK": "Panasonic FK EEEFK1E471P: Z 0,08 Ω a 100 kHz; tan δ 0,14 a 120 Hz; Z(−25 °C)/Z(20 °C) ≤ 2",
    "RST": "KNSCHA RST470UF25V032: tan δ ≤ 0,16 a 120 Hz; Z(−25)/Z(20) ≤ 2; sin dato a 100 kHz (se toma la mitad del valor a 120 Hz)",
    "supuestos": "capacidad de C_F × 0,9–1,0 por frío y envejecimiento; elemento calefactor 1,0–2,0 Ω; pistas, juntas y cables "
                 "0,02–0,10 Ω; zeners D5 (4,7 V, I_R ≤ 1 µA) y DZ (10 V ±6 %) y TVS D3 (SMBJ15CA, V_BR ≥ 16,7 V, I_R ≤ 1 µA) "
                 "con valores típicos de catálogo sin hoja descargada; línea ideal (sin impedancia) con flancos de 1 ms; "
                 "resistores ±1 % (R_T ±0,1 %, 25 ppm/°C)",
}

# ------------------------------------------------------------------ redes desde la lista de materiales
def red_de(c):
    """Devuelve {terminal: red} a partir del campo «red» de la lista de materiales."""
    ref, s = c["ref"], c["red"]
    if ref == "U4":
        return {"VDD": "VDD", "GND": "GND", "DELAY": "DELAY", "DONE": "N_DN", "WAKE": "WAKE"}
    if ref == "U2":
        m = dict(re.findall(r"(VIN|VOUT): ([A-Z0-9_+−]+)", s)); return {"VIN": m["VIN"], "GND": "GND", "VOUT": m["VOUT"]}
    if ":" in s:
        out = {}
        for part in s.split(";"):
            if ":" not in part:
                continue
            k, v = [x.strip() for x in part.split(":", 1)]
            nets = [x.strip().split(" ")[0] for x in v.split(",")]
            if k == "~":
                out["AC1"], out["AC2"] = nets
            else:
                out[k] = nets[0]
        return out
    a, b = [x.strip() for x in re.split(r"→|–|,", s)[:2]]
    return {"1": a, "2": b}

def valor(desc):
    m = re.search(r"([\d]+(?:,\d+)?)\s*(m|k|M|µ|n|p)?(Ω|F)", desc)
    v = float(m.group(1).replace(",", ".")); e = {"m": 1e-3, "k": 1e3, "M": 1e6, "µ": 1e-6, "n": 1e-9, "p": 1e-12, None: 1}[m.group(2)]
    return v * e

def nn(net):
    return {"GND": "0", "LOAD+": "LOADP", "LOAD−": "LOADN"}.get(net, net.replace("−", "N").replace("+", "P"))

def conectividad(bom):
    cnt = {}
    for c in bom:
        if c["ref"] in ("J1",):
            continue
        for t, n in red_de(c).items():
            cnt.setdefault(n, []).append(f"{c['ref']}.{t}")
    cnt.setdefault("IN_A", []).append("línea"); cnt.setdefault("IN_B", []).append("línea")
    sueltas = {n: v for n, v in cnt.items() if len(v) < 2}
    return cnt, sueltas

# ------------------------------------------------------------------ curvas de MLCC (capacidad no lineal)
# C(V)/C0 = a + (1 − a)/(1 + (V/v0)²), ajustada a la curva de polarización de Samsung de cada parte; temperatura con su
# curva TCC. En la red: una sonda copia la tensión sobre un capacitor de referencia de 1 µF con 1 Ω en serie (τ = 1 µs;
# su corriente es 1 µF·dV/dt) y una
# fuente de corriente inyecta C(V)·dV/dt. Así la derivada la calcula un elemento lineal (más robusto que ddt()).
def fit_mlcc(parte):
    from scipy.optimize import least_squares
    x, y = np.array(SEM[parte]["DCBias"]).T; r = 1 + y / 100
    f = lambda z: z[0] + (1 - z[0]) / (1 + (x / z[1]) ** 2) - r
    sol = least_squares(f, [0.05, 3.0], bounds=([0, 0.1], [1, 50]))
    return dict(a=float(sol.x[0]), v0=float(sol.x[1]), err_max=float(np.abs(f(sol.x)).max()))
MLCC_FIT = {k: fit_mlcc(k) for k in SEM}

def mlcc(r, a, b, parte, C0):
    f = MLCC_FIT[parte]
    return [f"E{r}cp {r}_cp 0 {a} {b} 1", f"R{r}cs {r}_cp {r}_cr 1", f"V{r}pr {r}_cr {r}_cq 0", f"C{r}ref {r}_cq 0 1u",
            f"B{r} {a} {b} I = i(V{r}pr)*{C0 * 1e6:.5e}*({f['a']:.5f}+{1 - f['a']:.5f}/(1+(V({a},{b})/{f['v0']:.4f})^2))",
            f"C{r}min {a} {b} {C0 * f['a'] * 0.01:.3e}"]

def tcc(parte, T):
    x, y = np.array(SEM[parte]["TCC"]).T
    return 1 + float(np.interp(T, x, y)) / 100

MLCC_PARTE = {"C_loc": "CL21A106KAYNNN", "C_H": "CL31A106KBHNNN", "C4": "CL10A105KB8NNN", "C_DN": "CL21B475KOFNNN",
              "C_REF": "CL10A105KB8NNN"}     # C_REF: A3B.19

# ------------------------------------------------------------------ diodos (ajuste a puntos de las hojas)
def fit_diodo(pts, rs_fijo=None):
    from scipy.optimize import least_squares
    V = np.array([p[0] for p in pts]); I = np.array([p[1] for p in pts])
    def res(x):
        IS, N, RS = 10 ** x[0], x[1], x[2]
        return (np.log(IS * (np.exp((V - I * RS) / (N * 0.025693)) - 1).clip(1e-30)) - np.log(I))
    s = least_squares(res, [-9, 1.8, 0.05], bounds=([-20, 0.8, 0.0], [-3, 4.0, 5.0]))
    return dict(IS=10 ** s.x[0], N=s.x[1], RS=s.x[2])

DIODOS = {
    "MB10S": dict(typ=[(0.70, 0.01), (0.80, 0.1), (0.95, 1.0), (1.40, 10.0)], vmax=(1.0, 0.5)),
    "BAV70": dict(typ=[(0.53, 1e-4), (0.63, 1e-3), (0.76, 1e-2), (0.97, 1e-1)], vmax=(0.855, 1e-2)),
    "BAS116H": dict(typ=[(0.75, 1e-3), (0.85, 1e-2), (1.00, 0.1), (1.12, 0.25)], vmax=(1.00, 1e-2)),
    "BODY_N": dict(typ=[(0.38, 1e-5), (0.50, 1e-3), (0.66, 0.1), (0.73, 1.0)], vmax=(1.0, 1.0)),
    "BODY_P": dict(typ=[(0.31, 1e-5), (0.45, 1e-3), (0.62, 0.1), (0.78, 1.0)], vmax=(1.0, 1.0)),
    # PJM2309PSA (A3B.19): figura «Source-Drain Diode Forward Voltage», curva de 25 °C, leída a ojo; máximo de la tabla 1,2 V a 2 A
    "BODY_PJM": dict(typ=[(0.60, 1e-3), (0.66, 1e-2), (0.73, 0.1), (0.85, 1.0), (1.10, 10.0)], vmax=(1.2, 2.0)),
}
DFIT = {k: fit_diodo(v["typ"]) for k, v in DIODOS.items()}
for k, v in DIODOS.items():   # IS del extremo «máximo»: mismo N y RS, V_F máximo de la tabla
    f = DFIT[k]; Vm, Im = v["vmax"]
    f["IS_max"] = Im / math.exp((Vm - Im * f["RS"]) / (f["N"] * 0.025693))

def dmodel(nombre, kind, u, extra=""):
    f = DFIT[kind]; IS = f["IS"] ** (1 - u) * f["IS_max"] ** u
    return f".model {nombre} D(IS={IS:.4e} N={f['N']:.4f} RS={f['RS']:.4f} {extra})"

# ------------------------------------------------------------------ MOSFET (VDMOS de ngspice ajustado a la hoja)
# ajuste_mosfet.py ajusta V_to, K_p, λ, R_d = R_s, θ, mtriode y ksubthres a los puntos típicos de la hoja (V_GS(th), R_DS(on)
# de la tabla y de la figura 5, I_D de la figura 1). Temperatura: tcvth 2,5 mV/°C (figura 2: ≈ 0,25 V de 25 a 125 °C) y
# exponentes de movilidad y de R_d elegidos para que R_DS(on) sea × 1,45 a 125 °C (figura 4).
TEMP_MOS = {"N": "tcvth=0.0025 mu=-2.5 texp0=1.5 texp1=0", "P": "tcvth=0.0025 mu=-2.0 texp0=2.0 texp1=0"}
def mos_sub(nombre, tipo, p):
    """p: dVth (V, respecto del típico, en módulo), kR (factor de R_DS(on)), n (pendiente subumbral), Ileak (A), Rg, ub (diodo)."""
    parte = p.get("parte") or ("AO3400A" if tipo == "N" else "AO3401A")
    f = MOSF[parte]
    vto = f["Vto"] + p["dVth"]; s = 1 if tipo == "N" else -1
    body = DFIT["BODY_PJM" if parte == "PJM2309PSA" else ("BODY_N" if tipo == "N" else "BODY_P")]
    Isb = body["IS"] ** (1 - p["ub"]) * body["IS_max"] ** p["ub"]
    cgs, cgd, cds = (580e-12, 50e-12, 25e-12) if tipo == "N" else (590e-12, 55e-12, 25e-12)
    if parte == "PJM2309PSA":          # hoja rev. 1.1: C_iss 850, C_oss 65, C_rss 28 pF a 30 V
        cgs, cgd, cds = 822e-12, 28e-12, 37e-12
    mod = (f".model VD_{nombre} VDMOS({'nchan' if tipo == 'N' else 'pchan'} Vto={s * vto:.5f} Kp={f['Kp'] / p['kR']:.5g} "
           f"Lambda={f['Lambda']:.5g} Rd={f['Rd'] * p['kR']:.5g} Rs={f['Rd'] * p['kR']:.5g} Theta={f['Theta']:.5g} "
           f"mtriode={f['mtriode']:.5g} ksubthres={f['ksubthres'] * p['n'] / 1.5:.5f} Rg={p['Rg']:.3f} "
           f"Cgs={cgs:.3e} Cgdmin={cgd:.3e} Cgdmax={3 * cgd:.3e} A=1 Cjo={cds:.3e} "
           f"Is={Isb:.4e} N={body['N']:.4f} Rb={body['RS']:.4f} {TEMP_MOS[tipo]})")
    lk = (f"Blk D S I = {p['Ileak']:.4e}*tanh(V(D,S)/0.5)" if tipo == "N" else f"Blk S D I = {p['Ileak']:.4e}*tanh(V(S,D)/0.5)")
    return "\n".join([f".subckt {nombre} D G S", f"M1 D G S VD_{nombre}", lk, mod, f".ends {nombre}"])

# ------------------------------------------------------------------ BC846B y BZT52C20 (A3B.19)
# BC846B (FOSAN, hoja C2926206): h_FE 200–450 a 2 mA/5 V; V_CEO 65 V, V_CBO 80 V, V_EBO 6 V; C_ob 4,5 pF. I_S se fija con la
# curva I_C–V_BE típica de 25 °C (≈ 0,65 V a 1 mA; figura «I_C — V_BE»); el resto (V_AF, R_B, C_je, τ_F) es supuesto, con
# valores de BJT de señal de ese tamaño. En el Monte Carlo se sortean h_FE (200–450) e I_S (×0,5 a ×2, ±18 mV de V_BE).
def bjt_model(nombre, bf, kis, tipo="NPN"):
    return (f".model {nombre} {tipo}(IS={1.8e-14 * kis:.4e} BF={bf:.1f} NF=1 VAF=90 IKF=0.15 ISE=5e-15 NE=1.5 BR=6 VAR=20 "
            f"RB=10 RE=0.6 RC=1 CJE=11p CJC=4.5p MJC=0.33 VJC=0.7 TF=0.5n TR=50n XTB=1.5 EG=1.11 XTI=3 BV=80 IBV=1e-9)")

# BZT52C20 (FOSAN, hoja C5353044): V_Z 18,8–21,2 V a 5 mA; r_dif ≤ 45 Ω a 5 mA y ≤ 225 Ω a 1 mA; coeficiente 12,4–16 mV/K;
# I_R ≤ 0,05 µA a 14 V. Ruptura exponencial: I = IBV·exp((V − BV)/(NBV·V_t)), con NBV = 5 (25,9 Ω a 5 mA y 129 Ω a 1 mA,
# más R_S = 15 Ω: 41 y 144 Ω, dentro de los máximos). El umbral trabaja a ≈ 60 µA, donde la hoja no da datos: se sortea NBV
# entre 3 y 8 (codo de 0,33 a 0,88 V debajo de V_Z a 5 mA) — supuesto, cubre zeners blandos y duros.
def zener_model(nombre, bv, nbv, T, sz=0.0142, vnom=20.0):
    return f".model {nombre} D(IS=1e-14 N=1 RS=15 BV={bv:.3f} IBV=5m NBV={nbv:.3f} TBV1={sz / vnom:.5f} CJO=60p)"

# BZT52C22 (A3B.19, misma hoja FOSAN [bzt]; LCSC C5353045): V_Z 20,8–23,3 V a 5 mA, r_dif ≤ 55 Ω a 5 mA y ≤ 225 Ω a 1 mA,
# S_Z 14,4–18,0 mV/K (16,4 típ.), I_R ≤ 0,05 µA a 15,4 V. El sorteo de V_Z de la C20 (18,8–21,2) se lleva linealmente a
# 20,8–23,3 (así se conservan los sorteos); NBV y fuga, iguales (supuesto: misma forma de codo).
def zov_de(desc, z):
    if "BZT52C22" in desc:
        return dict(z, bv=20.8 + (z["bv"] - 18.8) * 2.5 / 2.4, sz=0.0164, vnom=22.0)
    return dict(z, sz=0.0142, vnom=20.0)

# ------------------------------------------------------------------ TL431 (modelo de comportamiento)
# El macromodelo PSpice de TI (SLVM071B, descargado de ti.com; no se adjunta) usa un comparador con IF() y un diodo con N = 0,001; en ngspice no
# converge cuando cierra el lazo con Q_in (paso de tiempo nulo hacia los 24 ms de la carga). Se usa un modelo suave con los
# datos de la hoja SLVS543S: V_ref, ΔV_ref/ΔV_KA, I_ref, I_off; ganancia de pequeña señal 55 dB con 232 Ω y ganancia unitaria
# en ≈ 1,2 MHz (figuras 6-10 y 6-11), que ya incluyen la realimentación interna de ΔV_ref/ΔV_KA → g_m ≈ 11,6 S y polo ≈ 0,45 kHz; codo de corriente de 1 mA (I_min 0,4/0,7 mA);
# saturación del cátodo a ≈ 2 V (como el recorte del modelo de TI); corriente interna limitada a 150 mA (máx. absoluto 100 mA). validar_tl431() reproduce la figura 6-10.
_A0, _R = 10 ** (55 / 20), 232 * 15e3 / (232 + 15e3)
TL_GM = _A0 / (_R * (1 - 0.0014 * _A0))          # la figura incluye la realimentación interna ΔV_ref/ΔV_KA (1,4 mV/V típ.)
TL_FP = 1.2e6 / (TL_GM * _R)                      # ganancia unitaria en 1,2 MHz
TL_IK = 1.0e-3
TL_WK_C1 = float(os.environ.get("TL_WK_C1", "0.05"))   # A3B.19: se dejó igual que en V3–N5 (la lentitud era la oscilación del lazo sin C_REF)
def tl431_sub(nombre, vref, kvka, ioff, iref, wk=0.05):
    """wk: ancho del codo de saturación del cátodo (V). 0,05 V en V3–N5. En N6–N8 (A3B.19) el cascodo fija V_KA en ese codo
    durante la habilitación lenta y con 0,05 V el integrador no avanza; ahí se usa TL_WK_C1 (supuesto, comparado con 0,05 V en
    simulacion_c1_B.py)."""
    vx = TL_IK / TL_GM; tau = 1 / (2 * math.pi * TL_FP)
    sp = f"((V(x)/{vx:.4e})>40 ? (V(x)/{vx:.4e}) : ln(1+exp(V(x)/{vx:.4e})))"
    return "\n".join([
        f".subckt {nombre} K A REF",
        f"Be A x I = V(REF,A)-({vref:.5f}-{kvka:.5f}*(V(K,A)-2.5))",
        f"Rx x A 1", f"Cx x A {tau:.4e}",
        f"Bk K A I = 0.15*tanh({TL_IK:.3e}*{sp}/0.15)*(1/(1+exp(-(V(K,A)-2.0)/{wk:.3f}))) + {ioff:.3e}*tanh(V(K,A)/0.5)",
        f"Bref REF A I = {iref:.4e}*tanh(V(REF,A)/0.2)",
        f"Ck K A 5p",
        f".ends {nombre}"])

def validar_tl431():
    """Circuito de la figura 6-11 de SLVS543S (I_KA = 10 mA): ganancia de pequeña señal contra frecuencia."""
    sub = tl431_sub("TLV", 2.495, 0.0014, 1e-7, 2e-6)
    vcc = 2.495 * (1 + 15 / 8.25) + 0.01 * 232 + 0.2   # ajuste aproximado; se busca I_KA = 10 mA con .op
    txt = "\n".join(["* fig 6-11", sub, "Vcc vcc 0 {VCC}", ".param VCC=8.0", "R232 vcc k 232", "R15 k ref 15k", "R825 ref 0 8.25k",
                     "Cin in ref 9u", "Vin in 0 dc 0 ac 1", "XT k 0 ref TLV",
                     ".control", "set ngbehavior=psa", "op", "print -i(Vcc)", "let vb = 0", "ac dec 20 1k 10Meg",
                     "wrdata tl_ac.txt vdb(k)", ".endc", ".end"])
    out = {}
    for vcc in np.linspace(5.0, 12.0, 71):       # buscar la tensión que da 10 mA
        t = txt.replace(".param VCC=8.0", f".param VCC={vcc:.3f}")
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "c.cir"), "w").write(t)
            r = subprocess.run([NGSPICE, "-b", "c.cir"], cwd=d, capture_output=True, text=True)
            m = re.search(r"-i\(vcc\) = ([-0-9.e+]+)", r.stdout)
            if not m:
                continue
            ika = float(m.group(1))
            if ika >= 0.010:
                dat = np.loadtxt(os.path.join(d, "tl_ac.txt"))
                f, g = dat[:, 0], dat[:, 1]
                out = dict(VCC=round(vcc, 3), I_KA_mA=round(ika * 1e3, 2), A0_dB=round(float(g[0]), 1),
                           f_unidad_Hz=float(np.interp(0, g[::-1], f[::-1])), f_menos3dB_Hz=float(np.interp(g[0] - 3, g[::-1], f[::-1])),
                           curva=[(float(a), float(b)) for a, b in zip(f[::4], g[::4])])
                break
    return out

# ------------------------------------------------------------------ parámetros de un caso
PTC_RANGO = {"N5": (0.30, 3.0),   # MF-MSMF030-2: R_min, R_1max (Ω) [bournsb]; los demás usan [0,7; 15] Ω
             "N7": (0.25, 3.8)}   # A3B.19: Jinrui JK-mSMD030-60, R_min 0,25 Ω, R_1max 3,8 Ω [jk]
# A3B.19: rango de tensión de línea de uso (sorteo uniforme) de los diseños nuevos: el rango operativo garantizado de cada uno,
# de la simulación de umbrales (simulacion_c1_B.json); los diseños anteriores siguen con 10,8–13,2 V.
VP_RANGO = {}

def muestra(rng, dis, var, T=None, nominal=False, extra=None):
    """Sortea (o fija en típico) todos los parámetros del caso. Distribución uniforme entre los límites de la hoja
    (o del supuesto) salvo donde se indica."""
    U = (lambda a, b: (a + b) / 2) if nominal else (lambda a, b: float(rng.uniform(a, b)))
    LU = (lambda a, b: math.sqrt(a * b)) if nominal else (lambda a, b: float(math.exp(rng.uniform(math.log(a), math.log(b)))))
    T = (25.0 if nominal else U(-20, 35)) if T is None else T
    p = dict(dis=dis, var=var, T=T)
    p["Vp"] = 12.0 if nominal else U(10.8, 13.2); p["pol"] = 1 if nominal else int(rng.choice([1, -1]))
    p["Tp"] = 0.300; p["linea_abierta"] = 0 if nominal else int(rng.integers(0, 2))
    p["tm"] = 15.0 if nominal else U(2.0, 28.5)                      # apertura de J5
    def mos():
        return dict(dVth=0.0 if nominal else U(-0.40, 0.40), kR=1.0 if nominal else U(1.0, 1.7), n=1.5 if nominal else U(1.3, 1.8),
                    Ileak=1e-8 if nominal else U(1e-8, 1e-6), Rg=3.0, ub=0.0 if nominal else U(0, 1), T=T)
    p["mos"] = {r: mos() for r in ("Q_in", "Q_inb", "Q1", "Q1b", "Q2", "Q2b", "Q4", "Q4b", "Q5A", "Q5B", "Q5")}
    for r in ("Q_in", "Q_inb", "Q1", "Q1b"):           # P-MOS: V_th −0,5 … −1,3 (±0,40 alrededor de −0,9); R_DS 60→85 mΩ
        if not nominal:
            p["mos"][r]["kR"] = U(1.0, 1.42)
    p["tl"] = dict(vref=2.495 if nominal else U(2.483, 2.507) + U(-0.017, 0.017), kvka=0.0014 if nominal else U(0.0014, 0.0027),
                   ioff=1e-7 if nominal else U(1e-7, 5e-7), iref=2e-6 if nominal else U(0, 4e-6) + U(0, 2.5e-6) * abs(T - 25) / 65)
    p["ldo"] = dict(vo=3.3 if nominal else U(3.201, 3.399), iq=2.5e-6 if nominal else U(2.5e-6, 4.0e-6), rdo=25.0 if nominal else U(25, 55),
                    lr=0.0 if nominal else U(-0.002, 0.002))
    p["u4"] = dict(iop=35e-9 if nominal else U(35e-9, 50e-9), iconv=200e-6 if nominal else U(200e-6, 400e-6),
                   trext=0.100 if nominal else U(0.100, 0.120), trst=0.320 if nominal else U(0.288, 0.352),
                   twake=0.020 if nominal else U(0.018, 0.022), rout=300.0 if nominal else U(100, 700),
                   vpor=1.8 if nominal else U(1.5, 1.8), uth=0.5 if nominal else U(0.3, 0.7),
                   e_set=0.0 if nominal else U(-0.006, 0.006), e_osc=0.0 if nominal else U(-0.005, 0.005),
                   e_vdd=0.0 if nominal else U(-0.004, 0.004), e_T=0.0 if nominal else U(-400e-6, 400e-6) * abs(T - 25),
                   e_life=0.0 if nominal else U(-0.0024, 0.0024))
    p["RT"] = RT[var] * (1 + (0.0 if nominal else U(-0.001, 0.001))) * (1 + 25e-6 * (T - 25))
    p["d"] = {k: (0.0 if nominal else U(0, 1)) for k in ("D1", "D6", "D2")}
    # A3B.19: BC846B, BZT52C20 y segundo C_F (se sortean siempre, al final, para no cambiar los sorteos de los diseños anteriores)
    p["ir_mb"] = [3e-8 if nominal else LU(3e-8, 5e-6) for _ in range(4)]
    p["ir_bav"] = 2.5e-9 if nominal else LU(2.5e-9, 1e-6)
    p["ir_d5"] = 1e-7 if nominal else U(1e-7, 1e-6)
    p["ir_d3"] = 1e-7 if nominal else U(1e-8, 1e-6)
    p["bv_dz"] = 10.0 if nominal else U(9.4, 10.6); p["bv_d5"] = 4.7 if nominal else U(4.465, 4.935)
    p["R_F1"] = LU(0.7, 15.0)
    p["kres"] = {} if nominal else {"*": None}      # tolerancia de resistores (se sortea por pieza)
    p["kcap"] = {} if nominal else {"*": None}
    p["CF"] = 470e-6 * (1.0 if nominal else U(0.8, 1.2) * U(0.9, 1.0))
    p["Rheat"] = 1.5 if nominal else U(1.0, 2.0); p["Rwire"] = 0.05 if nominal else U(0.02, 0.10)
    p["uesr"] = 0.5 if nominal else U(0, 1)
    p["Ilk_CF"] = 0.0
    p["riso_u"] = 0.5 if nominal else U(0, 1)
    p["seed"] = int(rng.integers(0, 2 ** 31)) if not nominal else 1
    p["bjt"] = {r: dict(bf=290.0 if nominal else LU(200, 450), kis=1.0 if nominal else LU(0.5, 2.0)) for r in ("Q_c", "Q_ov")}
    p["zov"] = dict(bv=20.0 if nominal else U(18.8, 21.2), nbv=5.0 if nominal else U(3.0, 8.0), ir=5e-9 if nominal else LU(5e-10, 5e-8))
    p["CF_b"] = 470e-6 * (1.0 if nominal else U(0.8, 1.2) * U(0.9, 1.0)); p["uesr_b"] = 0.5 if nominal else U(0, 1)
    if dis in VP_RANGO and not nominal:
        p["Vp"] = U(*VP_RANGO[dis])
    elif dis in VP_RANGO:
        p["Vp"] = sum(VP_RANGO[dis]) / 2
    if extra:
        p.update(extra)
    if dis in PTC_RANGO:      # otra PTC: el mismo cuantil log del rango [0,7; 15] Ω llevado al rango de su hoja [bournsb]
        lo, hi = PTC_RANGO[dis]; u = math.log(p["R_F1"] / 0.7) / math.log(15.0 / 0.7)
        p["R_F1"] = lo * (hi / lo) ** min(max(u, 0.0), 1.0)
    return p

def esr_cf(tipo_cf, T, u):
    w = 2 * math.pi * 120 * 470e-6
    if tipo_cf == "ZK":
        lo, hi = 0.020, 0.14 / w
    elif tipo_cf == "FK":
        lo, hi = 0.08, 0.14 / w * (1 + max(0.0, (20 - T) / 45))
    else:
        hi = 0.16 / w * (1 + max(0.0, (20 - T) / 45)); lo = 0.16 / w / 2
    return lo + u * (hi - lo)

def tipo_cf(bom):
    d = [c for c in bom if c["ref"] == "C_F"][0]["desc"]
    return "ZK" if "EEHZK" in d else ("FK" if "EEEFK" in d else "RST")

# ------------------------------------------------------------------ netlist
def sig(x, w):
    return f"(1/(1+exp(-({x})/{w})))"

def netlist(bom, p, modo, fase=1, t1=None, ic=None, t_por=None, var=None):
    """fase 1: de t = 0 al fin del pulso + 50 ms (t1), con la línea. fase 2: desde el estado de la fase 1 (ic), con el
    tiempo corrido t' = t − t1, sin pulso. modo: 'normal', 'j5_cerrado' o 'wake_forzado'."""
    rng = np.random.default_rng(p["seed"])
    T = p["T"]; var = var or p["var"]
    L = [f"* {p['dis']} {var} {modo} fase {fase}", f".temp {T:.2f}",
         OPCIONES[0]]
    subs = []
    tcf = tipo_cf(bom)
    def ktol(t):
        return 1.0 if p["kres"] == {} else float(rng.uniform(1 - t, 1 + t))
    for c in bom:
        r = c["ref"]; m = red_de(c); d = c["desc"]
        if r in ("J1",):
            continue
        if r == "F1":
            L.append(f"R{r} {nn(m['1'])} {nn(m['2'])} {p['R_F1']:.4f}")
        elif r == "R_T":
            L.append(f"R{r} {nn(m['1'])} {nn(m['2'])} {p['RT'] if var == p['var'] else RT[var] * p['RT'] / RT[p['var']]:.2f}")
        elif r.startswith("R"):
            L.append(f"R{r} {nn(m['1'])} {nn(m['2'])} {valor(d) * ktol(0.01):.6g}")
        elif r == "C_F":
            esr = esr_cf(tcf, T, p["uesr"])
            L += [f"CCF {nn(m['+'])}i 0 {p['CF']:.5e}", f"RCFesr {nn(m['+'])} {nn(m['+'])}i {esr:.4f}",
                  f"BCFlk {nn(m['+'])} 0 I = {p['Ilk_CF']:.4e}*tanh(V({nn(m['+'])})/0.5)"]
        elif r == "C_Fb":                   # segundo electrolítico en paralelo (A3B.19): su propio sorteo de C y de ESR
            esr = esr_cf(tcf, T, p.get("uesr_b", p["uesr"]))
            L += [f"CCFb {nn(m['+'])}b 0 {p.get('CF_b', p['CF']):.5e}", f"RCFbesr {nn(m['+'])} {nn(m['+'])}b {esr:.4f}"]
        elif r in ("Q_c", "Q_ov") or "BC846B" in d or "BC856B" in d:     # NPN BC846B (A3B.19); PNP BC856B y NPN de la traba (A3B.21)
            b = p["bjt"].get(r, dict(bf=290.0, kis=1.0)); subs.append(bjt_model("QM_" + r, b["bf"], b["kis"], "PNP" if "BC856B" in d else "NPN"))
            L.append(f"Q{r} {nn(m['C'])} {nn(m['B'])} {nn(m['E'])} QM_{r}")
        elif r == "D_ov":                   # zener BZT52C20 (A3B.19)
            z = zov_de(d, p["zov"])
            subs.append(zener_model("DZOV", z["bv"], z["nbv"], T, z["sz"], z["vnom"]))
            L.append(f"DD_ov {nn(m['A'])} {nn(m['K'])} DZOV")
            L.append(f"BD_ovlk {nn(m['K'])} {nn(m['A'])} I = {p['zov']['ir']:.3e}*tanh(V({nn(m['K'])},{nn(m['A'])})/1)")
        elif r.startswith("C"):
            C0 = valor(d) * (1.0 if p["kcap"] == {} else float(rng.uniform(0.9, 1.1)))
            a, b = nn(m["1"]), nn(m["2"])
            parte = MLCC_PARTE.get(r)
            riso = 500e6 / (C0 * 1e6) * (1 + 99 * p["riso_u"])          # ≥ 500 MΩ·µF (supuesto), hasta 100 veces más
            if parte:
                L += mlcc(r, a, b, parte, C0 * tcc(parte, T))
            else:
                L.append(f"C{r} {a} {b} {C0:.4e}")
            L.append(f"R{r}iso {a} {b} {riso:.4e}")
        elif r.startswith("Q"):
            tipo = "P" if ("AO3401A" in d or "PJM2309" in d) else "N"
            q = dict(p["mos"].get(r, p["mos"]["Q2"])); q["Rg"] = 7.8 if tipo == "P" else 3.0      # R_g típica de la hoja
            if "PJM2309" in d:              # A3B.19: V_th 1,5–3 V (±0,75 alrededor de 2,25); R_DS(on) típico → máximo de tabla ×1,0–1,05
                q.update(parte="PJM2309PSA", dVth=q["dVth"] * 0.75 / 0.40, Rg=10.0)
            subs.append(mos_sub("M_" + r, tipo, q))
            L.append(f"X{r} {nn(m['D'])} {nn(m['G'])} {nn(m['S'])} M_{r}")
        elif r == "D1":
            subs.append(dmodel("DMB", "MB10S", p["d"]["D1"], "CJO=20p"))
            ac1, ac2, vp, vm = nn(m["AC1"]), nn(m["AC2"]), nn(m["+"]), nn(m["−"])
            L += [f"DD1a {ac1} {vp} DMB", f"DD1b {ac2} {vp} DMB", f"DD1c {vm} {ac1} DMB", f"DD1d {vm} {ac2} DMB"]
            for k, (x, y) in enumerate(((vp, ac1), (vp, ac2), (ac1, vm), (ac2, vm))):
                L.append(f"BD1lk{k} {x} {y} I = {p['ir_mb'][k]:.3e}*tanh(V({x},{y})/1)")
        elif r in ("D_eb", "D_g"):          # BAV70, ánodos unidos (A3B.19: N_K → N_CB; A3B.21: D_g, N_PB → N_GT)
            subs.append(dmodel("DBAVEB", "BAV70", p["d"]["D6"], "CJO=1.5p"))
            L += [f"D{r}a {nn(m['A1'])} {nn(m['K'])} DBAVEB", f"D{r}b {nn(m['A2'])} {nn(m['K'])} DBAVEB"]
            L.append(f"B{r}lk {nn(m['K'])} {nn(m['A1'])} I = {2 * p['ir_bav']:.3e}*tanh(V({nn(m['K'])},{nn(m['A1'])})/1)")
        elif r == "D6":
            subs.append(dmodel("DBAV", "BAV70", p["d"]["D6"], "CJO=1.5p"))
            L += [f"DD6a {nn(m['A1'])} {nn(m['K'])} DBAV", f"DD6b {nn(m['A2'])} {nn(m['K'])} DBAV"]
            for k, x in enumerate((nn(m['A1']), nn(m['A2']))):
                L.append(f"BD6lk{k} {nn(m['K'])} {x} I = {p['ir_bav']:.3e}*tanh(V({nn(m['K'])},{x})/1)")
        elif r == "D2":
            subs.append(dmodel("DBAS", "BAS116H", p["d"]["D2"], "CJO=2p"))
            L.append(f"DD2 {nn(m['A'])} {nn(m['K'])} DBAS")
        elif r == "D5":
            L.append(f"DD5 0 {nn(m['1'])} DZ5"); subs.append(f".model DZ5 D(IS=1e-14 N=1 RS=20 BV={p['bv_d5']:.3f} IBV=5m)")
            L.append(f"BD5lk {nn(m['1'])} 0 I = {p['ir_d5']:.3e}*tanh(V({nn(m['1'])})/0.3)")
        elif r == "DZ":
            L.append(f"DDZ {nn(m['A'])} {nn(m['K'])} DZ10"); subs.append(f".model DZ10 D(IS=1e-14 N=1 RS=10 BV={p['bv_dz']:.3f} IBV=1m)")
        elif r == "D3":
            a, b = nn(m["1"]), nn(m["2"])
            L.append(f"BD3 {a} {b} I = 1e-3*(exp((V({a},{b})-16.7)/0.3)-exp((-V({a},{b})-16.7)/0.3))")
            L.append(f"BD3lk {a} {b} I = {p['ir_d3']:.3e}*tanh(V({a},{b})/1)")
        elif r == "U_in":
            tl = p["tl"]; wk = p.get("tl_wk", TL_WK_C1 if any(c["ref"] == "Q_c" for c in bom) else 0.05)
            subs.append(tl431_sub("TLU", tl["vref"], tl["kvka"], tl["ioff"], tl["iref"], wk))
            L.append(f"XU_in {nn(m['K'])} {nn(m['A'])} {nn(m['REF'])} TLU")
        elif r == "U2":
            l = p["ldo"]; vi, vo = nn(m["VIN"]), nn(m["VOUT"])
            vt = f"{l['vo']:.4f}*(1+{l['lr']:.5f}*(V({vi})-5.3))"
            L += [f"BLDO {vi} {vo} I = max(0, min(min(1.0*({vt}-V({vo})), (V({vi})-V({vo}))/{l['rdo']:.2f}), 0.1))",
                  f"BLDOq {vi} 0 I = {l['iq']:.3e}*tanh(V({vi})/0.5)"]
        elif r == "U4":
            u = p["u4"]
            L.append(f"BU4op VDD 0 I = {u['iop']:.3e}*tanh(V(VDD)/0.3) + {u['iconv']:.3e}*V(win)*tanh(V(VDD)/0.3)")
            L.append("BU4wk wk_i 0 V = V(VDD)*V(wk)")
            L.append(f"RU4wk wk_i WAKE {u['rout']:.1f}")
        elif r == "J5":
            L.append(f"SJ5 {nn(m['1'])} {nn(m['2'])} cj5 0 SWJ")
        elif r == "J4":
            a, b = nn(m["1"]), nn(m["2"])
            L += [f"Rheat {a} hx {p['Rheat']:.4f}", f"Rwire hx hy {p['Rwire']:.4f}", f"Vheat hy {b} 0"]
    u = p["u4"]
    if fase == 1:
        # tiempo desde el POR (integrador) para la ventana de conversión de R_EXT y, con WAKE forzado, para el WAKE
        L += [f"Btc 0 tc I = {sig(f'V(VDD)-{u['vpor']:.3f}', 0.005)}", "Ctc tc 0 1", "Rtc tc 0 1e9"]
        L.append(f"Bwin win 0 V = {sig('V(tc)-2e-4', 5e-5)}*{sig(f'{u['trext']:.5f}-V(tc)', 5e-5)}")
        L.append(f"Bwk wk 0 V = {sig('V(tc)-2e-4', 5e-5) if modo == 'wake_forzado' else '0'}")
        Vp = p["Vp"] * p["pol"]; Tp = p["Tp"]
        L.append(f"Vline lsrc IN_B PWL(0 0 1m {Vp:.4f} {Tp:.4f} {Vp:.4f} {Tp + 1e-3:.4f} 0)")
        if p["linea_abierta"]:
            L += ["Sline lsrc IN_A cline 0 SWL", f"Vcline cline 0 PWL(0 1 {Tp + 2e-3:.4f} 1 {Tp + 3e-3:.4f} 0)"]
        else:
            L.append("Rline lsrc IN_A 1m")
        tm = p["tm"] if modo != "j5_cerrado" else 1e6
        L.append(f"Vcj5 cj5 0 PWL(0 1 {tm:.4f} 1 {tm + 1e-3:.4f} 0)")
    else:
        L.append("Vwin win 0 0")
        if modo == "wake_forzado":
            L.append("Vwk wk 0 1")
        else:
            tw = t_wake(p, t_por, var) - t1
            L.append(f"Vwk wk 0 PWL(0 0 {tw:.6f} 0 {tw + 1e-6:.6f} 1 {tw + u['twake']:.6f} 1 {tw + u['twake'] + 1e-6:.6f} 0)")
        L.append("Vline lsrc IN_B 0")
        L.append("Sline lsrc IN_A cline 0 SWL" if p["linea_abierta"] else "Rline lsrc IN_A 1m")
        if p["linea_abierta"]:
            L.append("Vcline cline 0 0")
        tm = p["tm"] - t1 if modo != "j5_cerrado" else 1e6
        L.append(f"Vcj5 cj5 0 PWL(0 {1 if tm > 0 else 0} {max(tm, 1e-6):.4f} {1 if tm > 0 else 0} {max(tm, 1e-6) + 1e-3:.4f} 0)")
        if ic:
            L.append(".ic " + " ".join(f"v({k})={v:.9g}" for k, v in ic.items()))
    L += ["RinB IN_B 0 1e9", "RinA IN_A 0 1e9", "CinA IN_A 0 100p", "CinB IN_B 0 100p"]
    L.append(".model SWL SW(Ron=1m Roff=1e12 Vt=0.5 Vh=0.1)")
    L.append(".model SWJ SW(Ron=0.1 Roff=1e12 Vt=0.5 Vh=0.1)")
    L.append("Bi2 i2 0 V = i(Vheat)*i(Vheat)")
    L.append("Bdnr dnr 0 V = V(N_DN)/(abs(V(VDD))+0.05)")
    return L, subs, tcf

NODO_RE = re.compile(r"^([A-Za-z])\S*\s+(.*)$")
def nodos(L):
    """Nodos de primer nivel de la red (para guardar y restituir el estado entre fases)."""
    out = set()
    for ln in L:
        if not ln or ln[0] in "*." or ln.startswith(".ic"):
            continue
        t = ln.split()
        k = t[0][0].upper()
        if k in "RCDVL":
            ns = t[1:3]
        elif k == "B":
            ns = t[1:3]
        elif k in "ES":
            ns = t[1:5]
        elif k == "X":
            ns = t[1:-1]
        else:
            continue
        out.update(n for n in ns if n != "0")
    return sorted(out)

def t_wake(p, t_por, var=None):
    u = p["u4"]; var = var or p["var"]
    vdd = p["ldo"]["vo"]
    R = p["RT"] if var == p["var"] else RT[var] * p["RT"] / RT[p["var"]]
    Tip = T_of_R(R) * (1 + u["e_set"] + u["e_osc"] + u["e_vdd"] * (vdd - 2.5) + u["e_T"] + u["e_life"])
    return t_por + u["trext"] + u["trst"] + Tip

# Opciones del integrador: la primera es la de todos los casos; si ngspice no converge («timestep too small») se repite el
# caso con las siguientes (se registra cuál se usó). No cambian el circuito ni los parámetros, solo la integración.
OPCIONES = [".options tnom=25 method=gear reltol=2e-4 abstol=1e-9 vntol=1e-6 itl4=100",
            ".options tnom=25 method=gear reltol=1e-3 abstol=1e-9 vntol=1e-5 itl4=200 gmin=1e-11",
            ".options tnom=25 method=trap trtol=3 reltol=1e-3 abstol=1e-8 vntol=1e-5 itl4=300 gmin=1e-10",
            ".options tnom=25 method=gear reltol=2e-4 abstol=1e-8 vntol=1e-5 itl4=100"]

PASO_RESPALDO = (" 0 1m uic", " 0 100u uic")   # última opción (A3B.17): paso máximo de 100 µs en la fase 1, con OPCIONES[0]

def correr(texto, timeout=1800):
    """Prueba OPCIONES en orden; si todas fallan por paso de tiempo y es la fase 1 (paso máximo 1 ms), la repite con paso
    máximo de 100 µs (opción 4). Agregada por mc|N5|3: con 100 y con 20 µs el resultado coincide (11,808 A²ms en V30)."""
    falla = lambda e: any("too small" in x.lower() or x == "timeout" for x in e)
    for k, op in enumerate(OPCIONES):
        m, f, e = _correr(texto.replace(OPCIONES[0], op), timeout)
        if not falla(e):
            break
    else:
        if PASO_RESPALDO[0] in texto:
            k = len(OPCIONES)
            m, f, e = _correr(texto.replace(PASO_RESPALDO[0], PASO_RESPALDO[1]), timeout)
    if k:
        m["_opcion"] = k
    return m, f, e

def _correr(texto, timeout=1800):
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "c.cir"); open(f, "w").write(texto)
        open(os.path.join(d, ".spiceinit"), "w").write("set ngbehavior=psa\nset num_threads=1\n")
        try:
            r = subprocess.run([NGSPICE, "-b", "c.cir"], cwd=d, capture_output=True, text=True, timeout=timeout)
            out = r.stdout + r.stderr
        except subprocess.TimeoutExpired:
            return {}, "", ["timeout"]
    meas = {}
    for k, v in re.findall(r"^\s*([a-z0-9_]+)\s*=\s*([-+0-9.eE]+)", out, re.M):
        try:
            meas[k] = float(v)
        except ValueError:
            pass
    fin = {k: float(v) for k, v in re.findall(r"^v\(([^)]+)\)\[nlast\] = ([-+0-9.eE]+)", out, re.M)}
    err = [ln for ln in out.splitlines() if (ln.lower().startswith("error") and "measure" not in ln.lower())
           or "timestep too small" in ln.lower()]
    return meas, fin, err

def armar(L, subs, tran, meas, control=None):
    if control:
        return "\n".join(L + subs + meas + [".control", "set ngbehavior=psa", tran.replace(".tran", "tran")] + control + [".endc", ".end"]) + "\n"
    return "\n".join(L + subs + [tran] + meas + [".end"]) + "\n"

# ------------------------------------------------------------------ un caso completo
M1 = lambda p, Tp: [f"meas tran vcf_fin FIND v(V_CF) AT={Tp:.4f}", f"meas tran tpor WHEN v(VDD)={p['u4']['vpor']:.3f} RISE=1",
                    "meas tran vcf_max MAX v(V_CF)", "meas tran il_min MIN i(Vline)", "meas tran il_max MAX i(Vline)",
                    "meas tran i2t1 INTEG v(i2)", "meas tran tact1 WHEN i(Vheat)=0.1 RISE=1",
                    f"meas tran ilin_pp PP i(Vline) FROM={min(0.004, Tp):.4f} TO={min(0.008, Tp):.4f}",
                    "meas tran vdd_minc MIN v(VDD) FROM=0.02 TO=0.13"]

def caso(args):
    """Un sorteo de parámetros, un modo; devuelve resultados para las variantes pedidas (la fase 1 es común)."""
    bom, p, modo, variantes = args
    t0 = time.time()
    Tp = p["Tp"]; t1 = Tp + 0.05
    L, subs, tcf = netlist(bom, p, modo, fase=1)
    nd = nodos(L)
    lazo = []
    if modo == "lazo" and "G_Q" in nd:                 # amplitud de la gate de Q_in en ventanas de 50 µs
        lazo = [f"meas tran gq_pp{i} PP v(G_Q) FROM={a:.5f} TO={a + 5e-5:.5f}" for i, a in enumerate((0.005, 0.010, 0.020, 0.050, 0.250))]
    ctrl = ["run"] + M1(p, Tp) + lazo + ["let nlast = length(time) - 1"] + [f"print v({n})[nlast]" for n in nd]
    meas1, fin1, err1 = correr(armar(L, subs, f".tran 20u {t1:.4f} 0 1m uic", [], ctrl))
    base = dict(dis=p["dis"], modo=modo, T=p["T"], Vp=p["Vp"], pol=p["pol"], linea_abierta=p["linea_abierta"], seed=p["seed"],
                vcf_fin=meas1.get("vcf_fin"), vcf_max=meas1.get("vcf_max"), tpor=meas1.get("tpor"),
                i_carga_pk=max(abs(meas1.get("il_min", 0)), abs(meas1.get("il_max", 0))), i_carga_pp=meas1.get("ilin_pp"),
                i2t_f1=(meas1.get("i2t1") or 0) * 1e3, tact_f1=meas1.get("tact1"), vdd_minc=meas1.get("vdd_minc"),
                err=err1[:2], t1=t1, Ilk_CF=p["Ilk_CF"], Tp=Tp, opcion=[meas1.get("_opcion", 0)])
    out = []
    if modo == "lazo":
        base.update({f"gq_pp{i}": meas1.get(f"gq_pp{i}") for i in range(5)})
    if modo in ("solo_carga", "lazo") or base["tpor"] is None or err1:
        base["t_seg"] = time.time() - t0
        return [dict(base, var=v) for v in variantes]
    for var in variantes:
        r = dict(base, var=var); tpor = r["tpor"]
        if modo == "wake_forzado":
            tstop = 30.0
        else:
            tw = t_wake(p, tpor, var); r["tw_prog"] = tw
            tstop = (tw + p["u4"]["twake"] + 0.10) if modo != "j5_cerrado" else tw + 0.5
        L2, subs2, _ = netlist(bom, p, modo, fase=2, t1=t1, ic=fin1, t_por=tpor, var=var)
        ts = tstop - t1
        m2 = ["meas tran tact WHEN i(Vheat)=0.1 RISE=1", f"meas tran i2t INTEG v(i2) FROM=0 TO={ts:.4f}",
              "meas tran ipk MAX i(Vheat)", "meas tran vcf_act FIND v(V_CF) WHEN i(Vheat)=0.1 RISE=1",
              f"meas tran vdd_min MIN v(VDD) FROM=0 TO={ts:.4f}",
              "meas tran tdone WHEN v(dnr)=" + f"{p['u4']['uth']:.4f}" + " RISE=1"]
        if modo != "wake_forzado":
            twr = r["tw_prog"] - t1
            m2 += [f"meas tran vcf_w FIND v(V_CF) AT={twr:.5f}", f"meas tran i2t_pre INTEG v(i2) FROM=0 TO={twr - 1e-3:.5f}",
                   f"meas tran vhab_w MAX v(HAB) FROM={twr:.5f} TO={twr + 0.005:.5f}",
                   f"meas tran vdd_w MIN v(VDD) FROM={twr:.5f} TO={twr + p['u4']['twake']:.5f}",
                   f"meas tran vcf_end FIND v(V_CF) AT={ts:.4f}"]
        else:
            m2 += ["meas tran vhab4 FIND v(HAB) AT=" + f"{4.0 - t1:.4f}"]
        meas2, _, err2 = correr(armar(L2, subs2, f".tran 100u {ts:.4f} 0 {0.02 if modo != 'wake_forzado' else 0.005} uic", [], ["run"] + m2))
        for k in ("tact", "i2t", "ipk", "vcf_act", "vdd_min", "tdone", "vcf_w", "i2t_pre", "vhab_w", "vdd_w", "vcf_end", "vhab4"):
            r[k] = meas2.get(k)
        for k in ("tact", "tdone"):
            if r.get(k) is not None:
                r[k] += t1
        if r.get("tact") is None and r.get("tact_f1") is not None:
            r["tact"] = r["tact_f1"]
        for k in ("i2t", "i2t_pre"):
            if r.get(k) is not None:
                r[k] *= 1e3                                   # A²·ms
        r["err"] = r["err"] + err2[:2]; r["opcion"] = r["opcion"] + [meas2.get("_opcion", 0)]
        if r.get("tdone") is None and fin1.get("dnr", 0) > p["u4"]["uth"]:
            r["tdone_antes_t1"] = True
        if modo != "wake_forzado":
            u = p["u4"]; ini = tpor + u["trext"] + u["trst"]
            r["done_ok"] = bool(r.get("tdone") is not None and ini < r["tdone"] < r["tw_prog"] - 0.02)
        out.append(r)
    for r in out:
        r["t_seg"] = time.time() - t0
    return out

# ------------------------------------------------------------------ diseños
def boms():
    import disenos_B as D
    out = {}
    for nom, _, cam in D.DIS:
        st = D.base()
        for f in cam:
            f(st)
        out[nom] = st["bom"]
    return out

def clasificar(r):
    """Clasificación de la sección de requisitos sobre el resultado simulado de un uso válido."""
    T = TV[r["var"]]
    if r.get("err"):
        return "sin resultado"                 # el simulador no convergió: no se clasifica
    if r.get("tpor") is None:
        return "P3"
    if r.get("done_ok") is False:
        return "P3"
    t = r.get("tact")
    if t is None:
        return "P3"
    if t < 4:
        return "P1"
    if t < T - 5:
        return "P2"
    if t <= T + 5:
        return "ventana"
    if t <= 2 * T:
        return "P4"
    return "P3"


# ------------------------------------------------------------------ escenarios
DISENOS = ["V3", "A", "A′", "B", "C", "D", "N2", "N5", "N6", "N7", "N8", "N9", "N10"]
# A3B.19: diseños del rediseño C1. Sus escenarios de umbral usan las tensiones de simulacion_c1_B.json en lugar de 9,0 y 10,8 V
# (la consigna C1 reemplaza esos umbrales fijos): sin carga 0,2 V debajo del menor U_bloq, carga y uso completo en el mayor
# U_op + 0,05 V (borde inferior del rango operativo) y, además, uso completo en el menor U_SOB_op − 0,1 V (borde superior).
DIS_C1 = ("N6", "N7", "N8", "N9", "N10")
def bordes_c1(dis):
    """Bordes del rango de C1 desde simulacion_c1_B.json: el peor entre el Monte Carlo de umbrales y la rejilla en las esquinas
    extremas (escenario 5), con 50 mV de margen arriba del umbral y 200 mV abajo."""
    D = json.load(open(os.path.join(HERE, "simulacion_c1_B.json")))["disenos"][dis]
    R = D["resumen"]; z = D.get("zona", {})
    op = max(R["U_op_max"], z.get("U_op_esquina") or 0); nc = min(R["U_bloq_min"], z.get("U_bloq_esquina") or 99)
    return dict(no_carga=nc - 0.2, op_min=op + 0.05, op_max=R["U_SOB_op_min"] - 0.1)
VARS = ["V30", "V50"]
N_MC = int(os.environ.get("N_MC", "40"))
CHK = os.path.join(HERE, "simulacion_B_casos.jsonl")      # registro de casos (permite retomar)

def _key(esc, dis, k):
    return f"{esc}|{dis}|{k}"

def config_id(bom):
    """Código de configuración: el mismo que disenos_B.evaluar (SHA-256 de la lista de materiales, 8 caracteres)."""
    clave = json.dumps(sorted([(c["ref"], c["desc"], c["lcsc"], c["cant"], c["usd"], c["juntas"], c["crit"], c["mano"]) for c in bom]),
                       ensure_ascii=False)
    return hashlib.sha256(clave.encode()).hexdigest()[:8]

def _previos(clave):
    """Intentos anteriores de una clave en el registro (para numerar el intento y guardar el motivo del reintento)."""
    prev = []
    if os.path.exists(CHK):
        for ln in open(CHK, encoding="utf-8"):
            d = json.loads(ln)
            if d["clave"] == clave:
                prev.append(d)
    return prev

def _registro(clave, args, res):
    """Línea del registro: clave, código de configuración, número de intento y motivo si es un reintento."""
    prev = _previos(clave)
    reg = dict(clave=clave, config=config_id(args[0]), intento=len(prev) + 1, res=res)
    if prev:
        errs = [e for x in prev[-1]["res"] for e in x.get("err", [])]
        reg["motivo"] = "reintento: el intento anterior terminó con error del simulador: " + (errs[0] if errs else "sin detalle")
    return json.dumps(reg, ensure_ascii=False, default=float) + "\n"

def resumen_registro():
    """Recuento del registro: líneas, claves, reintentos y su motivo, sorteos y resultados por clase."""
    L = [json.loads(ln) for ln in open(CHK, encoding="utf-8")]
    from collections import Counter, defaultdict
    cnt = Counter(d["clave"] for d in L)
    rep = []
    for k, n in cnt.items():
        if n > 1:
            xs = [d for d in L if d["clave"] == k]
            rep.append(dict(clave=k, intentos=n, errores_por_intento=[sum(bool(x.get("err")) for x in d["res"]) for d in xs],
                            se_usa="el último intento"))
    ult = {d["clave"]: d for d in L}
    por = defaultdict(lambda: dict(claves=0, resultados=0))
    for k, d in ult.items():
        esc = k.split("|")[0]; por[esc]["claves"] += 1; por[esc]["resultados"] += len(d["res"])
    # corridas de ngspice del último intento de cada clave: la fase 1 una vez por clave, la fase 2 una por resultado
    cor = Counter()
    for d in ult.values():
        if d["res"] and d["res"][0].get("opcion"):
            cor[d["res"][0]["opcion"][0]] += 1
        for x in d["res"]:
            if len(x.get("opcion", [])) > 1:
                cor[x["opcion"][1]] += 1
    conv = dict(corridas=sum(cor.values()), por_opcion={str(k): v for k, v in sorted(cor.items())},
                con_opcion_no_base=sum(v for k, v in cor.items() if k), sin_resultado=sum(bool(x.get("err")) for d in ult.values() for x in d["res"]),
                nota="opción 0: OPCIONES[0]; 1–3: OPCIONES[1:]; 4: paso máximo de 100 µs en la fase 1 (PASO_RESPALDO)")
    return dict(lineas=len(L), claves=len(ult), reintentos=rep, por_escenario=dict(por), convergencia=conv,
                nota="mc: cada clave es un sorteo y da un resultado por variante (V30 y V50) con el mismo sorteo; "
                     "no son placas ni observaciones independientes")

def verificar_registro(B):
    """Repite sin registro el caso nominal (polaridad +) de cada diseño con su lista de materiales actual y lo compara con el
    registrado: si coinciden, los casos registrados corresponden a la configuración actual."""
    out = {}
    from concurrent.futures import ProcessPoolExecutor as PPE
    T = [(d, (B[d], esquina(d, "V30", 1, dict(pol=1), nominal=True), "normal", VARS)) for d in DISENOS]
    reg = {}
    for ln in open(CHK, encoding="utf-8"):
        x = json.loads(ln); reg[x["clave"]] = x["res"]
    with PPE(4) as ex:
        nuevos = dict(zip([d for d, _ in T], ex.map(caso, [a for _, a in T])))
    for d, _ in T:
        r0 = reg.get(_key("nominal", d, 1)); r1 = nuevos[d]
        dif = max(abs((a.get(k) or 0) - (b.get(k) or 0)) for a, b in zip(r0, r1) for k in ("vcf_fin", "tact", "i2t"))
        out[d] = dict(config=config_id(B[d]), diferencia_max=dif, coincide=dif < 1e-6)
    return out

def lote(tareas, workers=4):
    """tareas: lista de (clave, args de caso). Devuelve {clave: resultados}; guarda cada resultado en CHK al terminar."""
    hecho = {}
    if os.path.exists(CHK):
        for ln in open(CHK, encoding="utf-8"):
            d = json.loads(ln)
            if not any("too small" in e.lower() or e == "timeout" for x in d["res"] for e in x.get("err", [])):
                hecho[d["clave"]] = d["res"]
    pend = [(k, a) for k, a in tareas if k not in hecho]
    if pend:
        with ProcessPoolExecutor(workers) as ex, open(CHK, "a", encoding="utf-8") as f:
            fut = {ex.submit(caso, a): k for k, a in pend}
            from concurrent.futures import as_completed
            for n, fu in enumerate(as_completed(fut), 1):
                k = fut[fu]
                try:
                    res = fu.result()
                except Exception as e:                       # se registra y se informa
                    res = [dict(err=[f"excepción: {e!r}"])]
                hecho[k] = res
                f.write(_registro(k, dict(pend)[k], res)); f.flush()
                print(f"  {n}/{len(pend)} {k} {time.strftime('%H:%M:%S')}", flush=True)
    return {k: hecho[k] for k, _ in tareas}

import threading
_LOCK = threading.Lock()
def uno(clave, args):
    """Un caso sin pool de procesos (para las bisecciones, que corren en hilos); usa y alimenta el mismo registro."""
    with _LOCK:
        if os.path.exists(CHK):
            for ln in open(CHK, encoding="utf-8"):
                d = json.loads(ln)
                if d["clave"] == clave:
                    return d["res"]
    try:
        res = caso(args)
    except Exception as e:
        res = [dict(err=[f"excepción: {e!r}"])]
    with _LOCK:
        linea = _registro(clave, args, res)
        with open(CHK, "a", encoding="utf-8") as f:
            f.write(linea)
    print(f"  {clave} {time.strftime('%H:%M:%S')}", flush=True)
    return res

def esquina(dis, var, semilla, extra, T=None, nominal=False):
    return muestra(np.random.default_rng(semilla), dis, var, T=T, nominal=nominal, extra=extra)

def tareas_todas(B):
    t = []
    for dis in DISENOS:
        h = int(hashlib.sha256(dis.encode()).hexdigest()[:6], 16)
        # 1. nominal, las dos polaridades y línea abierta/cerrada
        for pol in (1, -1):
            p = esquina(dis, "V30", 1, dict(pol=pol), nominal=True)
            t.append((_key("nominal", dis, pol), (B[dis], p, "normal", VARS)))
        # 2. Monte Carlo de tolerancias, temperatura y condiciones de uso
        for i in range(N_MC):
            p = muestra(np.random.default_rng([h, 1000 + i]), dis, "V30")
            t.append((_key("mc", dis, i), (B[dis], p, "normal", VARS)))
        # 2b. lazo TL431–Q_in: amplitud de la gate de Q_in durante la carga (mismos sorteos que los 10 primeros del MC)
        for i in range(10):
            p = muestra(np.random.default_rng([h, 1000 + i]), dis, "V30")
            t.append((_key("lazo", dis, i), (B[dis], p, "lazo", ["V30"])))
        # 3. pulso de 9,0 V: no debe cargar (V_CF < 1 V, sin arranque de U4); esquinas de umbral bajo
        bc = bordes_c1(dis) if dis in DIS_C1 else None
        for i, T in enumerate((-20.0, 35.0, -20.0, 35.0, 25.0, 25.0)):
            ex = dict(Vp=bc["no_carga"] if bc else 9.0, Tp=0.300)
            if i < 2:
                ex["tl"] = dict(vref=2.466, kvka=0.0014, ioff=5e-7, iref=0.0)
            p = esquina(dis, "V30", [h, 2000 + i], ex, T=T)
            t.append((_key("no_carga_9V", dis, i), (B[dis], p, "solo_carga", VARS)))
        # 4. pulso de 10,8 V: debe cargar a ≥ 9,5 V; esquinas de umbral alto, C_F grande, PTC alta, frío
        for i, T in enumerate((-20.0, 35.0, -20.0, 35.0, 25.0, -20.0)):
            ex = dict(Vp=bc["op_min"] if bc else 10.8, Tp=0.300)
            if i < 2:
                ex.update(tl=dict(vref=2.524, kvka=0.0027, ioff=5e-7, iref=6.5e-6), CF=470e-6 * 1.2, R_F1=15.0,
                          d=dict(D1=1.0, D6=1.0, D2=1.0))
            p = esquina(dis, "V30", [h, 3000 + i], ex, T=T)
            t.append((_key("carga_10_8V", dis, i), (B[dis], p, "solo_carga", VARS)))
            if i < 2:                                   # las dos esquinas, hasta el accionamiento: ¿alcanza la energía?
                t.append((_key("carga_10_8V_uso", dis, i), (B[dis], p, "normal", VARS)))
                if bc:                                  # A3B.19: borde superior del rango operativo, uso completo
                    p2 = esquina(dis, "V30", [h, 3500 + i], dict(Vp=bc["op_max"], Tp=0.300), T=T)
                    t.append((_key("carga_sob_uso", dis, i), (B[dis], p2, "normal", VARS)))
        # 5. lazo J5 cerrado: no debe accionar
        for i, T in enumerate((25.0, -20.0, 35.0)):
            p = esquina(dis, "V30", [h, 4000 + i], {}, T=T, nominal=(i == 0))
            t.append((_key("j5_cerrado", dis, i), (B[dis], p, "j5_cerrado", ["V30"])))
        # 6. WAKE alto desde el arranque y J5 abierto a 2 s: no debe accionar antes de 4 s
        for i, T in enumerate((25.0, -20.0, 35.0, -20.0, 35.0)):
            p = esquina(dis, "V30", [h, 5000 + i], dict(tm=2.0), T=T, nominal=(i == 0))
            if i == 0:
                p["tm"] = 2.0
            t.append((_key("wake_forzado", dis, i), (B[dis], p, "wake_forzado", ["V30"])))
    return t

def biseccion(B, dis, f_ok, lo, hi, n, log=False, tag=""):
    """Bisección sobre un parámetro entre lo (cumple) y hi (no cumple): f_ok(x) devuelve (clave, args, función que decide
    si el resultado cumple)."""
    hist = []
    for k in range(n):
        x = math.sqrt(lo * hi) if log else (lo + hi) / 2
        clave, args, ok = f_ok(x)
        r = uno(clave, args)
        bueno = ok(r)
        hist.append(dict(x=x, cumple=bueno))
        lo, hi = (x, hi) if bueno else (lo, x)
    return dict(limite_cumple=lo, limite_no_cumple=hi, pasos=hist)

def i2t_de(r, var):
    for x in r:
        if x.get("var") == var:
            return x.get("i2t")

def fuga_critica(B, dis):
    """Fuga adicional de C_F (µA, constante) que lleva el I²t de V50 a 3,0 A²·ms con parámetros típicos y pulso de 10,8 V."""
    def f(x):
        p = esquina(dis, "V50", 1, dict(Ilk_CF=x * 1e-6, Vp=bordes_c1(dis)["op_min"] if dis in DIS_C1 else 10.8), nominal=True)
        clave = _key("fuga_critica", dis, f"{x:.4f}")
        return clave, (B[dis], p, "normal", ["V50"]), (lambda r: (i2t_de(r, "V50") or 0) >= 3.0 and r[0].get("tact") is not None)
    return biseccion(B, dis, f, 1.0, 200.0, 7, log=True)

def pulso_minimo(B, dis):
    """Duración mínima del pulso de 10,8 V con la que V_CF llega a 9,5 V (parámetros típicos)."""
    def f(x):
        vp = bordes_c1(dis)["op_min"] if dis in DIS_C1 else 10.8      # A3B.19: borde inferior del rango operativo
        p = esquina(dis, "V30", 1, dict(Vp=vp, Tp=x), nominal=True)
        clave = _key("pulso_min", dis, f"{x:.5f}")
        return clave, (B[dis], p, "solo_carga", ["V30"]), (lambda r: (r[0].get("vcf_fin") or 0) >= vp - 1.3)
    return biseccion(B, dis, f, 0.300, 0.005, 7)          # primer extremo: el que cumple

def resumen(res, B):
    """Agrega los casos por diseño y escenario."""
    R = {}
    for dis in DISENOS:
        d = {}
        def casos(esc):
            return [x for k, v in res.items() if k.startswith(f"{esc}|{dis}|") for x in v]
        nom = casos("nominal")
        d["nominal"] = [{k: x.get(k) for k in ("var", "pol", "vcf_fin", "tpor", "i_carga_pk", "i_carga_pp", "tw_prog", "tact", "i2t",
                                                 "ipk", "vcf_act", "vcf_w", "vdd_w", "tdone", "done_ok", "vcf_end", "err")} for x in nom]
        mc = casos("mc"); d["mc"] = {}
        for var in VARS:
            xs = [x for x in mc if x.get("var") == var]
            cl = [clasificar(x) for x in xs]
            err = [x for x in xs if x.get("err")]
            dt = [x["tact"] - x["tw_prog"] for x in xs if x.get("tact") is not None and x.get("tw_prog") is not None]
            tv = [x["tact"] for x in xs if x.get("tact") is not None]
            i2 = [x["i2t"] for x in xs if x.get("i2t") is not None]
            d["mc"][var] = dict(n=len(xs), clases={c: cl.count(c) for c in sorted(set(cl))}, con_error=len(err),
                                tact_min=min(tv) if tv else None, tact_max=max(tv) if tv else None,
                                retardo_tact_menos_wake_ms=[1e3 * min(dt), 1e3 * max(dt)] if dt else None,
                                i2t_min=min(i2) if i2 else None, i2t_med=float(np.median(i2)) if i2 else None, i2t_max=max(i2) if i2 else None,
                                n_i2t_bajo_3=sum(v < 3.0 for v in i2), n_i2t_bajo_2=sum(v < 2.0 for v in i2),
                                vcf_fin_min=min((x["vcf_fin"] for x in xs if x.get("vcf_fin") is not None), default=None),
                                vdd_w_min=min((x["vdd_w"] for x in xs if x.get("vdd_w") is not None), default=None),
                                done_ok=sum(bool(x.get("done_ok")) for x in xs),
                                ipk_max=max((x["ipk"] for x in xs if x.get("ipk") is not None), default=None),
                                i_carga_pk_max=max((x["i_carga_pk"] for x in xs if x.get("i_carga_pk") is not None), default=None))
        nc = [x for x in casos("no_carga_9V") if x.get("var") == "V30"]
        d["no_carga_9V"] = dict(n=len(nc), vcf_max=max((x.get("vcf_max") or 0) for x in nc) if nc else None,
                                arranques_U4=sum(x.get("tpor") is not None for x in nc), err=sum(bool(x.get("err")) for x in nc),
                                cumple=all((x.get("vcf_max") or 0) < 1.0 and x.get("tpor") is None and not x.get("err") for x in nc))
        ca = [x for x in casos("carga_10_8V") if x.get("var") == "V30"]
        d["carga_10_8V"] = dict(n=len(ca), vcf_fin_min=min((x.get("vcf_fin") or 0) for x in ca) if ca else None,
                                err=sum(bool(x.get("err")) for x in ca),
                                cumple=all((x.get("vcf_fin") or 0) >= (x["Vp"] - 2.0 if dis in DIS_C1 else 9.5) and not x.get("err") for x in ca),
                                Vp=ca[0]["Vp"] if ca else None)
        lz = casos("lazo")
        d["lazo"] = [{k: x.get(k) for k in ("T", "Vp", "gq_pp0", "gq_pp1", "gq_pp2", "gq_pp3", "gq_pp4", "vcf_fin", "err")} for x in lz]
        cu = casos("carga_10_8V_uso")
        d["carga_10_8V_uso"] = [{k: x.get(k) for k in ("var", "T", "Vp", "vcf_fin", "tact", "i2t", "vcf_w", "err")} for x in cu]
        d["carga_sob_uso"] = [{k: x.get(k) for k in ("var", "T", "Vp", "vcf_fin", "tact", "i2t", "ipk", "vcf_w", "err")} for x in casos("carga_sob_uso")]
        j5 = casos("j5_cerrado")
        d["j5_cerrado"] = dict(n=len(j5), accionamientos=sum(x.get("tact") is not None for x in j5),
                               i2t_max=max(((x.get("i2t") or 0) for x in j5), default=None), err=sum(bool(x.get("err")) for x in j5))
        wf = casos("wake_forzado")
        d["wake_forzado"] = dict(n=len(wf), tact=[x.get("tact") for x in wf], antes_4s=sum((x.get("tact") is not None and x["tact"] < 4.0) for x in wf),
                                 err=sum(bool(x.get("err")) for x in wf))
        R[dis] = d
    return R

def main():
    B = boms()
    con = {}
    for d in DISENOS:
        cnt, sueltas = conectividad(B[d]); con[d] = dict(redes=len(cnt), sueltas=sueltas)
    print("conectividad:", con, flush=True)
    t0 = time.time()
    tareas = tareas_todas(B)
    print(f"{len(tareas)} casos", flush=True)
    res = lote(tareas)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        fu = {(d, k): ex.submit(f, B, d) for d in DISENOS for k, f in (("fuga_critica", fuga_critica), ("pulso_minimo", pulso_minimo))}
        bis = {d: {k: fu[(d, k)].result() for k in ("fuga_critica", "pulso_minimo")} for d in DISENOS}
    cfg = {d: config_id(B[d]) for d in DISENOS}
    R = dict(modelos=MOD, mlcc_ajuste=MLCC_FIT, diodos=DFIT, tl431=validar_tl431(), conectividad=con, n_mc=N_MC,
             configuracion=cfg, registro=resumen_registro(), verificacion_registro=verificar_registro(B),
             resumen=resumen(res, B), biseccion=bis, minutos_esta_corrida=(time.time() - t0) / 60,
             nota_tiempo="los casos ya presentes en simulacion_B_casos.jsonl no se recalculan; la corrida completa tomó unos 75 min en 4 núcleos")
    json.dump(R, open(os.path.join(HERE, "simulacion_B.json"), "w"), indent=1, ensure_ascii=False, default=float)
    print("listo", round(R["minutos_esta_corrida"], 1), "min")

if __name__ == "__main__":
    main()

# ------------------------------------------------------------------ formas de onda para las figuras (caso nominal)
def formas(dis="V3", var="V30", salida="simulacion_B_formas.json"):
    """Corre el caso nominal con registro de formas de onda (fase 1 completa; fase 2 alrededor del WAKE)."""
    B = boms()[dis]
    p = muestra(np.random.default_rng(1), dis, var, nominal=True)
    Tp = p["Tp"]; t1 = Tp + 0.05
    out = {}
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, ".spiceinit"), "w").write("set ngbehavior=psa\n")
        L, subs, _ = netlist(B, p, "normal", fase=1)
        nd = nodos(L)
        sig1 = "v(V_CF) v(V_R) v(VDD) i(Vline) v(G_Q) v(REF) v(HAB)"
        ctrl = ["run", f"meas tran tpor WHEN v(VDD)={p['u4']['vpor']:.3f} RISE=1", f"wrdata {d}/f1.txt {sig1}",
                "let nlast = length(time) - 1"] + [f"print v({n})[nlast]" for n in nd]
        open(os.path.join(d, "a.cir"), "w").write(armar(L, subs, f".tran 20u {t1:.4f} 0 1m uic", [], ctrl))
        r = subprocess.run([NGSPICE, "-b", "a.cir"], cwd=d, capture_output=True, text=True).stdout
        tpor = float(re.search(r"tpor\s*=\s*([-+0-9.eE]+)", r).group(1))
        fin = {k: float(v) for k, v in re.findall(r"^v\(([^)]+)\)\[nlast\] = ([-+0-9.eE]+)", r, re.M)}
        f1 = np.loadtxt(os.path.join(d, "f1.txt"))
        tw = t_wake(p, tpor, var)
        L2, subs2, _ = netlist(B, p, "normal", fase=2, t1=t1, ic=fin, t_por=tpor, var=var)
        ts = tw + p["u4"]["twake"] + 0.15 - t1
        ctrl2 = ["run", f"wrdata {d}/f2.txt v(V_CF) i(Vheat) v(WAKE) v(VDD) v(HAB)"]
        open(os.path.join(d, "b.cir"), "w").write(armar(L2, subs2, f".tran 100u {ts:.4f} 0 20m uic", [], ctrl2).replace(
            ".tran", ".tran"))
        subprocess.run([NGSPICE, "-b", "b.cir"], cwd=d, capture_output=True, text=True)
        f2 = np.loadtxt(os.path.join(d, "f2.txt"))
    t = f1[:, 0]
    def dec(m, k=2500):
        idx = np.where(m)[0]
        return idx[:: max(1, len(idx) // k)]
    i = dec(t <= t1)
    out["fase1"] = dict(t=t[i].tolist(), vcf=f1[i, 1].tolist(), vr=f1[i, 3].tolist(), vdd=f1[i, 5].tolist(),
                        iline=(-f1[i, 7]).tolist(), gq=f1[i, 9].tolist())
    z = (t >= 0.0050) & (t <= 0.00503)
    out["zoom"] = dict(t=t[z].tolist(), vr=f1[z, 3].tolist(), gq=f1[z, 9].tolist(), iline=(-f1[z, 7]).tolist(), ref=f1[z, 11].tolist())
    t2 = f2[:, 0] + t1
    j = dec((t2 >= tw - 0.05) & (t2 <= tw + 0.15))
    out["fase2"] = dict(t=t2[j].tolist(), vcf=f2[j, 1].tolist(), iheat=f2[j, 3].tolist(), wake=f2[j, 5].tolist(),
                        vdd=f2[j, 7].tolist(), hab=f2[j, 9].tolist())
    jj = dec(t2 <= t2[-1], 1500)
    out["largo"] = dict(t=t2[jj].tolist(), vcf=f2[jj, 1].tolist(), hab=f2[jj, 9].tolist(), vdd=f2[jj, 7].tolist())
    out.update(dis=dis, var=var, tpor=tpor, tw=tw)
    json.dump(out, open(os.path.join(HERE, salida), "w"))
    return out
