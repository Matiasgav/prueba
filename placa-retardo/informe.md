# Etapa de entrada sin zonas de riesgo: propuesta y comparación

Marcas: **[H]** hoja de datos o distribuidor (enlaces al final) · **[P]** dato del pedido · **[S]** simulado en ngspice 42 · **[C]** calculado · **[SUP]** supuesto.

## 1. Resultado

**Recomiendo la opción A.** Cambia dos cosas:

1. **Un vigía sobre C_F, activo durante toda la espera.** Si C_F no alcanza, deja al temporizador sin alimentación. No es una traba que se decide una vez: si la tensión cae antes del disparo, el temporizador se apaga y no acciona.
2. **Una entrada más simple.** Con el vigía ya no hacen falta el TL431, su cascodo ni el sensado de línea. Lo que se quita compensa casi todo lo que se agrega.

| | N10 | Opción A |
|---|---|---|
| Pulsos adversos simulados que dispararon débil | no simulado | **0 de 368 disparos** (1050 pulsos) [S] |
| Acciona con 10–21,25 V | – | 380 de 380 [S] |
| Precio | 1,662 USD [P] | ≈ +0,01 USD (entre −0,02 y +0,035) [C] |
| P3 | 1/8.084 [P] | ≈ 1/8.600 (peor conteo: 1/8.260) [C] |
| Consumo agregado | – | 1,6 µA [C] |

**Antes de adoptarla hay que cerrar dos cosas:** el margen a 10 V, que depende de la caída real del puente con poca corriente (§3.4), y el conteo de juntas y precios contra la lista real de N10, que no tuve.

## 2. Por qué alcanza con vigilar

La energía exige V_CF ≥ √(2·2,73·3,7·10⁻³/676·10⁻⁶ + 2,75²) = **6,12 V en el instante del disparo** [C]. Si el temporizador solo puede vivir con C_F por encima de ese valor, no importa cómo se cargó el capacitor:

- **Batería floja:** C_F no llega al umbral y el temporizador no arranca.
- **Pulso cortado:** igual. Además el vigía descarga C_F (≈ 1 mA), así el próximo pulso empieza limpio.
- **Subida lenta hasta sobretensión:** C_F queda en algún valor; si alcanza, acciona con energía, y si no, no arranca.
- **ESR de C_F y dV/dt:** pueden adelantar el umbral un instante, pero al terminar la carga el vigía vuelve a medir y corta.
- **Fuga de la línea flotante:** nada depende de "hay línea".
- **C_F con fuga excesiva:** una traba dispararía igual; el vigía no.

## 3. Opción A (recomendada): entrada simplificada + vigía discreto

### 3.1 Conexiones

`VR` = salida del puente, `CF` = C_F, `LOC` = C_loc, `LDO` = salida del HT7533, `VDD` = alimentación del TPL5010.

**Entrada**

| Pieza | Valor | Conexión |
|---|---|---|
| Q_in | PJM2309PSA (igual) | S=VR, G=G, D→R_s→CF |
| R_GS | 10 MΩ (era 10 kΩ) | VR–G |
| R_G | 10 MΩ (era 3,3 kΩ) | G–GND |
| Q_ov | **BC856B** (era BC846B) | E=VR, B=BZ, C=G |
| R_BO | 3,3 kΩ | VR–BZ |
| D_Z | BZT52C22 (igual) | cátodo=BZ, ánodo=Z |
| R_Z | 10 kΩ | Z–GND |

**Vigía**

| Pieza | Valor | Conexión |
|---|---|---|
| R_T / R_B | 3,9 MΩ / 3,0 MΩ, 1 % | LOC–N / N–GND |
| C_S | 10 nF X7R | N–GND |
| Q_A | BC856B | E=LDO, B=N, C=X |
| Q_K | BC856B | E=N, B=LDO, C=GND |
| Q_S | BC846B | C=VDD, B=X, E=GND |
| R_BE | 1 MΩ | X–GND |
| R_V | 3,3 kΩ | LDO–VDD (en serie) |
| R_H | 10 MΩ | N–VDD |
| R_BL | 10 MΩ | LDO–GND |

Los 100 nF del TPL5010 quedan en VDD, después de R_V.

