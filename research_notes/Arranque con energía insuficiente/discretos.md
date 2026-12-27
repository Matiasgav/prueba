# Circuitos discretos y semidiscretos micropotencia de UVLO / Schmitt / latch para habilitar una carga recién cuando el capacitor llega a un umbral

Convención: **[DS]** = valor leído de la hoja de datos o nota de aplicación primaria (con URL). **[NV]** = valor no leído de fuente primaria (estimación de ingeniería mía o dato de foro/blog): verificarlo o simularlo antes de usarlo. Los cálculos de corriente, juntas y umbrales para la placa (V_CF 940 µF, HT7533 + TPL5010) son **inferencias mías**, salvo que tengan cita.

Presupuesto de búsqueda: hice unas 20 llamadas (búsquedas web, fetch y extracción de PDFs con pdftotext). Los PDFs de TI (SLVS543S, SLVSDU6D, SLVS139Z, SNVA836A) y onsemi 2N6027 los leí completos en texto. La hoja de onsemi del MCR100 y la de Nexperia del BC846 no se pudieron bajar (el servidor devolvió HTML). El sitio solarbotics.net devolvió 503.

---

## 1. Circuitos clásicos micropotencia (Schmitt de dos transistores, latch PNP/NPN tipo tiristor, zener + transistor, "solar engines" BEAM)

### Takeaway
El problema de la placa es el mismo que resuelven los "solar engines" de BEAM: un capacitor se carga, un disparador por tensión cierra la llave y un **latch PNP/NPN (o PMOS/NPN) con realimentación desde el riel conmutado** mantiene la carga conectada hasta que el capacitor cae a ~1/3 del umbral. El Schmitt clásico de emisor común **no sirve**, porque siempre tiene un transistor conduciendo. La topología mínima viable es **disparador (zener o TL431) + NPN + PMOS + 3 resistores**. Llega a µA si se usan resistores de 10–22 MΩ, pero cada componente en serie con el camino de potencia agrega juntas críticas.

