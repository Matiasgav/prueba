"""Lista de componentes y conexiones del diseño A3 revisión B (fuente única).

La usan calculo.py (lista de materiales, costo, juntas por placa) y probabilidades.py
(juntas críticas para P3). Cada fila es una pieza o un grupo de piezas iguales:

  ref      designador(es)
  desc     valor y número de parte
  lcsc     código LCSC citado en la revisión A3 o "a elegir" (sin cotización)
  cant     cantidad por placa
  usd      precio unitario a 1000 u, con 4 decimales (precio LCSC de la revisión A3 o supuesto)
  usd_src  "LCSC" = verificado en LCSC el 24/12/2026 (bloque VERIFICADO); "A3" = heredado de la tabla 15 de A3, sin re-verificar;
           "sup" = supuesto sin cotización (pieza nueva en la revisión B)
  pkg      encapsulado previsto
  juntas   juntas de soldadura por pieza (pads soldados, incluidos los de soporte)
  crit     juntas por pieza cuya apertura impide el accionamiento (P3); 0 si la apertura
           no impide el accionamiento. Criterio en `por_que`.
  mano     True si la junta es soldada a mano (cables pasados y doblados en agujero pasante: terminación mecánica, V2b)
  red      conexiones (red: terminal)
  por_que  justificación del conteo de juntas críticas

Los valores de resistores y capacitores que cambian respecto de A3 se explican en el informe
(sección Circuito). Esta tabla reemplaza al esquema de A3 como descripción eléctrica completa.
"""