**Se quitan** (8 piezas, 19 juntas): TL431B, Q_c, D6, 21,5 kΩ, 10 kΩ, C_REF, R_hy y la polarización de la base de Q_c [SUP: que sea un resistor].

### 3.2 Funcionamiento

- **Vigía.** Q_A compara V_LOC/2,3 con los 3,3 V del LDO, que hace de referencia (±3 % [H]). Si N está bajo, Q_A conduce y Q_S lleva VDD a menos de 0,1 V. Con C_F suficiente Q_A se corta y arranca el temporizador.
- **Histéresis.** R_H da ≈ 1 V, similar a lo que C_F cae durante la espera.
- **Durante el disparo.** C_loc (aislado por D2) y C_S sostienen la decisión mientras C_F se vacía.
- **Q_K** limita N a ≈ 0,6 V sobre el LDO. Sin él, Q_A vería ≈ 7 V inversos en base-emisor, con máximo de 5 V [H].
- **R_BL** evita que corrientes de fuga suban la salida del LDO, cuya hoja no promete absorber corriente.
- **Sobretensión.** D_Z y Q_ov cortocircuitan compuerta y fuente de Q_in. Los 10 MΩ son necesarios porque VR queda unido a C_F por el diodo de Q_in: con los valores viejos, un retorno fijo a masa drenaría ≈ 0,5 mA.

### 3.3 Los tres casos de riesgo, simulados

| Prueba [S] | Resultado |
|---|---|
| 1050 pulsos al azar (escalón, corte, rampa, caída, doble, rebotes) de 0,5 a 40 V, con tolerancias y −20/+35 °C | 368 disparos, 0 por debajo de 3,7 A²·ms; mínimo 3,88 |
| 380 pulsos de 300 ms entre 10 y 21,25 V | todos accionan; mínimo 9,55 A²·ms |
| Disparo justo en el umbral de corte (esquina más desfavorable, paso de 20 µs) | 3,83 A²·ms; 10 ms después ya no dispara |
| 10 V cortado a 2, 4, 6, 8 y 10 ms | no arranca (a 10 ms C_F queda en 7,4 V) |
| 10 V cortado a 12, 15, 20 y 40 ms | acciona, con C_F ≥ 7,5 V al disparar |
| Escalón de 30 y 40 V (zener nominal) | C_F < 1 mV |

En los barridos al azar el paso de cálculo es de 5 ms y la energía de cada corrida puede errar hasta ≈ 25 %. El respaldo firme es la tensión al disparar, que nunca bajó de 6,90 V (necesarios: 6,12 V), y la prueba del umbral con paso fino.

### 3.4 Umbrales

En V_CF, −20 a +35 °C, resistores 1 %, LDO ±4 % (3 % de hoja + deriva), dispersión de V_BE ±30 mV [SUP]:

| | Mínimo | Nominal | Máximo |
|---|---|---|---|
| Arranque | 7,28 V | 8,15 V | 8,69 V |
| Corte durante la espera | **6,30 V** | 6,94 V | 7,43 V |

- **Seguridad:** el corte mínimo (6,30 V) supera los 6,12 V necesarios. El arranque mínimo (7,28 V) supera el V0 requerido con el consumo nuevo (6,97 + 0,15 = 7,12 V).
- **U_SUB en la línea** [S]: 8,1 V mínimo, **8,8 V nominal**, 9,5 V máximo (con LDO ±3 % y 15 µA de base). Es más alto que los 8,35 V actuales.
- **U_OV en la línea** [S]: 22,8 a 25,7 V. C_F llegó como máximo a 24,76 V, solo 0,24 V por debajo de sus 25 V.

> **Margen a 10 V.** La simulación usa ≈ 0,5–0,6 V por diodo del puente, porque a los 300 ms la corriente ya es de µA. Con los 0,69 V del pedido, la peor esquina daría U_SUB = 8,69 + 1,38 = **10,07 V**: a 10 V no accionaría (tampoco dispararía débil). Hay que medir el MB10S a 10 µA. Si no alcanza, usar R_T y R_B de 0,5 %.

### 3.5 Consumo

Divisor 0,9 µA + R_BL 0,33 µA + compuerta 0,35 µA = **1,6 µA** a 7 V [C]. Efecto: 0,15 V más en V0.