### Cited Findings
- **Solar engine Type‑1 (PNP 2N3906/2N2907 + NPN 2N3904/2N2222 + diodo + R1 1,8 k–15 k):** dispara a ~1,4 V ("0.7v + 0.7v = 1.4v") y se apaga cuando la tensión sobre el motor baja de ~0,65 V. La página no da la corriente de reposo. — [Talking Electronics, Robots p.2](https://www.talkingelectronics.com/projects/Robots/Page2.html)
- **Sun Eater I (Steven Bolt):** referencia con LED verde + 100 k, latch Q1/Q2, dos 470 k en serie, salida Q3/Q4 y 47 000 µF. "The circuit turns on at 2.8v and turns off at 1.5v". El latch se suelta cuando "the voltage on the lower 470k resistor is less than 0.6v". Cada diodo en serie con el LED sube el umbral de encendido ~0,7 V. Es exactamente la arquitectura "referencia de umbral + latch con realimentación por divisor desde el riel conmutado". — [Talking Electronics](https://www.talkingelectronics.com/projects/Robots/Page2.html)
- **Solar engine Type‑3 (por corriente):** un resistor sensor de 100 Ω en el camino de carga mantiene apagada la salida mientras la corriente de carga es alta, y dispara cuando la corriente cae (capacitor "lleno"). El umbral se adapta a la fuente y no es una tensión fija. — [Talking Electronics](https://www.talkingelectronics.com/projects/Robots/Page2.html)
- **1381 SE (detector de tensión 1381 + 2N3904 + 2N3906):** el 1381 solo tiene 0,2–0,3 V de histéresis. El SE la lleva a "2 - 4.6 V" porque, una vez que conduce el 2N3904, el 2N3906 le inyecta corriente de base y el 1381 queda fuera del lazo: "dropping the turn-off voltage to zero". — [d-circuits blog, 2010](https://d-circuits.blogspot.com/2010/04/1381-solar-engine-uses-1381-voltage.html) (fuente secundaria, no hoja de datos)
- El 1381 está discontinuado. Algunos reemplazos (por ejemplo el DS1817) "trigger once the top voltage is reached but never reset". Hace falta histéresis o un latch externo. — [electronics-lab forum](https://www.electronics-lab.com/forums/threads/miller-solar-engine-1381-replacement.262497/) (foro, [NV])
- **Latch de supervisor de TI:** Q1 PNP + Q3 NPN forman el latch, Q2 (N‑MOSFET) lo arma y hay 4 resistores. "Q3 will conduct current through R1 keeping Q1 turned on, regardless of the state of Q2". El latch se libera solo cuando VDD baja lo suficiente para que "either Q3 or Q1 transistors turn off". La nota no da la corriente de reposo. — [TI SNVA836A, "Latching a Voltage Supervisor"](https://www.ti.com/lit/pdf/snva836)
- **EDN Design Ideas 2004 (supercap con micropower comparator):** UVLO + divisor = 3 µA y comparador = 17 µA, total 20 µA. La histéresis de 0,5 V sale de un resistor. Es un orden de magnitud por encima de la meta de 1–2 µA. — [EDN Design Ideas 2004 (PDF)](https://www.edn.com/wp-content/uploads/EDN_Design_Ideas_2004_.pdf) (dato tomado del resumen del buscador, [NV] en detalle)
- Advertencia de la misma colección: perturbaciones de nA acopladas por un capacitor entre colector y base de un par regenerativo provocan "fierce regenerative action". Los latches de alta impedancia son sensibles a dV/dt y ruido. — [EDN Design Ideas 2004](https://www.edn.com/wp-content/uploads/EDN_Design_Ideas_2004_.pdf) ([NV], resumen del buscador)

### Inferences
- **Schmitt de dos transistores acoplados por emisor:** en cualquier estado conduce un transistor, así que consume continuamente V/R_E. **Descartarlo** para µA. [NV, topología estándar, no leída de fuente]
- **Topología recomendada para la placa (inferencia; conviene simularla en el mismo modelo que la versión de 22 juntas):**
  - Q_P = PMOS en serie entre V_CF y la entrada del HT7533, con fuente en V_CF.
  - R_GS de 10–22 MΩ entre gate y fuente.
  - Q_N = BC846B con colector al gate, emisor a GND y R_BE de base a GND.
  - R_FB del riel conmutado (drain del PMOS) a la base del NPN. Esa realimentación es la que latchea.
  - Disparo con **zener desde V_CF a la base** (con R serie) o con **TL431 tirando directo del gate**.
  - Liberación ≈ V_BE(nA)·(1 + R_FB/R_BE). Con V_BE ≈ 0,40–0,45 V a decenas de nA [NV] y R_FB/R_BE ≈ 5, suelta a ~2,4–2,7 V. Con −2 mV/°C [NV], entre −20 y 35 °C el umbral de suelta se mueve ±0,1 V × 6 ≈ ±0,35 V.
- **Partes:** 1 NPN, 1 PMOS, 3 resistores y el disparador (1 zener + 1 R, o el TL431 + divisor). Son ~6–7 componentes, contra 11 del prototipo (3 BJT + diodo + 7 R).
- **Juntas críticas:**
  - Las 2 juntas de potencia del PMOS (S, D) más el gate son críticas: si el gate se abre, el PMOS queda flotando.
  - El colector y el emisor del NPN y los dos extremos de R_FB son críticos: sin ellos no latchea, y al terminar el pulso el disparador suelta.
  - Total estimado **≈ 8–10 juntas críticas** [NV]. Para quedar en 4–6 hay que **reutilizar un PMOS que ya esté en serie** (ver sección 5) o aceptar que la función "no arranca si falla" agrega juntas críticas por diseño.
- **Corriente agregada durante la espera:** V_CF/R_GS + V_sw/(R_FB + R_BE). Con 22 MΩ y 22 MΩ + 4,7 MΩ a V_CF = 20 V da ≈ 0,9 + 0,75 = **≈1,7 µA**, y baja proporcionalmente con V_CF. El NPN necesita I_B ≈ 1 µA/β, o sea nA. Entra en la meta de 1–2 µA solo con resistores ≥ 10–22 MΩ.
- **Riesgos de los resistores de decenas de MΩ:**
  - fuga superficial de la placa con humedad o fundente: limpiar y, si hace falta, barnizar;
  - falso disparo por dV/dt durante la carga de 300 ms: el gate sigue a V_CF con τ = R_GS·C_iss. Con 22 MΩ y ~500 pF [NV], τ ≈ 11 ms. Con una rampa de ~100–200 V/s, el gate queda 1–2 V atrás y el PMOS puede encender a media carga. Mitigación: un C de 1–10 nF G‑S (agrega 2 juntas no críticas), o bajar R_GS.

### Gaps
- No pude leer las páginas originales de solarbotics.net (devolvieron 503), así que no tengo los valores de resistores del 1381 SE, del Miller SE ni del FLED SE, ni la corriente de reposo medida de ningún solar engine. Las páginas de Talking Electronics tampoco la dan.
- No encontré un Design Idea de EDN o Electronic Design con un latch UVLO discreto **medido** por debajo de 2 µA.

---

## 2. Familia TL431 / ATL431 / TLV431 / AZ431 como comparador UVLO de baja corriente

### Takeaway
Ningún TL431 sirve de comparador "de µA". El I_ref obliga a usar divisores de decenas a cientos de kΩ, y el I_min (80 µA en el ATL431LI, 0,4–1 mA en el TL431) hace que, con corriente de cátodo de µA, el dispositivo tenga poca ganancia y responda lento. Lo que sí sirve es **usar el TL431 solo como "set" durante el pulso de carga** (con la corriente que viene de la batería) y dejar que un latch BJT/MOS mantenga el estado. Una histéresis ancha (8 → 2,5 V) solo con un resistor de realimentación a REF da divisores de muy baja impedancia (mA), así que no es viable en micropotencia.

### Cited Findings
- **TL431B (TI SLVS543S, versión BI, −40…85 °C):** Vref 2483 / 2495 / 2507 mV a 25 °C. VI(dev) sobre el rango completo: 6 mV típico, 16 mV máximo (BC). **Iref 2 µA típ, 4 µA máx** (IKA = 10 mA, R1 = 10 kΩ). II(dev) 0,8 / 1,2 µA. **Imin 0,4 mA típ / 0,6 mA máx** (BC; 0,7 mA en BI/BQ; 1 mA máx en las versiones C, I, Q sin letra). **Ioff 0,1 µA típ / 0,5 µA máx** (VKA = 36 V, Vref = 0). — [TI TL431 SLVS543S](https://www.ti.com/lit/ds/symlink/tl431.pdf)
- La salida baja del TL431 en modo comparador (lazo abierto) es **~2 V**, no 0 V. — [TI SLVS543S §9.2.1.2.2](https://www.ti.com/lit/ds/symlink/tl431.pdf)
- **ATL431LI / ATL432LI (TI SLVSDU6D):** Vref 2475–2525 mV (grado A) y 2487–2512 mV (grado B). VI(dev) 6 / 17 mV (versión I) y 10 / 27 mV (versión Q). **Iref 0,2 µA típ / 0,4 µA máx.** II(dev) 0,1 / 0,3 µA. **Imin 65 µA típ / 80 µA máx.** **Ioff 0,1 µA típ / 1 µA máx** (VKA = 36 V). Rango de VKA de 2,5 a 36 V. — [TI ATL431LI SLVSDU6D](https://www.ti.com/lit/ds/symlink/atl431li.pdf)
- Comportamiento del ATL431LI como comparador:
  - Con RSUP = 10 kΩ (IKA = 500 µA) responde "much slower" que con 1 kΩ (5 mA). "operation near [IMIN 0.08 mA] could result in low gain, leading to a slow response".
  - Recomienda fijar el umbral por encima del error positivo y, para respuesta rápida, sobreexcitar REF ">10% of the internal VREF".
  - Recomienda un resistor de entrada < 10 kΩ para que Iref no mueva el umbral.
  - La REF "can not be left floating, as it needs IREF ≥ 0.4 µA".

  — [TI SLVSDU6D §11.2.1](https://www.ti.com/lit/ds/symlink/atl431li.pdf)
- **TLV431B (TI SLVS139Z):** Vref 1,234 / 1,24 / 1,246 V. Iref 0,1 / 0,5 µA. **IK(min) 55 µA típ / 100 µA máx.** **IK(off) 0,001 µA típ / 0,1 µA máx** (VKA = 6 V). VREF(dev) 6 / 20 mV (versión BI). **El TLV431 solo admite VKA hasta 6 V**; para 18 V existe el TLVH431. — [TI TLV431 SLVS139Z](https://www.ti.com/lit/ds/symlink/tlv431.pdf)

### Inferences
- **Costo del divisor por Iref (umbral de 8 V, error por Iref ≤ 0,3 V):**
  - TL431B (Iref máx 4 µA): R_top ≤ 75 kΩ, lo que da ~70 µA de divisor a 8 V.
  - ATL431LI (0,4 µA): R_top ≤ 750 kΩ → ~7 µA.
  - TLV431B (0,5 µA, Vref 1,24 V): ~8–9 µA.

  **Ninguno baja de 2 µA si el divisor queda colgado permanentemente de V_CF.** El TLV431 además requiere VKA ≤ 6 V (el TLVH431 llega a 18 V, y V_CF llega a ~23 V).
- **Remedio contra la fuga (ver sección 4):** que el extremo inferior del divisor y la alimentación del cátodo existan solo mientras dura el pulso de entrada. Así el TL431B que ya está en la placa puede funcionar con 0,5–1 mA de cátodo (por encima de Imin) sacados de la batería, y no de V_CF.
- **Precisión de umbral estimada entre −20 y 35 °C:**
  - TL431B + resistores al 1 %: Vref ±0,5 %, más una deriva < 16 mV en todo su rango, más ~2 % de los resistores, más Iref·R_top. Con R_top de 100 kΩ, ±(2,4 µA dispersión + deriva)·100 k ≈ ±0,25 V. En total **≈ ±3–5 % (±0,3–0,4 V a 8 V)** [NV, cálculo propio].
  - Zener a µA: ±10–15 % [NV]. Ver sección 1.
- **Histéresis ancha solo con el TL431:** el resistor de cátodo a REF da realimentación **negativa** (es la conexión de regulador), así que no sirve para histéresis. Para realimentación positiva hace falta un inversor, por ejemplo el drain del PMOS conmutado → R_H → REF.
  - Para encender a 8 V y apagar a 3 V, la relación del divisor tiene que pasar de 0,31 a 0,83, lo que obliga a R_H ≈ 0,2·R2.
  - Además el TL431 tendría que estar polarizado durante los 30–65 s de espera. Eso son decenas de µA en el mejor caso (ATL431), en contra de la meta.
  - **Conclusión: el TL431 solo para "set", el latch discreto para "hold".**

### Gaps
- No encontré la hoja de datos del AZ431 (Diodes Inc.) en esta pasada. Faltan su Iref e IKA(min): **[NV]**.
- Ninguna hoja de TI caracteriza el umbral del TL431 cuando la corriente de cátodo está por debajo de Imin (decenas de µA o menos). Si se usa el TL431 con alimentación de cátodo de alta impedancia, el comportamiento hay que medirlo o simularlo con un modelo confiable.

---

## 3. PUT, SCR, tiristor de gate sensible y SIDAC para descargar el capacitor

### Takeaway
Los tiristores integrados (PUT, SCR) necesitan corriente de valle o de mantenimiento de **decenas de µA a mA** para seguir conduciendo. Con una carga de ~3–5 µA (HT7533 + TPL5010) **no quedan latcheados**. Para mantenerlos habría que agregar un resistor de drenaje de ≥ 50 µA–5 mA, que vacía el capacitor durante la espera. Sirven para el pulso final al calefactor, no para el latch de habilitación. El par PNP/NPN discreto con resistores de MΩ es un tiristor con "holding current" programable a nA.

### Cited Findings
- **PUT 2N6027 / 2N6028 (onsemi), VS = 10 V, TC = 25 °C.** La hoja imprime "mA" en la columna de unidades; por la tipografía del PDF el símbolo es µA en Ip, Iv e IGAO. Los valores coinciden con los JEDEC conocidos, pero márquese **[verificar unidad]**.
  - Ip (RG = 1 MΩ): 2N6027 1,25 típ / 2,0 máx; 2N6028 0,08 / 0,15.
  - Ip (RG = 10 kΩ): 4,0 / 5,0 y 0,70 / 1,0.
  - **Iv (RG = 1 MΩ): 2N6027 18 típ / 50 máx; 2N6028 18 / 25.**
  - Iv (RG = 10 kΩ): mín 70 / 25, típ 150.
  - Iv (RG = 200 Ω): mín 1,5 / 1,0 mA.
  - VT 0,2–1,6 V (RG = 1 MΩ).
  - IGAO 1 típ / 10 nA máx a 40 V.

  — [onsemi 2N6027-D](https://www.onsemi.com/download/data-sheet/pdf/2n6027-d.pdf)
- **SCR MCR100‑6 (gate sensible, TO‑92 / SOT‑89):** IGT máx 200 µA (típ 10–40 µA según WAYON a VD = 12 V). **IH máx 5 mA** (WINSEMI, WAYON). Unisonic da 0,5 típ / 5 mA máx a 25 °C y 10 mA máx a −40 °C. Los listados de distribuidores no coinciden (4 mA, 15 µA), así que hay que tomar la hoja del fabricante concreto. — [resumen de búsqueda sobre hojas WINSEMI / WAYON / Unisonic](https://dtsheet.com/doc/605584/winsemi-mcr100-6), [UTC MCR100G](https://www.mikrocontroller.net/attachment/629771/UTC-Unisonic-Tech-MCR100G.pdf) ([NV] en detalle: no abrí los PDF)
- Existe una variante UJT/SCR del solar engine que "does the same job", pero la fuente no da valores. — [Talking Electronics](https://www.talkingelectronics.com/projects/Robots/Page2.html)

### Inferences
- Si se usara un PUT 2N6028 como latch de habilitación, harían falta ≥ 25 µA de Iv máx en la carga. Eso son 25 µA × 65 s ≈ 1,6 mC, contra Q = 940 µF × 8 V ≈ 7,5 mC: se pierde ~20 % de la carga a 8 V. **Descartado** [cálculo propio].
- Con SCR la cuenta es peor: I_H de 5 mA.
- El SIDAC tiene V_BO ≥ ~95 V típico [NV] y no aplica a 8 V.
- El PUT sí puede ser un **disparador de umbral** con fuga muy baja (IGAO ≤ 10 nA), pero necesita una referencia en el gate. Sin zener o TL431 no tiene umbral absoluto, y no resuelve el mantenimiento.

### Gaps
- No abrí la hoja de onsemi del MCR100 (la URL devolvió HTML). Los valores de IH, IL e IDRM son de resúmenes de terceros.
- No busqué datos de SIDAC.

---

## 4. Cómo evitar que el resistor de histéresis o el divisor drene el capacitor

### Takeaway
La técnica es alimentar todo lo que "mide" (divisor del TL431, cátodo del TL431, eventual realimentación de histéresis) **desde un nodo que solo existe durante el pulso de entrada**, y dejar en V_CF únicamente el latch de MΩ. Hay que tener cuidado con un camino espurio: cuando el pulso desaparece, el nodo de entrada se va a 0 V y puede **tirar del gate y disparar el latch** a través de diodos o del propio TL431.

### Cited Findings
- La REF del ATL431 "can not be left floating" (necesita IREF ≥ 0,4 µA). — [TI SLVSDU6D](https://www.ti.com/lit/ds/symlink/atl431li.pdf)
- La salida alta del TL431 en modo comparador "is equal to VSUP due to TL431 being open-collector". — [TI SLVS543S](https://www.ti.com/lit/ds/symlink/tl431.pdf)
- En el latch de supervisor de TI, el estado se borra solo cuando la alimentación cae lo suficiente para apagar Q1 o Q3 (la liberación por tensión es inherente al latch BJT). — [TI SNVA836A](https://www.ti.com/lit/pdf/snva836)

### Inferences (todas propias, simularlas)
- **Variante A, divisor con fondo conmutado.** R_top va de V_CF a REF y R_bot de REF a un NPN (BC846B) que solo conduce con el pulso: base desde V_IN por ~1 MΩ y R_BE. El cátodo del TL431 se alimenta desde V_IN por R_K de 4,7–10 kΩ (0,5–1 mA, por encima de Imin), y el TL431 tira del gate del PMOS o de la base del latch a través de un diodo BAV70.
  - Fuga en espera ≈ solo Ioff + fugas de diodos (nA).
  - Partes extra: 1 NPN + 2 R.
  - Pitfall: sin pulso, REF queda a V_CF por R_top con el cátodo a ~0 V. Está dentro de lo que permite Iref (abs. máx −0,05…10 mA [DS SLVS139Z, tabla abs. máx]), pero conviene verificar que no haya conducción REF→K en el modelo.
- **Variante B, cátodo desde V_IN y acople por diodo al gate.** Cuando termina un pulso que **no** llegó al umbral, V_IN cae a 0 V (por la carga de la entrada) y el diodo queda en directa desde el gate (a V_CF) hacia el cátodo del TL431, que está a ~0 V. **Eso dispara el latch justo en el caso que se quiere evitar.** Hay que acoplar con un transistor (el TL431 tira de la base de un PNP o el NPN del latch recibe corriente), no con un diodo directo al gate.
- **Variante C, zener en la base del NPN.** Antes del disparo no consume nada salvo I_R del zener (nA–µA [NV]). Después del disparo consume (V_CF − V_Z − V_BE)/R_S solo mientras V_CF > V_Z + V_BE; con R_S = 10 MΩ y V_CF = 20 V da ~1,2 µA. No necesita truco de alimentación por pulso, pero el umbral es más impreciso.
- **Histéresis por realimentación positiva:** que salga del **riel conmutado** (drain del PMOS) y no de V_CF. Antes del disparo ese riel está a 0 V y no consume. Después alimenta la base del NPN y es justamente la corriente de mantenimiento.

### Gaps
- No encontré una fuente publicada que describa la variante "divisor con fondo conmutado por el pulso de entrada" para TL431. Es diseño propio y no está verificada.

---

## 5. Ideas alternativas baratas (llave de carga regenerativa, ancho mínimo de pulso, RC de presencia, inhibir con TPL5010 o LDO)

### Takeaway
Las opciones que menos juntas agregan reutilizan piezas que **ya están en serie** o cambian el criterio de "¿arrancó con suficiente carga?" por "¿hay suficiente carga al disparar?". El RC de presencia mínima no protege contra un pulso que se corta después del tiempo de gating, ni contra una batería floja.

### Cited Findings
- El TLV431 tiene VKA máx 6 V; el TLVH431 llega a 18 V. Ninguno cubre directamente un V_CF de 23 V sin resistor de cátodo. — [TI SLVS139Z](https://www.ti.com/lit/ds/symlink/tlv431.pdf)
- Los supervisores comerciales (1381 y sus reemplazos) tienen histéresis chica (0,2–0,3 V), y algunos reemplazos latchean sin soltar. — [d-circuits](https://d-circuits.blogspot.com/2010/04/1381-solar-engine-uses-1381-voltage.html), [electronics-lab forum](https://www.electronics-lab.com/forums/threads/miller-solar-engine-1381-replacement.262497/)

### Inferences
- **Llave de entrada regenerativa (PJM2309 + TL431B existente).** Agregando realimentación positiva, la llave queda cerrada mientras dure el pulso. Mejora la histéresis de la entrada, pero **no** garantiza V_CF ≥ 8 V: si el pulso se corta antes de tiempo, la llave se abre igual. Solo resuelve "batería cerca del umbral", y únicamente si el umbral de entrada ya es mayor que 8 V más las caídas.
- **RC de presencia mínima (pulso ≥ X ms antes de habilitar).** Con batería de 10 V y la τ de carga del capacitor, el tiempo para llegar a 8 V depende de la batería, así que un tiempo fijo no equivale a una energía fija. Además, si el pulso se corta después de X ms, el timer arranca igual. Es débil como criterio.
- **Medir la energía al disparar, no al arrancar.** Que la etapa del calefactor solo actúe si V_CF ≥ V_min en el instante del disparo del TPL5010 (por ejemplo, el driver del calefactor alimentado a través de un umbral de zener). El efecto es "no actuar" en vez de "actuar débil". Hay que confirmar si eso es aceptable en el sistema, porque cambia el modo de falla. Puede requerir menos partes que el latch, porque no necesita memoria.
- **TPL5010 o LDO.** El HT7533 es de 3 terminales, sin enable [NV], así que la habilitación tiene que ser por la entrada (PMOS en serie) o por la referencia de masa del LDO, por ejemplo un NPN en el GND del LDO. Esta última opción tiene riesgo de corriente inversa y de que el TPL5010 arranque a medias: [NV]. No leí la hoja del TPL5010 en esta pasada. Que DONE o RSTn permitan inhibir el arranque queda **[NV]** y debe cubrirlo otra investigación.
- **Modos de falla del latch NPN + PMOS:**

  | Falla | Efecto |
  |---|---|
  | PMOS abierto | no actúa |
  | PMOS en corto | arranca siempre, como hoy |
  | NPN abierto | arranca solo mientras el disparador conduce y suelta al bajar de 8 V: actuación probablemente fallida |
  | NPN en corto | arranca siempre |
  | R_GS abierto | gate flotante: indefinido |
  | R_FB abierto | sin latch |
  | Zener en corto | arranca a ~0,6 V |

  En la mayoría de los casos **una sola falla hace que no actúe o que vuelva al comportamiento actual** (inferencia).

### Gaps
- No tengo la hoja del PJM2309 en esta pasada: faltan Vgs(th) y su capacidad de seguir en conducción con V_CF ≈ 2,5–3 V. Tampoco tengo la del HT7533: faltan dropout y si tiene enable. Hay que verificar ambos.
- No encontré fuentes sobre lógica de "pulso mínimo" aplicada a descargas de capacitor en pirotecnia o burn‑wire.