COMPONENTES = [
    # ---- entrada y bloqueo de carga -------------------------------------------------------
    dict(ref="J1", desc="Cables de línea IN A, IN B pasados y doblados en agujero pasante (terminación mecánica) y soldados", lcsc="—", cant=1, usd=0.0,
         usd_src="A3", pkg="2 agujeros", juntas=2, crit=2, mano=True,
         red="IN_A, IN_B", por_que="Un cable abierto impide la carga."),
    dict(ref="F1", desc="Fusible reponible PTC 30 V, I_hold ≈ 0,1 A", lcsc="a elegir", cant=1, usd=0.04,
         usd_src="A3", pkg="1206", juntas=2, crit=2, mano=False,
         red="IN_A → N1", por_que="Serie con la línea."),
    dict(ref="R_s", desc="4,7 Ω anti-pulso", lcsc="a elegir", cant=1, usd=0.01,
         usd_src="A3", pkg="1206", juntas=2, crit=2, mano=False,
         red="N1 → AC_A", por_que="Serie con la línea."),
    dict(ref="D3", desc="TVS bidireccional SMBJ15CA, 600 W", lcsc="a elegir", cant=1, usd=0.035,
         usd_src="A3", pkg="SMB", juntas=2, crit=0, mano=False,
         red="AC_A – IN_B", por_que="Abierta solo pierde la protección."),
    dict(ref="D1", desc="Puente rectificador MB10S", lcsc="C2488", cant=1, usd=0.018,
         usd_src="A3", pkg="MBS-4", juntas=4, crit=4, mano=False,
         red="~: AC_A, IN_B; +: V_R; −: GND", por_que="Los cuatro terminales conducen en una u otra polaridad (se cuentan todos)."),
    dict(ref="D6", desc="Doble diodo de cátodo común BAV70 (sensado del umbral)", lcsc="a elegir", cant=1, usd=0.005,
         usd_src="sup", pkg="SOT-23", juntas=3, crit=3, mano=False,
         red="A1: AC_A; A2: IN_B; K: V_SEN", por_que="Sin él el TL431 no ve la tensión del pulso."),
    dict(ref="R_U1", desc="24,9 kΩ 1 % (divisor del umbral, superior)", lcsc="básica", cant=1, usd=0.0012,
         usd_src="A3", pkg="0603", juntas=2, crit=2, mano=False,
         red="V_SEN → REF", por_que="Abierto: REF en 0, Q_in no cierra."),
    dict(ref="R_U2", desc="10,0 kΩ 1 % (divisor del umbral, inferior)", lcsc="básica", cant=1, usd=0.0012,
         usd_src="A3", pkg="0603", juntas=2, crit=0, mano=False,
         red="REF → GND", por_que="Abierto: carga con cualquier tensión (pierde el bloqueo, acciona)."),
    dict(ref="U_in", desc="Referencia TL431B (±0,5 %), umbral de carga", lcsc="a elegir", cant=1, usd=0.03,
         usd_src="A3", pkg="SOT-23", juntas=3, crit=3, mano=False,
         red="K: G_Q; A: GND; REF: REF", por_que="Cualquier terminal abierto deja Q_in sin mando."),
    dict(ref="R_GS", desc="3,3 kΩ (gate–source de Q_in)", lcsc="básica", cant=1, usd=0.0012,
         usd_src="A3", pkg="0603", juntas=2, crit=0, mano=False,
         red="V_R – G_IN", por_que="Abierto: el TL431 lleva la gate a fondo; Q_in igual cierra."),
    dict(ref="R_G", desc="3,3 kΩ (gate de Q_in al TL431)", lcsc="básica", cant=1, usd=0.0012,
         usd_src="A3", pkg="0603", juntas=2, crit=2, mano=False,
         red="G_IN – G_Q", por_que="Abierto: Q_in no cierra."),
    dict(ref="Q_in", desc="P-MOS AO3401A, llave de carga", lcsc="C15127", cant=1, usd=0.045,
         usd_src="A3", pkg="SOT-23", juntas=3, crit=3, mano=False,
         red="S: V_R; D: V_CF; G: G_IN", por_que="Serie con la carga."),
    # ---- almacenamiento ---------------------------------------------------------------------
    dict(ref="C_F", desc="Híbrido Panasonic EEHZK1E471P, 470 µF 25 V, AEC-Q200, versión estándar (P)",
         lcsc="C454344", cant=1, usd=0.52, usd_src="A3", pkg="ø10 × 10,2 SMD", juntas=4, crit=2, mano=False,
         red="+: V_CF; −: GND; 2 terminales de soporte a pads sin conexión",
         por_que="Los dos terminales eléctricos; los de soporte son mecánicos."),
    dict(ref="R_bleed", desc="10 MΩ", lcsc="básica", cant=1, usd=0.0012, usd_src="A3", pkg="0603", juntas=2, crit=0,
         mano=False, red="V_CF – GND", por_que="Abierto no impide el accionamiento."),
    # ---- alimentación del control -----------------------------------------------------------
    dict(ref="R_D2", desc="100 Ω (limita la corriente de carga de C_loc)", lcsc="básica", cant=1, usd=0.0012,
         usd_src="A3", pkg="0603", juntas=2, crit=2, mano=False,
         red="V_CF → N_D2", por_que="Serie con la alimentación del control."),
    dict(ref="D2", desc="Diodo BAS116H (fuga de pA)", lcsc="C74210", cant=1, usd=0.0212, usd_src="A3", pkg="SOD-123F",
         juntas=2, crit=2, mano=False, red="A: N_D2; K: V_LOC", por_que="Serie con la alimentación del control."),
    dict(ref="C_loc", desc="10 µF 25 V X7R", lcsc="C15850", cant=1, usd=0.017, usd_src="A3", pkg="0805", juntas=2,
         crit=2, mano=False, red="V_LOC – GND", por_que="Sin él VDD cae durante la descarga (modelo: P3 condicional)."),
    dict(ref="U2", desc="LDO Holtek HT7533-1, 3,3 V, 100 mA", lcsc="C14289", cant=1, usd=0.0764, usd_src="LCSC", pkg="SOT-89-3",
         juntas=3, crit=3, mano=False, red="VIN: V_LOC; GND; VOUT: VDD", por_que="Sin VDD no hay temporizador."),
    dict(ref="C4", desc="1 µF X7R (salida del LDO)", lcsc="C52923", cant=1, usd=0.003, usd_src="A3", pkg="0603",
         juntas=2, crit=0, mano=False, red="VDD – GND", por_que="Abierto: ruido en VDD (condicional en el modelo)."),
    dict(ref="C5", desc="100 nF X7R", lcsc="C1525", cant=1, usd=0.002, usd_src="A3", pkg="0603", juntas=2, crit=0,
         mano=False, red="VDD – GND", por_que="Desacople."),
    dict(ref="D5", desc="Zener 4,7 V de baja fuga (clamp de VDD)", lcsc="a elegir", cant=1, usd=0.011, usd_src="A3",
         pkg="SOD-323", juntas=2, crit=0, mano=False, red="VDD – GND", por_que="Abierto solo pierde el clamp."),
    # ---- temporizador -------------------------------------------------------------------------
    dict(ref="U4", desc="Temporizador TI TPL5010DDCR (−40 a +105 °C)", lcsc="C473912", cant=1, usd=0.1949, usd_src="LCSC",
         pkg="SOT-23-6", juntas=6, crit=5, mano=False,
         red="1 VDD; 2 GND; 3 DELAY: R_T; 4 DONE: N_DN; 5 WAKE; 6 RSTn sin conexión",
         por_que="RSTn no se usa; los otros cinco son necesarios."),
    dict(ref="C_U4", desc="100 nF X7R (desacople de U4)", lcsc="C1525", cant=1, usd=0.002, usd_src="A3", pkg="0603",
         juntas=2, crit=0, mano=False, red="VDD – GND", por_que="Desacople."),
    dict(ref="R_T", desc="Resistor de tiempo, 0,1 %, 25 ppm/°C (valor por variante)", lcsc="a elegir", cant=1,
         usd=0.008, usd_src="A3", pkg="0603", juntas=2, crit=2, mano=False, red="DELAY – GND",
         por_que="Abierto: el intervalo no se programa."),
    dict(ref="R_DN", desc="1 MΩ 1 % (flanco único de DONE)", lcsc="básica", cant=1, usd=0.0012, usd_src="sup",
         pkg="0603", juntas=2, crit=2, mano=False, red="VDD – N_DN", por_que="Sin flanco de DONE puede no haber WAKE."),
    dict(ref="C_DN", desc="4,7 µF X7R 16 V 10 % (flanco único de DONE)", lcsc="a elegir", cant=1, usd=0.006, usd_src="sup", pkg="0805",
         juntas=2, crit=2, mano=False, red="N_DN – GND", por_que="Abierto: el flanco llega durante la lectura de R_T."),
    # ---- habilitación -------------------------------------------------------------------------------
    dict(ref="Q5A", desc="N-MOS AO3400A, retardo de habilitación, superior del par en serie (V3, A3B.10)", lcsc="C20917", cant=1,
         usd=0.0467, usd_src="LCSC", pkg="SOT-23", juntas=3, crit=0, mano=False,
         red="G: N_H; D: HAB; S: N_S5",
         por_que="Gate abierta que deja Q5A conduciendo: Q5B igual libera HAB. Drain o source abiertos liberan HAB desde el arranque (latente)."),
    dict(ref="Q5B", desc="N-MOS AO3400A, retardo de habilitación, inferior del par en serie (V3, A3B.10)", lcsc="C20917", cant=1,
         usd=0.0467, usd_src="LCSC", pkg="SOT-23", juntas=3, crit=0, mano=False,
         red="G: N_H; D: N_S5; S: GND",
         por_que="Gate abierta que deja Q5B conduciendo: Q5A igual libera HAB. Drain o source abiertos liberan HAB desde el arranque (latente)."),
    dict(ref="R_H", desc="1,3 MΩ 1 % (descarga de las gates de Q5A y Q5B)", lcsc="básica", cant=1, usd=0.0012, usd_src="A3",
         pkg="0603", juntas=2, crit=2, mano=False, red="N_H – GND",
         por_que="Abierto: las gates de Q5A y Q5B no se descargan y HAB queda a masa (P3)."),
    dict(ref="C_H", desc="10 µF 25 V X5R 1206 (acople VDD → gates de Q5A y Q5B; Samsung CL31A106KBHNNNE)", lcsc="C13585", cant=1,
         usd=0.0465, usd_src="LCSC", pkg="1206", juntas=2, crit=0, mano=False, red="VDD – N_H",
         por_que="Abierto: Q5A y Q5B nunca conducen y se pierde el tiempo mínimo (latente)."),
    dict(ref="J5", desc="Lazo de habilitación: dos cables pasados y doblados en agujero pasante y soldados", lcsc="—", cant=1, usd=0.0,
         usd_src="A3", pkg="2 agujeros", juntas=2, crit=0, mano=True, red="N_L, GND",
         por_que="Abierto equivale a lazo cortado (habilita antes: latente)."),
    dict(ref="R_L", desc="100 Ω (serie del lazo)", lcsc="básica", cant=1, usd=0.0012, usd_src="A3", pkg="0603",
         juntas=2, crit=0, mano=False, red="HAB – N_L", por_que="Abierto equivale a lazo cortado (latente)."),
    dict(ref="R6", desc="100 kΩ (pull-down de la gate de Q2)", lcsc="básica", cant=1, usd=0.0012, usd_src="A3",
         pkg="0603", juntas=2, crit=0, mano=False, red="HAB – GND", por_que="Abierto: gate sin pull-down (latente)."),
    dict(ref="C9", desc="4,7 nF X7R (gate–source de Q2)", lcsc="básica", cant=1, usd=0.002, usd_src="A3", pkg="0603",
         juntas=2, crit=0, mano=False, red="HAB – GND", por_que="Abierto: pierde inmunidad a dV/dt."),
    # ---- llaves y salida ----------------------------------------------------------------------
    dict(ref="R11", desc="1 kΩ (WAKE a la gate de Q4)", lcsc="básica", cant=1, usd=0.0012, usd_src="A3", pkg="0603",
         juntas=2, crit=2, mano=False, red="WAKE → G4", por_que="Serie de la orden de accionamiento."),
    dict(ref="R10", desc="100 kΩ (pull-down de la gate de Q4)", lcsc="básica", cant=1, usd=0.0012, usd_src="A3",
         pkg="0603", juntas=2, crit=0, mano=False, red="G4 – GND", por_que="Abierto: gate sin pull-down (latente)."),
    dict(ref="Q4", desc="N-MOS AO3400A (mando de Q1)", lcsc="C20917", cant=1, usd=0.043, usd_src="A3", pkg="SOT-23",
         juntas=3, crit=3, mano=False, red="G: G4; D: N_8; S: GND", por_que="Sin Q4 no enciende Q1."),
    dict(ref="R8", desc="10 kΩ (serie entre la gate de Q1 y el drain de Q4)", lcsc="básica", cant=1, usd=0.0012, usd_src="A3",
         pkg="0603", juntas=2, crit=2, mano=False, red="G1 – N_8", por_que="Serie del mando de Q1."),
    dict(ref="R7", desc="100 kΩ (gate–source de Q1, en paralelo con DZ y C8)", lcsc="básica", cant=1, usd=0.0012, usd_src="A3", pkg="0603",
         juntas=2, crit=0, mano=False, red="V_CF – G1", por_que="Abierto: gate de Q1 sin pull-up (latente)."),
    dict(ref="DZ", desc="Zener 10 V (limita V_GS de Q1)", lcsc="a elegir", cant=1, usd=0.011, usd_src="A3",
         pkg="SOD-323", juntas=2, crit=0, mano=False, red="K: V_CF; A: G1", por_que="Abierto: sin límite de V_GS en sobretensión."),
    dict(ref="C8", desc="4,7 nF X7R (gate–source de Q1)", lcsc="básica", cant=1, usd=0.002, usd_src="A3", pkg="0603",
         juntas=2, crit=0, mano=False, red="V_CF – G1", por_que="Abierto: pierde inmunidad a dV/dt."),
    dict(ref="Q1", desc="P-MOS AO3401A, llave del lado alto", lcsc="C15127", cant=1, usd=0.045, usd_src="A3",
         pkg="SOT-23", juntas=3, crit=3, mano=False, red="S: V_CF; D: LOAD+; G: G1", por_que="Serie con el elemento calefactor."),
    dict(ref="R12", desc="10 kΩ (WAKE hacia ACT_B)", lcsc="básica", cant=1, usd=0.0012, usd_src="A3", pkg="0603",
         juntas=2, crit=2, mano=False, red="WAKE → ACT_B", por_que="Serie de la orden de accionamiento de Q2."),
    dict(ref="R9", desc="1 kΩ (ACT_B a la gate de Q2)", lcsc="básica", cant=1, usd=0.0012, usd_src="A3", pkg="0603",
         juntas=2, crit=2, mano=False, red="ACT_B → HAB", por_que="Serie de la orden de accionamiento de Q2."),
    dict(ref="Q2", desc="N-MOS AO3400A, llave del lado bajo", lcsc="C20917", cant=1, usd=0.043, usd_src="A3",
         pkg="SOT-23", juntas=3, crit=3, mano=False, red="G: HAB; D: LOAD−; S: GND", por_que="Serie con el elemento calefactor."),
    dict(ref="J4", desc="Cables del elemento calefactor pasados y doblados en agujero pasante (terminación mecánica) y soldados", lcsc="—", cant=1, usd=0.0, usd_src="A3",
         pkg="2 agujeros", juntas=2, crit=2, mano=True, red="LOAD+, LOAD−", por_que="Serie con el elemento calefactor."),
]