### 3.6 Piezas nuevas (JLCPCB/LCSC, tramo de 1000 u, consulta del 27-12-2026) [H]

| Pieza | Código | USD | Cant. |
|---|---|---|---|
| BC856B LRC (alternativas: Hottech C181144 0,0083; onsemi C165609 0,0249) | C12734 | 0,0153 | 3 |
| BC846B Nexperia | C87062 | 0,0076 | 1 (y sale el de Q_ov) |
| 3,9 MΩ 1 % 0402 | C30329 | 0,0008 | 1 |
| 3,0 MΩ 1 % 0402 | C56582 | 0,0009 | 1 |
| 10 MΩ 1 % 0402 | C26082 | 0,0010 | 4 |
| 3,3 kΩ 1 % 0402 | C25890 | 0,0008 | 2 |
| 10 nF 50 V X7R 0402 | C60133 | 0,0016 | 1 |
| Sale: TL431BIDBZR TI | C41283 | 0,0416 | 1 |
| Sale: BAV70 Nexperia | C2501 | 0,0088 | 1 |

**Precio** [C]: materiales −0,0085 × 1,289 = −0,011; hasta 8 juntas netas × 0,0017 [SUP] = +0,014; uno o dos tipos netos × 0,003 [SUP] = +0,003 a +0,006. **Total ≈ +0,01 USD.** Si hoy usan un TL431 de ≈ 0,02 USD, sube a ≈ +0,035; con el BC856B más barato vuelve a ≈ +0,01. El tope estricto de N5 (+0,0024) no está asegurado.

### 3.7 Juntas y P3

- Se agregan 10 piezas y 23 juntas (hasta 12 y 27 si R_BO y R_Z no existen hoy). Netas: **+4 a +8 juntas**.
- **Críticas agregadas: 4** (R_T y R_V), verificado abriendo cada pieza en simulación.
- **Críticas quitadas: ≈ 12** (TL431 3, Q_c 3, 21,5 kΩ 2, polarización 2, D6 2) [SUP, sin ver el esquema]. Contando solo las indudables son 7.
- P3 ≈ 1,237·10⁻⁴ − 8 × 9·10⁻⁷ = 1,165·10⁻⁴ → **≈ 1/8.600**. Con el conteo mínimo: 1/8.260. Los semiconductores quedan parejos: salen 3 y entran 3.

### 3.8 Tensión máxima con 0–40 V sostenidos

| Pieza | Aplicada | Máximo de hoja [H] |
|---|---|---|
| Q_in, V_DS | 40 V | 60 V |
| Q_in, V_GS | 12,2 V [S] | ±20 V |
| Q_ov, V_CE | ≤ 12,2 V | 65 V (Hottech) |
| Q_A, V_EB inversa | 0,63 V [S] | 5 V |
| Q_A, Q_K, Q_S, V_CE | < 5 V | 65 V |
| D2, inversa | ≈ 24 V | 75 V |
| HT7533, entrada | ≈ 24,3 V | 30 V (33 V absoluto) |
| TPL5010, VDD | 3,46 V [S] | 5,5 V (6 V absoluto) |
| R_Z, potencia | ≈ 26 mW [C] | verificar según encapsulado |

### 3.9 Modos de falla (simulados a 7,5, 12,6, 21,25 y 30 V)

| Pieza | Abierto | Corto |
|---|---|---|
| R_T | **P3** | **peligrosa:** VDD sube con V_CF, daña el TPL5010 y a 7,5 V disparó débil. Se evita partiendo R_T en dos resistores en serie (+2 juntas críticas) |
| R_B | latente: sin protección | P3 |
| R_H | latente: pierde histéresis | P3 |
| C_S | latente: filo menos limpio | P3 |
| Q_A | latente: sin protección | P3 |
| Q_K | latente: V_EB inversa 4,7 V a 21 V | P3 |
| Q_S | latente: sin protección | P3 |
| R_BE | latente | latente: sin protección |
| R_BL | latente: VDD hasta 4,1 V | P3 |
| R_V | **P3** | funciona; carga al LDO al bloquear |
| R_G | P3 (igual que hoy) | pierde sobretensión |
| Q_ov, R_BO | latente: pierde sobretensión | Q_ov P3; R_BO latente |
| D_Z, R_Z | latente: pierde sobretensión | D_Z P3; R_Z latente |

