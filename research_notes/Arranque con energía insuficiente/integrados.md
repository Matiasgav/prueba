# Integrados para habilitar el temporizador solo si V_CF ≥ ≈ 7,5–8 V y mantenerlo hasta ≈ 2,5–3 V (supervisores, detectores, comparadores, LDO con EN, latch)

Nota de método: todo lo citado con URL se leyó en esa página (fabricante, LCSC/JLCPCB o resultado de búsqueda que resume una página LCSC). Lo marcado **[NO VERIFICADO]** sale de memoria o de deducción y hay que confirmarlo con la hoja de datos. Los sitios de analog.com (LTC1540, LTC2955, MAX9117) devolvieron HTTP 503 durante la búsqueda, así que esos datos quedan como no verificados. No pude leer los precios en las páginas de producto de LCSC/JLCPCB porque el contenido dinámico no se renderiza. Los únicos precios con fuente son los que resume la búsqueda sobre listados LCSC (CN61CN33 y UMW HT7039S).

## 1. Supervisores / detectores de tensión que aguantan V_CF (≥ 23–25 V) con Iq de µA

### Takeaway
Con alimentación directa desde V_CF hasta ≈ 23 V, la opción barata es la familia Holtek HT70xx(A-1) y sus clones chinos (UMW HT70xxS, Siproin H70xxA-1, QNHCHIP QN70xxA-1). Operan hasta 24–30 V con ≈ 3 µA, y el HT7070A tiene umbral fijo de 7,0 V. Su histéresis es de apenas ≈ 5 % (0,35 V). Ningún detector de catálogo trae la histéresis de 8 V → 2,5 V (relación ≈ 3,2:1) ni un latch integrado. Ese comportamiento hay que construirlo con realimentación externa o con un latch. Las piezas TI de 36–65 V (TPS3701, TPS3760) cumplen la tensión, pero tienen Iq de 7 µA o histéresis máxima de 13 %, y cuestan mucho más que 0,02 USD **[precio NO VERIFICADO]**.

