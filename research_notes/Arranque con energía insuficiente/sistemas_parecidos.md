# Sistemas parecidos: cómo la industria evita disparar con energía insuficiente en un capacitor

Contexto: placa de liberación de lastre (pulso de 300 ms de batería de taladro → C = 940 µF → TPL5010 cuenta 30–65 s → descarga en calefactor que corta un hilo). Problema: con carga parcial el timer arranca igual y actúa con energía insuficiente.

Convención: todo lo que no está citado a fuente primaria (hoja de datos, nota de aplicación, patente, manual) está marcado **[no primario]** o figura en "Inferencias".

---

## 1. Airbag ECU y drivers pirotécnicos (ST L9680 / L9965P / L99BM2P)

### Takeaway
En airbags la estrategia NO es "un comparador que habilita el disparo cuando VER ≥ umbral". Es: (a) mantener la reserva siempre regulada en una ventana alta (boost con histéresis: regula a 18–24 V, recarga si cae a 16–22 V), (b) dimensionar C para el peor caso desde el **borde inferior** de esa ventana, (c) medir C y ESR periódicamente con ADC y reportar falla al micro, y (d) controlar la **corriente** del disparo y verificar con un contador que la corriente estuvo sobre el umbral el tiempo programado (prueba de energía entregada, a posteriori). El micro (software de seguridad) decide; el IC no tiene una inhibición de disparo "por VER bajo" en la lista de inhibiciones del pyrofuse driver.