En las corridas que dispararon, ninguna falla adelantó el disparo, pero mi modelo del TPL5010 no representa daño por exceso de VDD (R_T en corto). La **deriva** de R_T o R_B mueve el umbral ≈ 0,04 V por cada 1 %. Las latentes se detectan en fábrica con dos pulsos: 7,5 V no debe accionar y 30 V no debe cargar.

## 4. Opción B: entrada simplificada + detector integrado

- **Conexión:** la misma entrada de A. LOC → BAV99 (dos diodos en serie) → HT7050A-1 (VDD); salida de drenador abierto a VDD del TPL5010; R_V de 3,3 kΩ entre LDO y VDD.
- **Los tres riesgos:** los cubre por el mismo principio. Queda un filo de milivoltios si el corte coincide con el disparo, porque no hay filtro como C_S.
- **Umbral** [C, no simulado]: 5,0 V ±3 % [SUP] + tres caídas de diodo = 6,3 a 7,3 V en V_CF. Con 3–4 µA extra, U_SUB llega a **≈ 9,97 V**: sin margen a 10 V.
- **Piezas:** HT7050A-1 Holtek C39197 (0,0855), BAV99 C2500 (0,008).
- **Precio:** ≈ +0,04 USD. **Juntas:** 12 agregadas, 19 quitadas. **Críticas:** +2 / −12 → P3 ≈ 1/8.700.
- **Tensiones:** ≈ 23 V en el detector contra 30 V. Ese máximo y su consumo (3 µA) salen de un resumen de buscador: no pude abrir la hoja de Holtek.
- **Fallas:** detector abierto, latente; salida en corto, P3; BAV99 abierto, sin protección; BAV99 en corto, umbral ≈ 1 V más bajo (dispara débil).
- **Parecidos descartados:** H7070A-1 (C277940) soporta solo 16 V [H]. ABLIC S-19113 es ideal en lo técnico (4–10 V, ±1,5 %, 0,6 µA típico, 45 V [H]), pero no apareció en JLCPCB.

## 5. Opción C: N10 intacta + vigía

- **Conexión:** el vigía de §3.1 sin tocar la entrada. Umbral, fallas y tensiones del vigía, iguales a A.
- **Los tres riesgos:** los cubre. Consumo agregado: 1,25 µA.
- **Costo:** 10 piezas y 23 juntas, ninguna quitada: +0,06 a +0,10 USD.
- **P3:** +4 críticas y 3 semiconductores → ≈ 1/7.800, **peor que N10**.
- Sirve como prueba rápida sobre placas existentes, no para producción.

## 6. Opción D: vigía por el pin de reinicio del TPL5010

- **Conexión:** la de A, sin Q_S, R_V ni R_BE; el colector de Q_A va a DELAY/M_RST.
- **A favor:** la hoja dice que, si M_RST está activo durante el arranque, la lectura de R_EXT se aborta y se reinicia al soltarlo [H]. Ahorra 3 piezas y las 2 juntas críticas de R_V.
- **En contra:** Q_A debe sostener 1,5 V [H] sobre R_EXT, que para 45 s es ≈ 19,6 kΩ [C]: ≈ 77 µA. Eso obliga a un divisor unas tres veces más cargado (≈ 3 µA o más), y la dispersión de ganancia lleva U_SUB a **≈ 10,2 V**. Además, una fuga de Q_A durante la lectura altera el tiempo (P4).
- **Descartada** por C1.5 y consumo. Precio ≈ −0,01 USD; P3 ≈ 1/8.700.

## 7. Comparación

| | N10 | **A** | B | C | D |
|---|---|---|---|---|---|
| Precio vs. N10 (USD) | 0 | **≈ +0,01** | ≈ +0,04 | +0,06 a +0,10 | ≈ −0,01 |
| P3 estimada | 1/8.084 | **≈ 1/8.600** | ≈ 1/8.700 | ≈ 1/7.800 | ≈ 1/8.700 |
| Juntas críticas netas | 0 | **−8** | −10 | +4 | −10 |
| Consumo agregado (µA) | 0 | **1,6** | 3,4–4,4 | 1,25 | > 3 |
| Batería floja | no | **sí** | sí | sí | sí |
| Pulso cortado | no | **sí** | sí | sí | sí |
| Subida lenta | no | **sí** | sí | sí | sí |
| Acciona a 10 V con margen | sí | **sí\*** | no | sí\* | no |
| Respaldo | – | **simulada** | calculada | vigía simulado | calculada |