# Resistores agrupados en la tabla 15 de A3 como "Resistores (13)": R_bleed, R6–R12, R_D2 y los
# cuatro del umbral (R_U1, R_U2, R_GS, R_G). La revisión B agrega R_DN.



# ---- precios y códigos verificados en LCSC el 24/12/2026 (página de producto, escala de 1000 u).
# Reemplazan los valores heredados de A3 donde la página identifica fabricante, modelo y encapsulado.
LCSC_FECHA = "24/12/2026"
VERIFICADO = {
    "C_F": dict(lcsc="C242138", usd=0.3854, pkg="ø10 × 10,2 SMD",
                desc="Híbrido Panasonic EEHZK1E471P, 470 µF 25 V, AEC-Q200, versión estándar (P)"),
    "U2": dict(lcsc="C14289", usd=0.0764, pkg="SOT-89-3", desc="LDO Holtek HT7533-1, 3,3 V, 100 mA"),
    "U4": dict(lcsc="C473912", usd=0.1949, pkg="SOT-23-Thin-6", desc="Temporizador TI TPL5010DDCR (−40 a +105 °C)"),
    "Q_in": dict(lcsc="C15127", usd=0.0469), "Q1": dict(lcsc="C15127", usd=0.0469),
    "Q4": dict(lcsc="C20917", usd=0.0467), "Q2": dict(lcsc="C20917", usd=0.0467),
    "Q5A": dict(lcsc="C20917", usd=0.0467), "Q5B": dict(lcsc="C20917", usd=0.0467),
    "D1": dict(lcsc="C2488", usd=0.0187, desc="Puente rectificador MB10S (MDD, MB10S-50MIL); la fuga del informe es de la hoja onsemi"),
    "D2": dict(lcsc="C74210", usd=0.0401, desc="Diodo Nexperia BAS116H,115 (fuga de pA)"),
    "C_loc": dict(lcsc="C15850", usd=0.0143, desc="10 µF 25 V X5R (Samsung CL21A106KAYNNNE)"),
    "C4": dict(lcsc="C15849", usd=0.0067, desc="1 µF 50 V X5R (salida del LDO; Samsung CL10A105KB8NNNC)"),
    "C5": dict(lcsc="C14663", usd=0.0035, desc="100 nF 50 V X7R (Yageo CC0603KRX7R9BB104)"),
    "C_U4": dict(lcsc="C14663", usd=0.0035, desc="100 nF 50 V X7R (desacople de U4; Yageo CC0603KRX7R9BB104)"),
}
for _c in COMPONENTES:
    if _c["ref"] in VERIFICADO:
        _c.update(VERIFICADO[_c["ref"]]); _c["usd_src"] = "LCSC"