### Cited Findings
**TI TPS3760** (supervisor de 65 V):
- Alimentación de 2,7 a 65 V, Iq de 1 µA típ. — [TI TPS3760](https://www.ti.com/product/TPS3760)
- Exactitud del umbral: 1,5 % máx. entre 2,7 y 36 V, y 1 % en la opción de 800 mV — [TI TPS3760](https://www.ti.com/product/TPS3760)
- Histéresis seleccionable de 2 % a 13 % en pasos de 1 %. Para umbrales menores a 8 V también hay histéresis fija de 0,5/1/1,5/2/2,5 V — [TI TPS3760](https://www.ti.com/product/TPS3760)
- Salida open-drain, push-pull o complementaria. Tiene opción de umbral ajustable, con la calculadora TPS37-ADJ-CALC para resistores y retardos — [TI TPS3760](https://www.ti.com/product/TPS3760)
- Encapsulado SOT-23-THN (DYY) de 14 pines. La página da dimensiones inconsistentes: 4,2 × 3,26 mm en la tabla y 4,1 × 1,9 mm en la descripción — [TI TPS3760](https://www.ti.com/product/TPS3760)
- La página no muestra precio — [TI TPS3760](https://www.ti.com/product/TPS3760)

**TI TPS3701** (detector de ventana de 36 V):
- Alimentación de 1,8 a 36 V, Iq de 7 µA típ. — [TI TPS3701](https://www.ti.com/product/TPS3701)
- Exactitud de 0,25 % típ. y 0,75 % en temperatura; histéresis de 5,5 mV típ. — [TI TPS3701](https://www.ti.com/product/TPS3701)
- Salidas OUTA/OUTB open-drain activo-bajo, toleran 25 V — [TI TPS3701](https://www.ti.com/product/TPS3701)
- Encapsulado SOT-23-THN de 6 pines, 2,9 × 2,8 mm — [TI TPS3701](https://www.ti.com/product/TPS3701)

**TI TPS3710 y TLV6700** (referencia de 400 mV, SENSE separado de VDD):
- TPS3710: alimentación de 1,8 a 18 V, Iq de 5,5 µA típ., exactitud de 0,25 % típ. y 1 % en temperatura, histéresis de 5,5 mV. Salida open-drain activo-bajo hasta 18 V, umbral ajustable hasta 400 mV. Encapsulados SOT-23-THN-6 (DDC) y WSON-6 de 1,5 × 1,5 mm — [TI TPS3710](https://www.ti.com/product/TPS3710)
- TLV6700: alimentación de 1,8 a 18 V, Iq de 5,5 µA típ. Referencia de 400 mV con 0,5 % máx. a 25 °C y 1 % en temperatura. Histéresis de 5,5 mV, salidas open-drain hasta 18 V, encapsulados SOT-23-6 y WSON-6 — [TI TLV6700](https://www.ti.com/product/TLV6700)

**TI TPS3840** (nano-power, 10 V):
- Alimentación de 1,5 a 10 V, Iq de 300 nA típ. y 700 nA máx., exactitud de 1 % típ. y 1,5 % máx. — [TI TPS3840](https://www.ti.com/product/TPS3840)
- Histéresis de 100 mV típ. para V_IT− de 1,6 a 3,0 V, y de 200 mV para V_IT− de 3,1 a 4,9 V — [TI TPS3840](https://www.ti.com/product/TPS3840)
- Variantes de salida: DL open-drain activo-bajo, PL push-pull activo-bajo, PH push-pull activo-alto. Encapsulado SOT-23-5 — [TI TPS3840](https://www.ti.com/product/TPS3840)

**Holtek HT70xx / HT70xxA-1:**
- HT70xx (hoja Rev. 1.60): tensión de operación V_DD de 1,5 a 24 V. Máximo absoluto de +26 V, salvo el HT7022A, que es de 13 V. Encapsulados TO-92 y SOT-89 — [Holtek HT70XX datasheet (copia 100y.com.tw)](https://www.100y.com.tw/pdf_file/HOLTEK_HT70XX.pdf). El PDF tiene marca de agua y la extracción de texto salió parcialmente ilegible. La tabla de histéresis indica V_HYS de ≈ 0,02–0,05–0,1 × V_DET (mín/típ/máx) y exactitud de ±5 %, pero conviene releer el PDF.
- HT7070A: V_DET = 7 V, histéresis de 0,35 V, ±5 %, salida NMOS open-drain activo-bajo — resumen de búsqueda sobre la hoja Holtek ([html.alldatasheet HT7070A](https://html.alldatasheet.net/html-pdf/64475/HOLTEK/HT7070A/1297/7/HT7070A.html)), fuente secundaria
- HT7024A-1 (LCSC C73714): alimentación de 1,5 a 30 V, Iq de 3 µA, umbral de 2,4 V ±3 %, salida open-drain activo-bajo, 200 µs de timeout, SOT-89-3, −40 a +85 °C. La histéresis existe pero no figura el valor — [LCSC C73714](https://www.lcsc.com/product-detail/C73714.html)
- JLCPCB clasifica C73714 como parte "Extended" y no muestra precio — [JLCPCB C73714](https://jlcpcb.com/partdetail/HoltekSemicon-HT7024A_1/C73714)
- Hay clones en LCSC: Shanghai Siproin H7070A-1 (C277940, SOT-89-3) — [LCSC C277940](https://lcsc.com/product-detail/Supervisor-and-Reset-ICs_Shanghai-Siproin-Microelectronics-H7070A-1_C277940.html); QNHCHIP QN7024A-1 — [LCSC C42447788](https://www.lcsc.com/product-detail/C42447788.html); UMW HT7039S / HT7022S / HT7024S en SOT-23 — [LCSC datasheet UMW HT7039S](https://www.lcsc.com/datasheet/lcsc_datasheet_2311091737_UMW-Youtai-Semiconductor-Co---Ltd--HT7039S_C2842952.pdf)

**Precios LCSC de detectores SOT-23 de bajo costo** (resumen de búsqueda sobre los listados):
- CN61CN33 (Consonance): ≈ 0,0275 USD en el tramo 3000+ y ≈ 0,0241 USD en 9000+ — [LCSC CN61CN33 datasheet/listado](https://www.lcsc.com/datasheet/lcsc_datasheet_1810241227_ShangHai-Consonance-Elec-CN61CN33_C84113.pdf)
- UMW HT7039S: ≈ 0,0292 USD en 3000+ y ≈ 0,0271 USD en 9000+ — [LCSC UMW HT7039S](https://www.lcsc.com/datasheet/lcsc_datasheet_2311091737_UMW-Youtai-Semiconductor-Co---Ltd--HT7039S_C2842952.pdf)
- UMW HT7022S: ≈ 0,08 USD en el tramo 5+ — mismo resumen de búsqueda
- El resumen concluye que, a volumen, los detectores SOT-23 más baratos rondan 0,024–0,03 USD y no 0,01 USD — mismo resumen de búsqueda

**Torex, ABLIC y Nisshinbo:**
- Torex XC6135: ≈ 44 nA de Iq, con detección desde 0,5 V. El pin SENSE separado permite detectar tensiones altas. No encontré versión de 36 V — resumen de búsqueda ([eepower](https://eepower.com/new-industry-products/high-precision-voltage-detectors-with-operational-instability-prevention/), [Mouser XC6136](https://www.mouser.co.uk/c/?q=XC6136))
- ABLIC S-19110: detector automotriz de 36 V con entrada SENSE, 125 °C, SOT-23-6, retardo externo — [ABLIC S-19110 datasheet (Mouser)](https://www.mouser.com/datasheet/2/360/S19110JxxA_S19110RxxA_E-2604485.pdf). ABLIC S-19114: 36 V, SOT-23-5 — [ABLIC S-19114 (Mouser)](https://www.mouser.com/datasheet/2/360/S19114xxxA_E-3159027.pdf). No verifiqué su Iq.
- Nisshinbo R3119: detector de 36 V de entrada que detecta hasta 12 V sin divisor, SOT-23-5 / DFN1820-6 — [Mouser R3119](https://www.mouser.fr/new/nisshinbo/ricoh-r3119-voltage-detector)

### Inferences
- **El HT7070A o un clon (V_DET = 7,0 V, ≤ 24 V, ≈ 3 µA) es el único candidato que entra en el presupuesto de costo.** Se conecta directo a V_CF con 3 juntas (SOT-89 o SOT-23). El orden de precio es ≈ 0,03 USD (CN61/UMW), algo por encima del objetivo de 0,02 USD.
  - Solo da arranque en ≈ 7,35 V y corte en ≈ 7,0 V (±5 %). Así, el temporizador se apagaría a los pocos segundos de descarga.
  - Si el HT70xx solo da permiso de arranque, igual hace falta un latch de mantenimiento con un transistor extra o realimentación, por ejemplo la salida del LDO retroalimentando el gate del switch. Eso suma juntas.
- **Su Iq de ≈ 3 µA ya supera el objetivo de 1–2 µA.** Salvo que el detector quede desconectado después del disparo, por ejemplo si el latch lo puentea, conviene un detector nano-power (TPS3840 ≈ 0,3 µA o XC6135 ≈ 44 nA). Pero esos son de ≤ 10 V o 6 V **[XC6135/XC6136 6 V NO VERIFICADO]** y necesitan protección o divisor desde V_CF.
- **Con un detector de pin SENSE separado (TPS3760, TPS3710, XC6135, S-19110) se puede ensanchar la histéresis.** Se agrega un resistor de la salida al nodo del divisor: al habilitar, la salida tira del divisor hacia arriba y baja el umbral efectivo de caída.
  - Llegar a 8 V → 2,5 V exige que el detector siga operando con V_DD ≈ 2,5 V. El TPS3760 tiene V_DD mín de 2,7 V, al límite.
  - Para esto, un latch es más simple y robusto que la histéresis.
- **El TPS3760 con histéresis fija de 2,5 V no alcanza:** 8 V → 5,5 V, no 2,5 V. Además tiene 14 pines y costo alto.

### Gaps
- No pude leer los precios 1k de LCSC/JLCPCB para HT7070A-1, TPS3760, TPS3701 ni TPS3840: las páginas de producto no devolvieron la tabla de precios.
- No confirmé la Iq ni la histéresis exactas de la variante "A-1" del HT70xx (la página de Holtek salió vacía), ni la Iq de ABLIC S-191xx y R3119.
- No investigué Rohm BD48/BD49, Microchip MCP111/131, MAX16052, Ricoh R3111/R3112/R3117 ni SGM/Fine Made. De memoria, todos los BD48/BD49, MCP1xx, R311x y XC61C son de ≤ 6–10 V de alimentación **[NO VERIFICADO]**, así que no aguantan V_CF directo.

## 2. Comparadores nano-power con referencia interna e histéresis

### Takeaway
Los comparadores con referencia interna son todos de ≤ 5,5–11 V (TLV3012 de 1,8 a 5,5 V con 2,8 µA; LTC1540 ≈ 2–11 V **[NO VERIFICADO]**). Para usarlos desde V_CF de 3–23 V hay que alimentarlos con un pre-regulador o un zener de µA, lo que suma piezas y corriente. Ninguno es mejor que un detector para este presupuesto.

### Cited Findings
- TLV3012: alimentación de 1,8 a 5,5 V (el "B" desde 1,65 V). Iq de 2,8 µA típ. y 5 µA máx. (el "B" 3,1 µA máx.). Referencia interna de 1,242 V con 1 % inicial y 100 ppm/°C máx. — [TI TLV3012](https://www.ti.com/product/TLV3012)
- TLV3012: solo la versión "B" trae histéresis integrada. Salida push-pull, encapsulados SOT-23-6 y SC70-6 — [TI TLV3012](https://www.ti.com/product/TLV3012)
- LTC1540 y MAX9117: analog.com respondió 503 y no se pudo leer — [ADI LTC1540](https://www.analog.com/en/products/ltc1540.html), [ADI MAX9117](https://www.analog.com/en/products/max9117.html)

### Inferences
- De memoria **[NO VERIFICADO]**:
  - LTC1540: ≈ 0,3 µA, referencia de 1,182 V, pin HYST para histéresis ajustable, alimentación de 2 a 11 V.
  - MAX9117: 1,6–5,5 V, ≈ 0,6 µA, referencia de 1,252 V.
  - TLV3691: 0,9–6,5 V, 75 nA, sin referencia.
- Para alimentarlos desde V_CF hay que usar el riel de 3,3 V. Pero el LDO es justamente lo que se quiere habilitar. Hace falta entonces un regulador auxiliar o un zener con resistor serie, que a 23 V y 1 µA pide megohms y pierde regulación.
- La variante sensata sería que el comparador viva del 3,3 V y gobierne su propio latch: arranca otro circuito y el comparador solo sostiene. Eso no resuelve el arranque condicionado sin un detector previo.
- Todos cuestan del orden de 0,3–1 USD **[NO VERIFICADO]**, mucho más que 0,02 USD.

### Gaps
- No hay precios ni datos verificados de LTC1540, MAX9117/9119, MAX40000, TLV7031/7041, TLV3691 ni NJU7xxx: no pude acceder.

## 3. LDO con EN / UVLO preciso (¿el propio LDO puede hacer el gating?)

### Takeaway
El TPS709 (2,7–30 V, 1 µA, con EN) podría reemplazar al HT7533 y aceptar un EN gobernado por el detector o el latch. Pero los EN de LDO son umbrales lógicos (típicamente ≈ 0,4/1,2 V **[NO VERIFICADO]**) con poca histéresis, no comparadores precisos. No encontré un LDO de ≥ 24 V con EN de umbral preciso y gran histéresis. El TPS7A02 es de 1,5 a 6 V y no sirve directo desde V_CF.

### Cited Findings
- TPS709: Vin de 2,7 a 30 V, Iq de 1 µA típ., salidas fijas de 1,2 a 6 V (incluye 3,3 V). Encapsulados WSON-6 de 2 × 2 mm y SOT-23-5. La página no lista los umbrales de EN ni el UVLO — [TI TPS709](https://www.ti.com/product/TPS709)
- TPS7A02: Vin de 1,5 a 6,0 V, Iq de 25 nA típ. (3 nA deshabilitado), "smart enable" con pulldown interno. No lista umbrales de EN — [TI TPS7A02](https://www.ti.com/product/TPS7A02)

### Inferences
- El TPS709 con EN atado a un divisor de V_CF da un arranque aproximado. Sin histéresis grande se apagaría apenas V_CF baje unos pocos % del umbral, así que solo sirve con un latch: la salida de 3,3 V realimentada al EN mediante diodo o resistor mantiene el EN alto mientras haya salida.
  - Ese "auto-latch" funciona si el EN acepta 3,3 V como alto. Se mantiene hasta que V_CF ≈ V_OUT + dropout, y por debajo de eso la salida cae y el latch se suelta solo: es un comportamiento deseable.
  - El arranque exacto lo fija el umbral de EN, de ±10–20 % **[NO VERIFICADO]**.
  - Esta idea es una inferencia: hay que validar los umbrales y la corriente de EN en la hoja de datos.
- El HT7533 no tiene EN; la familia HT75xx/HT73xx-con-EN quedó sin verificar.

### Gaps
- Faltan los umbrales de EN e histéresis del TPS709, y el precio LCSC frente al HT7533 (≈ 0,076 USD, dato del enunciado).
- No investigué TPS7A25, TLV760, TPS715, ME6203, XC6216, XC6701, XC6220 ni LP2951.

## 4. Load switches / ideal diodes con UVLO

### Takeaway
No investigado a fondo (presupuesto de búsquedas agotado). De memoria **[NO VERIFICADO]**, TPS22916/TPS22917, LM66100 y TPS2116 son de ≤ 5,5–6 V de entrada, así que no aguantan V_CF de 23 V. Además, su UVLO es interno y fijo (≈ 1,x V), no de 7,5 V.

### Cited Findings
- No encontré fuentes en esta pasada.

### Inferences
- Con ese rango de tensión quedan descartados para conmutar V_CF directo.

### Gaps
- Faltan todos los datos verificados de este grupo.

## 5. PMIC de energy harvesting y partes con latch integrado

### Takeaway
No encontré ningún supervisor económico con latch "dispara y queda encendido hasta un UVLO bajo". Las referencias conceptuales son los PMIC de harvesting (bq25570 VBAT_OK con umbrales OV/OK programables independientes; LTC3588 PGOOD con histéresis) y los controladores on/off con latch (LTC2955: 1,5–36 V, ≈ 1,2 µA; MAX16054). Todo esto es **[NO VERIFICADO]**: ADI respondió 503 y no busqué los datos de TI. Cuestan de 1 a 3 USD **[NO VERIFICADO]**, fuera de presupuesto.

### Cited Findings
- La página del LTC2955 no estuvo accesible (503) — [ADI LTC2955](https://www.analog.com/en/products/ltc2955.html)

### Inferences
- **El bq25570 implementa el "arranque alto / corte bajo" con dos umbrales separados** (VBAT_OK_HYST y VBAT_OK_PROG) y un comparador con estado. Es el mismo patrón que se busca, implementado con un comparador y realimentación.
- **Para este proyecto, el equivalente barato es detector + latch**, que puede hacerse de dos formas:
  - un HT70xx de 7 V (≈ 0,03 USD) dispara un latch de dos transistores (PNP+NPN, tipo tiristor) o el auto-latch por EN del LDO (sección 3);
  - un latch discreto con divisor y zener que haga las dos cosas.
- Ningún integrado de catálogo cumple a la vez ≤ 0,02 USD, ≤ 2 µA y una relación de histéresis de ≈ 3:1.

### Gaps
- Faltan los datos verificados de bq25570, LTC3588, TPS62740, LTC2955 y MAX16054.