\* Sujeto a medir el puente (§3.4).

## 8. Lo que ninguna opción puede hacer

- **Accionar con un pulso muy corto.** Con 4,7 Ω y 676 µF, a 10 V hacen falta entre 10 y 12 ms [S]. Por debajo, lo correcto es no arrancar.
- **Eliminar matemáticamente el filo.** Todo comparador tiene un instante de decisión. En A dura ≈ 6 ms, unos 0,1 mV de C_F a la descarga normal de ≈ 15 mV/s; no encontré disparos débiles ahí.
- **Detectar un capacitor gastado.** El vigía mide tensión, no capacidad: con menos de 676 µF o más de 2,73 Ω, la energía deja de estar asegurada.

## 9. Verificar antes de adoptar

**En ngspice:** repetir con los modelos de cada fabricante (los BJT, diodos, MOSFET, zener y TPL5010 que usé son genéricos o de comportamiento [SUP]) y con la etapa real entre WAKE y las llaves: si carga VDD de forma continua, R_V baja la tensión.

**En banco:**
1. Caída del MB10S a 1–10 µA, a −20, 25 y 35 °C.
2. TPL5010 cuando VDD cae a 0,1 V: que WAKE no dé un pulso espurio (afecta P1). La hoja no lo especifica.
3. Lectura de R_EXT: el TPL5010 pide hasta 400 µA [H]; con R_V de 3,3 kΩ, VDD baja a 1,88 V, contra 1,8 V mínimo. Es un margen chico: si molesta, bajar R_V a 2,2 kΩ.
4. Fuga superficial: los nodos G y N son de MΩ. Conviene barniz y separar las pistas.
5. Umbrales de arranque y corte en 20 placas.

**En la lista real de N10:** que nada más use V_SEN, y el conteo de juntas críticas de §3.7.

## 10. Fuentes

- TPL5010: https://www.ti.com/lit/ds/symlink/tpl5010.pdf
- TL431: https://www.ti.com/lit/ds/symlink/tl431.pdf
- HT7533-1: https://datasheet.lcsc.com/datasheet/pdf/ac2531be7ef81eadd59508551a119a67.pdf
- PJM2309PSA: https://datasheet.lcsc.com/datasheet/pdf/683fae71bc0e6cd00f45a813bc47cf33.pdf
- BC856B Nexperia: https://datasheet.lcsc.com/datasheet/pdf/6c0edb818855f1ad14f21123b1527807.pdf
- BC856B Hottech: https://datasheet.lcsc.com/datasheet/pdf/866e992e4d81916cb46a80e1fc16d385.pdf
- BC846B Nexperia: https://datasheet.lcsc.com/datasheet/pdf/9c08b77694048fd16013146e693b7c14.pdf
- BAS116: https://datasheet.lcsc.com/datasheet/pdf/d3b5ec36e43267f5ce2745a030257855.pdf
- BZT52C22: https://datasheet.lcsc.com/datasheet/pdf/61190d79e0f948958471ae8476bcd111.pdf
- H7070A-1: https://datasheet.lcsc.com/datasheet/pdf/225acc0f461398df7a0faff6ecff3f32.pdf
- S-19113: https://www.ablic.com/en/doc/datasheet/automotive_voltage_detector/S19113xxxH_E.pdf
- HT7050A-1: https://www.lcsc.com/product-detail/C39197.html
- Precios: buscador de piezas de JLCPCB (https://jlcpcb.com/parts) por código. No abrí la hoja del BC856B de LRC (C12734): confirmar que cumpla lo mismo que las de Nexperia y Hottech.

## Anexo: repetir la simulación

Desde `sim/`, con ngspice y Python 3: `python3 dc.py` (umbrales), `python3 t1.py` (escalones, cortes y rampas), `python3 lim.py` (límites de línea), `python3 mc.py 150 31 riesgo` y `python3 mc.py 130 34 oper` (azar), `python3 razor2.py 10` (filo), `python3 fallas.py` (aperturas y cortos). `opcion_A_10V.cir` es la red completa.