### Cited Findings
- L9680: boost de reserva seleccionable 23 V / 33 V ±5 %, con diagnóstico de valor y ESR del capacitor de reserva; drivers de squib hasta 25 V de tensión de disparo. — [ST L9680 product page](https://www.st.com/en/automotive-analog-and-power/l9680.html)
- L9680: el capacitor de reserva se carga con una fuente de corriente constante integrada de 65 mA nominal ("un capacitor de 10 mF se carga en ~4 s a 24 V"); la fuente sólo se activa por SPI en modo ACTIVE y en los demás modos está apagada para desacoplar ERBOOST de VER. — [L9680 datasheet DS11615 Rev 8, §6.4](https://www.st.com/resource/en/datasheet/l9680.pdf)
- L9680: diagnóstico del capacitor de reserva "independiente de la corriente de fuga y del nivel de boost": se descarga con corriente I durante T y se recarga con la misma I durante T; con tres lecturas de ADC (Vstart, Vstop, Vend, tomadas con ambas fuentes apagadas para no incluir caída en ESR) se calcula C = 2·I·T / (Vstart + Vend − 2·Vstop). La fuga se cancela porque aparece con signo opuesto en descarga y carga. Timeout de descarga 350 ms por temas térmicos. ESR: descarga con corriente 10× mayor y se mide el escalón. — [L9680 datasheet §6.5](https://www.st.com/resource/en/datasheet/l9680.pdf)
- L9680: los diagnósticos de los lazos incluyen "SSxy, SFx and VER voltage status", procesados por un ADC algorítmico de 10 bits, en modo bajo nivel (el usuario controla tiempos) o alto nivel (máquina de estados interna). — [L9680 datasheet §8.5](https://www.st.com/resource/en/datasheet/l9680.pdf)
- L9680: disparo con corriente regulada mínima 1,20 A o 1,75 A, tiempo programable en pasos de 0,1 ms hasta 4,032 ms. — [L9680 datasheet §5.2 y §8.1.1](https://www.st.com/resource/en/datasheet/l9680.pdf)
- L9680: "Deployment current monitoring": un comparador detecta cuando la corriente de salida supera ITHDEPL; un contador incrementa sólo mientras la corriente cumple el valor programado, se pausa si cae y continúa si se recupera; el valor queda en el registro DCMTSxy. El flag "deploy success" se setea al vencer el timer de disparo. — [L9680 datasheet §8.1.4–8.1.5](https://www.st.com/resource/en/datasheet/l9680.pdf)
- L9680: el comando de disparo requiere estado ARMING/SAFING (lógica de safing independiente + desbloqueo SPI DEPEN), y el comando expira tras un tiempo programable (máx. 500 ms). — [L9680 datasheet §8.1.2, registro DEPCOM](https://www.st.com/resource/en/datasheet/l9680.pdf)
- L9680: el comparador VER_VBATMON_COMP (=1 cuando VER < VBATMON + Vver_vbatmon_th) se usa en la lógica de descarga del ER al apagar, no como permiso de disparo. — [L9680 datasheet Fig. 15](https://www.st.com/resource/en/datasheet/l9680.pdf)
- L9965P/L99BM2P (pyrofuse): el boost de reserva regula entre 18 y 24 V (ERBST_SET) y se "despierta" para recargar cuando VER cae al umbral VER_WKUP seleccionable entre 16 y 22 V → la reserva vive en una ventana con histéresis. — [ST AN6194 §3.2](https://www.st.com/resource/en/application_note/an6194-single-channel-pyrofuse-driver--stmicroelectronics.pdf)
- AN6194: dimensionamiento Cmin = I_DEPLOY · t_DEPLOY / ΔV_DROP, con el peor caso tomado desde el **umbral mínimo de wake-up** (16 V) hasta la tensión mínima de operación (6 V): 1,5 A × 1,05 ms / 10 V ≈ 200 µF; valor típico recomendado 2 × 330 µF en paralelo "por degradación por temperatura y envejecimiento". Opcional: resistencia de descarga ~1 kΩ al apagar. — [ST AN6194 §2.2](https://www.st.com/resource/en/application_note/an6194-single-channel-pyrofuse-driver--stmicroelectronics.pdf)
- AN6194: la etapa tiene realimentación de corriente en lazo cerrado y puede hacer 1–4 reintentos automáticos (retardo 0,5–2 ms) según éxito/falla del disparo; reporta FIRE_GOOD, FIRE_END_BY_FAULT, DEPLOY_CNT, FIRE_INHIBIT. — [ST AN6194 §1, §3.5, registros](https://www.st.com/resource/en/application_note/an6194-single-channel-pyrofuse-driver--stmicroelectronics.pdf)
- AN6194: las causas de inhibición de disparo enmascarables son ERBST_OV, fallas de FET, pérdida de GND del boost, PS_OV y CRC de NVM; no figura un "VER bajo" como inhibición. — [ST AN6194 §3.7, Tabla 2](https://www.st.com/resource/en/application_note/an6194-single-channel-pyrofuse-driver--stmicroelectronics.pdf)
- L9678: subir la tensión de reserva con boost permite capacitores más chicos para almacenar la energía de disparo aun con pérdida de batería. — [búsqueda; ST L9678 AN dm00106071](https://www.st.com/resource/en/application_note/dm00106071-l9678-user-configurable-airbag-stmicroelectronics.pdf) **[sólo snippet]**
- NXP MC33789 tiene secciones de boost/energy reserve y diagnóstico de ESR del capacitor de reserva. — [NXP ARDRM reference manual](https://nxp.com.cn/docs/en/reference-manual/ARDRM.pdf) **[sólo índice visto]**
- Patente antigua (US 5,420,790) de circuito de reserva para airbag: conecta la reserva al circuito de disparo cuando la tensión de ignición cae por debajo de un umbral. — [USPTO 5420790](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5420790) **[sólo snippet]**

### Inferences
- El patrón automotriz es "energía garantizada por diseño + diagnóstico", no "gate de disparo por tensión". Se garantiza que la reserva esté siempre por encima de un piso (ventana del boost) y se dimensiona C desde ese piso.
- Lo trasladable a la placa: medir/comparar en el propio capacitor, fijar el umbral en el piso que asegura la energía (no en el nominal), y controlar corriente/tiempo en la carga. La verificación de C/ESR con ADC es excesiva para 1,7 USD.
- "Autarkía" (mantener el disparo tras perder batería) se resuelve en el dimensionado (sumar consumo del IC, IBASE_NORM ≈ 2,4 mA, durante el tiempo de autarkía), no con un umbral.

### Gaps
- No encontré un valor numérico normativo de "tiempo de autarkía" ni texto ISO 26262 específico (norma paga). No pude leer AN5023 (L9680) ni los datasheets de NXP MC33797 / Infineon / Bosch en texto completo.

---

## 2. Detonadores electrónicos

### Takeaway
En detonadores la carga del capacitor de disparo es un paso explícito de la secuencia (comando de carga separado del de fuego), y varias patentes describen medir la tensión del capacitor justo antes de disparar y sólo disparar si supera un umbral (p. ej. ≥160 V); también hay medición antes/después de la descarga para confirmar el tiro.

### Cited Findings
- US 8,161,877 (sistemas electrónicos de disparo): opcionalmente, justo antes de accionar el circuito de disparo, el sistema mide la tensión acumulada en el capacitor; en una realización debe ser al menos 160 V. — [USPTO 8161877](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8161877) **[snippet de búsqueda; no pude abrir el texto completo]**
- US 9,915,513 / US 10,605,578: "circuito de detección de tiro" que mide la tensión del capacitor de disparo antes y después de descargarlo en la cabeza de ignición (y en una reivindicación, tras recargar). — [USPTO 9915513](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9915513), [USPTO 10605578](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10605578) **[snippet]**
- USH1068 (CMOS para detonadores): la lógica vigila la tensión del capacitor de disparo y anula ("DUD") la espoleta si detecta tensión prematura (sentido inverso: protección contra carga indebida). — [Google Patents USH1068](https://patents.google.com/patent/USH1068) **[snippet]**
- US 6,173,651: los detonadores reciben órdenes sucesivas (cargar/descargar capacitor, luego fuego) y devuelven datos para que la unidad de control verifique la secuencia. — [Google Patents US6173651](https://patents.google.com/patent/US6173651) **[snippet]**
- US 7,107,908: diagnóstico de "firing readiness" (continuidad/resistencia del elemento, dispositivos incompatibles en el bus). — [Google Patents US7107908B2](https://patents.google.com/patent/US7107908B2/de) **[snippet]**

### Inferences
- El patrón es "comando de carga → verificación de tensión → recién ahí se acepta el fuego". El equivalente barato: que el timer no arranque hasta que un comparador confirme V ≥ umbral (o que la descarga final esté condicionada a V ≥ umbral).

### Gaps
- No obtuve documentación de producto de Orica/Dyno Nobel ni el texto completo de las patentes (la descarga del texto completo falló); los umbrales y la histéresis concretos de ASICs comerciales no están verificados.

---

## 3. Liberaciones oceanográficas (burn wire / thermal knife) y CubeSats

### Takeaway
En estos sistemas el criterio es casi siempre: fuente de batería (no capacitor), **corriente controlada** (≈1,6 A típicos en nichrome), **tiempo de quemado acotado** (segundos), **realimentación de liberación** (microswitch) con timeout, y **reintentos**. Prueba de batería bajo carga antes de desplegar. No encontré un caso de "capacitor + umbral" en este nicho.

### Cited Findings
- Diseño de tesis: fuente de corriente constante para el nichrome, independiente de la resistencia del hilo y de la tensión del bus; mientras haya la potencia mínima, la corriente es constante; corriente que causaba falla por sobrecalentamiento en vacío: 1,90 A. — [core.ac.uk thesis](https://core.ac.uk/download/77520444.pdf) **[snippet]**
- Proyecto estudiantil: 1,60 A para cortar, quemado de 2–6 s. — [CU Boulder cube3](https://www.colorado.edu/aerospace/sites/default/files/attached-files/cube3_for.pdf) **[snippet]**
- Patentes de burn wire: corriente constante 1,60 ± 0,05 A (30 AWG nichrome). — [USPTO 10266284](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10266284), [USPTO 10705239](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10705239) **[snippet]**
- Patente de circuito autorregulado: demasiada corriente desintegra el hilo, muy poca no lo calienta lo suficiente; ambos casos son falla de despliegue; recomienda monitor de corriente high-side. — [USPTO 10742115](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10742115) **[snippet]**
- Ex-Alta 1: microswitch sostenido por la amarra; al abrirse (o por timeout) el micro apaga el thermal knife y registra el evento en telemetría. — [Albertasat burn wire paper](https://redmine.albertasat.ca/redmine/attachments/download/124/StefansBurnwirePaper.pdf) **[snippet]**
- AcubeSAT: switches táctiles que cambian de estado al quemarse las líneas; driver = switch de potencia BD2069FJ con protección de sobrecorriente alimentando resistencias de 6,8 Ω. — [arXiv 2310.16134](https://arxiv.org/pdf/2310.16134) **[snippet]**
- CuPID: lección aprendida — el software marcó "desplegado" tras un único intento y no reintentó; recomiendan reintentos automáticos si se detecta despliegue fallido. — [arXiv 2304.04702](https://arxiv.org/pdf/2304.04702) **[snippet]**
- RS DesignSpark: el circuito de quemado es tan barato que se puede duplicar o triplicar. — [DesignSpark CubeSat parte 2](https://www.rs-online.com/designspark/build-a-cubesat-satellite-that-actually-works-part-2-make-it-reliable) **[no primario, blog]**
- Sub Sea Sonics AR-50: prueba de batería en aire bajo carga de 270 Ω midiendo entre link y bobina durante el comando de erosión. — [manual AR-50-AA](https://manuals.online/sub-sea-sonics/marine-equipment/ar-50-aa/user-manual/uvvw) **[manual vía agregador]**
- Releases con ranging (estilo Benthos): pueden consultar estado de batería sin liberar. — [Desert Star ARC-1XD](https://desert-star-systems-llc1.odoo.com/page/arc-1xd)
- Liberaciones por corrosión del hilo en agua de mar: tiempo de liberación impredecible. — [USPTO 10801534](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10801534) **[snippet]**

### Inferences
- Para un corte de hilo por calor lo que manda es potencia × tiempo sobre el calefactor; un capacitor que descarga exponencialmente da un pulso de potencia decreciente: la energía útil depende de la tensión inicial al cuadrado. De ahí que el umbral deba ponerse en tensión, al nivel que da la energía mínima con margen.
- Reintento/duplicación es barato y es práctica habitual.

### Gaps
- No encontré documentación pública de WHOI, Sea-Bird, EdgeTech, Teledyne Benthos o Argo sobre el circuito de quemado (umbral de batería, control de corriente). No hallé ningún diseño burn-wire alimentado por capacitor con chequeo de carga.

---

## 4. Flash fotográfico (y CDI / boyero / soldadora por descarga)

### Takeaway
El flash es el caso clásico: un detector de umbral en el propio capacitor principal (lámpara de neón + resistencia, o zener/tiristor) da "listo", y el sistema sólo dispara (o la cámara sólo ajusta exposición) con esa señal. Se reconoce que el neón es impreciso, y por eso hay diseños de dos umbrales (mínimo usable y casi lleno).

### Cited Findings
- US 4,630,916: neón que empieza a conducir a ~230–290 V con ~100 µA, su salida avisa a la secuencia de control que el flash está listo. — [Google Patents US4630916A](https://patents.google.com/patent/US4630916A/enExample) **[snippet]**
- Patente de indicador de carga: la ignición de la lámpara de efluvio no está fijada con exactitud respecto de la tensión de carga; proponen fijar el umbral cerca de la tensión de mantenimiento. — [USPTO 4145637](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/4145637) **[snippet]**
- Detección en dos etapas: neón a la tensión mínima para que funcione el strobo + tiristor/breakover cerca del máximo. — [Google Patents US4384776](https://patents.google.com/patent/US4384776) **[snippet; atribución a esta patente específica no verificada]**
- Si el disparo ocurre antes de carga adecuada, la luz es insuficiente; se detecta carga completa para habilitar el control de la cámara. — [USPTO 4494850](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/4494850) **[snippet; atribución no verificada]**
- Cámara descartable: luz "ready" de neón a ~270 V y sensor con zener a ~330 V (carga completa) que corta el cargador; resistencia de descarga para evitar que estática reinicie el cargador. — [USPTO 5761541](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5761541) **[snippet]**

### Inferences
- Dos umbrales = histéresis funcional: "carga completa" corta el cargador; "listo mínimo" habilita el disparo. Es exactamente el patrón aplicable (comparador con histéresis sobre el capacitor).

### Gaps
- CDI, energizadores de boyero y soldadoras por descarga: no encontré fuentes primarias en las búsquedas realizadas. **[no primario, conocimiento general]**: los boyeros suelen disparar el tiristor por un circuito temporizado o por un umbral (diac/neón) en el capacitor; no verificado.

---

## 5. Hold-up / respaldo con supercap (ADI LTC3350, TI, etc.)

### Takeaway
En respaldo, el comparador de power-fail mira la **entrada** para decidir cargar o respaldar; la energía del capacitor se garantiza por dimensionado (½CV² entre V cargado y V mínimo útil, con margen por ESR, pérdidas y envejecimiento). Los umbrales se programan con divisor resistivo, con histéresis opcional.

### Cited Findings
- LTC3350: modo carga vs. respaldo determinado por la tensión en PFI; umbral de power-fail, tensión de carga y tensión mínima de respaldo programables con resistencias; la hoja de datos incluye un divisor PFI con histéresis agregada. — [ADI: Supercap Backup Circuit…](https://www.analog.com/en/resources/technical-articles/supercap-backup-circuit-provides-reliable-uninterrupted-power.html), [LTC3350 datasheet](https://wcm-cce.cldnet.analog.com/media/en/technical-documentation/data-sheets/ltc3350.pdf) **[snippets]**
- LTC4041 (otro part): PFI con umbral descendente ~1,19 V, 40 mV de histéresis, retardo PFI→PFO 0,5 µs. — [LTC4041 datasheet](https://www.analog.com:443/media/en/technical-documentation/data-sheets/LTC4041.pdf) **[snippet]**
- ADI RAQ 179: dimensionar con ½CV² vs. energía requerida; la ESR también afecta el tiempo de respaldo. — [ADI RAQ 179](https://www.analog.com/en/resources/analog-dialogue/raqs/raq-issue-179.html)

### Gaps
- No encontré cómo TPS61094 gatea la carga según la tensión del supercap (no pude leer la hoja de datos).

---

## 6. Energy harvesting: arranque en frío y "solar engines" (el caso más parecido)

### Takeaway
Exactamente el problema de la placa: "esperar a que el capacitor tenga energía suficiente y recién entonces liberarla". La solución estándar es un **comparador con histéresis programable** sobre el elemento de almacenamiento: salida "OK" que sube al superar V_alto y baja al caer a V_bajo, usada para habilitar la carga. En BEAM es un detector de tensión (MN1381) con histéresis + realimentación que **enclava** el disparo hasta que el capacitor se vacía.

### Cited Findings
- bq25570: salida VBAT_OK con umbral e histéresis programables por divisor resistivo (OK_PROG = umbral descendente, OK_HYST = umbral ascendente), suma de resistencias 11–15 MΩ (típ. 13 MΩ), exactitud total ±2 % con resistencias 0,1 %; VBAT_OK_HYST programable entre VBAT_UV y VBAT_OV; VBAT_OK_PROG ≤ VBAT_OK_HYST − 50 mV; salida alta = VSTOR. Ejemplo del datasheet: VBAT_OK = 2,39 V (bajada), VBAT_OK_HYST = 2,80 V (subida). VBAT_UV interno 1,91–2,0 V. — [TI bq25570 datasheet SLUSBH2G](https://www.ti.com/lit/ds/symlink/bq25570.pdf), [sección VBAT_OK](https://ti.com/document-viewer/BQ25570/datasheet/battery-voltage-within-operating-range-vbat-ok-output-slusbh27819)
- bq25570: los divisores se alimentan desde VRDIV (no desde VSTOR directamente) — divisor muestreado/conmutado para reducir consumo. — [TI bq25570 datasheet, pines](https://www.ti.com/lit/ds/symlink/bq25570.pdf) **[la tasa de muestreo exacta no la verifiqué]**
- bq25504 (pariente): la carga del sistema debe quitarse o reducirse según VBAT_OK, que debe fijarse por encima de VBAT_UV. — [TI bq25504 datasheet](https://ti.com/document-viewer/BQ25504/datasheet/GUID-95A980A2-3332-45EF-A610-73C2E80B6592) **[snippet]**
- LTC3588: PGOOD sube cuando la salida alcanza el umbral de "sleep" (regulación) y baja cuando la salida cae al 92 % del valor regulado; si PGOOD está alto y la entrada cae a UVLO, PGOOD se mantiene hasta que la salida cae. — [LTC3588-2 datasheet p.9 (elcodis)](https://elcodis.com/parts/6116120/ltc3588-2_p9.html), [LTC3588-1 p.10](https://elcodis.com/parts/6087205/LTC3588-1_p10.html) **[espejo de datasheet]**
- LTC3588 además tiene UVLO de entrada con histéresis amplia (el conversor no arranca hasta que el capacitor de entrada acumula carga). **[no primario, conocimiento general; no verificado en esta búsqueda]**
- AEM10941 (e-peas): arranque en frío desde 3 µW / 380 mV; protecciones de sobredescarga, "charge-ready" y sobrecarga configurables; LDOs con power-gating. — [e-peas AEM10941](https://e-peas.com/product/aem10941/) (umbrales concretos en [DS-AEM10941](https://e-peas.com/documents/AEM10941/DS-AEM10941.pdf), no pude descargarlo)
- Solar engine Solarbotics: el 1381 da salida alta cuando la alimentación supera su punto de disparo; la variante "J" a 2,7 V. — [Solarbotics](https://solarbotics.com/?p=25)
- MN1381: enciende poco después de que la tensión alcanza el límite superior y sigue encendido hasta que cae por debajo del inferior; histéresis ~0,3 V; variantes de 2,4 a 3,8 V. — [foro webteractive](https://makerv2.webteractive.co/forums/threads/miller-solar-engine-1381-replacement.262497/page-2) **[no primario, foro]**
- Kit de solar engine: el disparo ocurre a ~2 V mientras el capacitor se carga, luego descarga sobre el motor. — [Images SI SE-02](https://imagesco.com/solar/se-02-w.pdf)

### Inferences
- El "solar engine" es topológicamente la placa: capacitor que se carga lento, detector de tensión con histéresis, enclavamiento (latch) por realimentación del transistor de salida hasta vaciar el capacitor. La parte cuesta centavos (supervisor de tensión).
- Patrón de dos umbrales: V_on (subida) = energía suficiente + margen; V_off (bajada) = piso donde se suelta. Para una placa "cargar una vez, esperar, disparar", lo análogo es: el timer no arranca (o la descarga no se habilita) hasta que V_cap ≥ V_on, y si V_cap cae por fuga por debajo de V_off durante la espera, se aborta/resetea.

### Gaps
- Sin datasheet primario del MN1381 ni de AEM10941 (umbrales exactos e histéresis).

---

## 7. Interruptores autoalimentados (EnOcean PTM / ECO)

### Takeaway
EnOcean dimensiona el generador para que **cada pulsación mecánica** entregue energía de sobra para un número fijo de telegramas (la mecánica con resorte garantiza una carrera completa y energía repetible); el problema de "carga parcial" se elimina por diseño mecánico (snap action).

### Cited Findings
- ECO 200: salida ~120–210 µJ a 2 V, eficiencia mecánica→eléctrica ~82 %. — [ECO 200 datasheet (RS)](https://docs.rs-online.com/80d0/0900766b8123eb69.pdf) **[snippet]**
- Con PTM 330, cada actuación del resorte da energía para 3 sub-telegramas. — [ECO 200 datasheet (RS)](https://docs.rs-online.com/80d0/0900766b8123eb69.pdf) **[snippet]**
- PTM 21x: al presionar se genera energía y se transmite un telegrama; al soltar, otro. — [PTM21x User Manual](https://www.enocean.com/wp-content/uploads/downloads-produkte/en/products/enocean_modules/ptm-210ptm-215/user-manual-pdf/PTM21x_User_Manual.pdf)

### Inferences
- La garantía es mecánica (resorte biestable → pulso completo siempre). El equivalente eléctrico sería "pulso de carga de duración/energía garantizada", que la placa no tiene (batería variable, pulso interrumpible), así que hace falta el umbral eléctrico.

### Gaps
- No verifiqué si los módulos PTM tienen un supervisor interno que inhiba el TX con energía insuficiente.

---

## 8. Resumen comparativo (latch vs. continuo, precisión, costo)

### Takeaway
La práctica más barata y robusta que se repite (flash, solar engine, harvesters) es un **detector de tensión con histéresis medido en el propio capacitor**, cuyo flanco de subida habilita la acción y que queda enclavado; los sistemas de alta integridad (airbag) agregan dimensionado desde el peor caso, control de corriente y diagnóstico, y los aeroespaciales agregan realimentación de liberación + reintento.

### Cited Findings
- Airbag: ventana regulada con histéresis (16–22 V wake / 18–24 V reg.), control continuo por boost; diagnóstico C/ESR periódico con ADC 10 bit; verificación de corriente×tiempo durante el disparo. — [AN6194](https://www.st.com/resource/en/application_note/an6194-single-channel-pyrofuse-driver--stmicroelectronics.pdf), [L9680 DS](https://www.st.com/resource/en/datasheet/l9680.pdf)
- Detonador: chequeo puntual justo antes del fuego (≥160 V en un ejemplo). — [USPTO 8161877](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8161877) **[snippet]**
- Flash: umbral continuo (neón), impreciso; dos umbrales en diseños mejores. — [US4630916A](https://patents.google.com/patent/US4630916A/enExample), [USPTO 5761541](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5761541)
- Harvester: comparador continuo con histéresis programable, ±2 %. — [bq25570 DS](https://www.ti.com/lit/ds/symlink/bq25570.pdf)
- Solar engine: detector con histéresis + enclavamiento hasta descarga. — [Solarbotics](https://solarbotics.com/?p=25)
- Burn wire: corriente constante + tiempo acotado + switch de confirmación + timeout + reintentos. — [Albertasat](https://redmine.albertasat.ca/redmine/attachments/download/124/StefansBurnwirePaper.pdf), [arXiv 2304.04702](https://arxiv.org/pdf/2304.04702)

### Inferences
- Para la placa: (1) poner el umbral en el capacitor (no en la batería), en la tensión que da la energía mínima del corte **al final de la espera** (sumando la caída por fuga y consumo del TPL5010 durante 30–65 s); (2) histéresis suficiente para que una carga lenta/oscilante no genere arranques parciales; (3) enclavar: una vez cruzado el umbral, el timer arranca y no se re-evalúa salvo para abortar si cae bajo un piso; (4) opcionalmente condicionar también la descarga final a V ≥ umbral (chequeo doble tipo detonador). Costo estimado: un supervisor de tensión o TL431 + un par de resistencias/transistor (orden de 0,05–0,2 USD) **[estimación propia, no verificada con distribuidores]**.
- La estrategia airbag "regular continuamente" no aplica (no hay fuente durante la espera).

### Gaps
- Precios concretos no relevados. No encontré fuentes primarias para CDI, boyeros, soldadoras por descarga, TPS61094, AEM10941 (umbrales) ni fabricantes de releases oceanográficos.