def tipo_pieza(c):
    """Tipo de pieza para el costo de alimentadores: el código LCSC si lo hay; si no, el valor de la descripción."""
    return c["lcsc"] if c["lcsc"] not in ("a elegir", "básica", "—") else c["desc"].split(" (")[0].split(", ")[0]

def resumen():
    smd = sum(c["juntas"] * c["cant"] for c in COMPONENTES if not c["mano"])
    mano = sum(c["juntas"] * c["cant"] for c in COMPONENTES if c["mano"])
    crit_smd = sum(c["crit"] * c["cant"] for c in COMPONENTES if not c["mano"])
    crit_mano = sum(c["crit"] * c["cant"] for c in COMPONENTES if c["mano"])
    piezas_smd = sum(c["cant"] for c in COMPONENTES if not c["mano"])
    materiales = sum(c["usd"] * c["cant"] for c in COMPONENTES)
    tipos = len({tipo_pieza(c) for c in COMPONENTES if not c["mano"]})
    return dict(juntas_smd=smd, juntas_mano=mano, criticas_smd=crit_smd, criticas_mano=crit_mano,
                piezas_smd=piezas_smd, materiales_usd=materiales, tipos_de_pieza=tipos)


if __name__ == "__main__":
    import json
    print(json.dumps(resumen(), indent=1, ensure_ascii=False))
