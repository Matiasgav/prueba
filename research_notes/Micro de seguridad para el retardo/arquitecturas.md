# Arquitecturas de partición micro / hardware independiente en sistemas de actuación temporizada críticos

Contexto del caso: placa de liberación de lastre (~1,7 USD) con capacitor cargado por pulso de 300 ms, actuación a los 30–65 s. Hoy: TPL5010 (WAKE → Q1), retardo de habilitación RC sobre par MOSFET Q5A/Q5B (~4 s) + lazo J5 → Q2; Q1 y Q2 low-side en serie. Clases: P1 actuar antes de 4 s (catastrófico), P2 temprano, P4 tarde, P3 no actuar.

Convención: todo lo que no tiene fuente primaria está marcado **[sin fuente primaria]** o va en "Inferencias".

## 1. Airbag: ¿cómo "se ponen de acuerdo" el micro principal y el safing antes de disparar?

### Takeaway
En airbags la práctica es tener **dos componentes independientes y controlados independientemente en el camino de disparo**: un ASIC de disparo (con su propio motor de safing por hardware, o con el safing delegado a otro dispositivo) y un safing FET controlado por otro camino. En el ST L9680 los high-side de cada lazo se habilitan con señales ARM1–3 y **todos los low-side con ARM4**, y las señales de armado se "estiran" un tiempo (dwell) una vez detectada la condición; ningún lazo se dispara solo con la orden SPI del micro principal.

### Cited Findings
- AN5023 (ST, L9680): "As fail-safe strategy, common practice is to have two independent and independently controlled components within the deployment path. This is often achieved by using a safing switch controlled by the microcontroller with an independent deployment driver IC." — [ST AN5023](https://www.st.com/resource/en/application_note/an5023-l9680-airbag-system-ic-stmicroelectronics.pdf)
- El L9680 permite elegir motor de safing **interno** (el ASIC procesa datos de sensores satélite con un algoritmo configurable y genera las señales de armado internas) o **externo** (el micro es responsable del algoritmo de armado). — [ST AN5023 §5](https://www.st.com/resource/en/application_note/an5023-l9680-airbag-system-ic-stmicroelectronics.pdf)
- Si el armado lo hace el motor interno, para garantizar redundancia "parallel path IC independent is needed to enable safing FET"; si el algoritmo de armado corre en el micro, ese camino independiente se puede eliminar y el micro maneja FENH/FENL. — [ST AN5023 §2.1.6](https://www.st.com/resource/en/application_note/an5023-l9680-airbag-system-ic-stmicroelectronics.pdf)
- Con safing externo: ARM1, ARM2, ARM3 se asocian a los **high-side** (FENH, activo alto) y **ARM4 a todos los low-side enable (FENL, activo bajo)**. Es decir, high-side y low-side de un lazo de disparo se habilitan por señales distintas. — [ST AN5023 §5.2](https://www.st.com/resource/en/application_note/an5023-l9680-airbag-system-ic-stmicroelectronics.pdf)
- Motor de safing interno: contadores POS_COUNT/NEG_COUNT que suman ADD_VAL cuando el dato del sensor supera ±SAF_TH y restan SUB_VAL si no; se arma cuando el contador ≥ ARMP_TH/ARMN_TH (integración con histéresis, no un único dato). — [ST AN5023 §5.1](https://www.st.com/resource/en/application_note/an5023-l9680-airbag-system-ic-stmicroelectronics.pdf)
- "Dwell": una vez detectada la condición de armado, el IC queda armado durante un tiempo programable de 2048 / 256 / 32 / 0 ms (pulse stretch = ventana de armado). — [ST AN5023 §5.3](https://www.st.com/resource/en/application_note/an5023-l9680-airbag-system-ic-stmicroelectronics.pdf)
- Watchdogs integrados: WD1 temporal (ventana) y WD2 algorítmico (pregunta/respuesta con semilla). En estado WD1 INITIAL "all arming signals are disabled to prevent deployment"; si el servicio llega muy temprano o muy tarde respecto de la ventana, se incrementa un contador de error y con WD1_LOCKOUT "all arming signals are disabled and deployment is inhibited". — [ST AN5023 §4](https://www.st.com/resource/en/application_note/an5023-l9680-airbag-system-ic-stmicroelectronics.pdf)
- El L9680 tiene regulador y control de enable del safing switch high-side, test de FETs high/low y test del safing FET; tensión máxima de despliegue 25 V; el safing switch externo puede controlarse por SPI o por la lógica de armado. — [ST L9680 product page](https://www.st.com/en/automotive-analog-and-power/l9680.html); [ST AN5023](https://www.st.com/resource/en/application_note/an5023-l9680-airbag-system-ic-stmicroelectronics.pdf)

### Inferencias
- El patrón airbag mapea directo a la placa: **Q1 y Q2 en serie = high/low o safing+driver**; la regla es que cada uno lo controle un "decisor" distinto (hoy: TPL5010 vs. RC+J5). Si se agrega un micro, la analogía airbag pide que el micro controle **a lo sumo uno** de los dos, y que el otro siga en un camino independiente.
- El "dwell" es el equivalente a una ventana de armado: el permiso dura un tiempo acotado. En la placa se podría hacer que la habilitación de Q2 sea una ventana (abre a los ~4 s y no necesita cerrarse, pero no puede abrirse antes).

### Gaps
- No se consiguió documentación pública detallada de Bosch o NXP (p. ej. arquitecturas de safing con segundo micro); sólo se revisó ST.

## 2. Espoletas / ordnance: dos rasgos de seguridad independientes, retardo de armado y lógica

### Takeaway
MIL-STD-1316 exige ≥ 2 rasgos de seguridad independientes (cada uno impide el armado por sí solo), con estímulos de ambientes distintos, un retardo de armado que garantice separación segura, cero fallas puntuales antes de iniciar el armado y resistencia a modo común. La guía de lógica (JOTP-051, ex manual de dispositivos lógicos) pide que los rasgos estén **separados funcional y físicamente** y que, si todos se implementan con lógica, **al menos dos usen dispositivos lógicos diferentes**. Los diseños de ESAD combinan micro + contador por hardware + interruptor dinámico.

### Cited Findings
- 4.2.1: "at least two independent safety features, each of which shall prevent unintentional arming of the fuze"; al menos uno debe depender de sensar un ambiente posterior al lanzamiento. — [MIL-STD-1316 (emilspec)](https://AmmunitionExplosives.emilspec.com/MIL-STD-1316/page13.html)
- 4.2.2: un rasgo de seguridad debe dar un retardo de armado que "assures that a safe separation distance can be achieved" en todas las condiciones. — [MIL-STD-1316 (emilspec)](https://AmmunitionExplosives.emilspec.com/MIL-STD-1316/page13.html)
- El sistema no debe "contain any single-point failure mode prior to or at the initiation of the arming cycle"; durante el armado las fallas puntuales se reducen al mínimo y sólo cerca del final del retardo. No debe ser susceptible a modo común. — [MIL-STD-1316 (emilspec)](https://AmmunitionExplosives.emilspec.com/MIL-STD-1316/page13.html)
- Briefing NAWC China Lake (secundario): fallas puntuales y de causa común del retardo de armado "shall be reduced to a minimum", se prefieren temporizadores independientes; "Timing functions, excluding arming delay, within logic shall not be susceptible to single point or common cause failures resulting in early arming." — [NDIA 2011 Hughes](https://ndia.dtic.mil/wp-content/uploads/2011/fuze/SessionIIIAHughes.pdf) (vía resumen de búsqueda, no leído completo)
- JOTP-51: "Safety Features (SF) shall be functionally and physically separated"; cita MIL-STD-882E sobre partición física de procesadores; los multinúcleo traen desafíos para software que controla S&A. — [NDIA 2017 Fornoff](https://ndia.dtic.mil/wp-content/uploads/2017/fuze/Fornoff19273.pdf) (resumen de búsqueda)
- Manual de dispositivos lógicos (2007): si todos los SF se implementan con lógica, "at least two SFs shall be implemented with dissimilar logic devices" para minimizar causa común; los dispositivos lógicos de un SF deben ser no reconfigurables. — [NDIA 2007 Hughes](https://ndia.dtic.mil/wp-content/uploads/2007/fuze/SessionVA/hughes1320.pdf) (resumen de búsqueda)
- Patente ESAD US5245926 (fuente primaria de diseño, no norma): tres interruptores en el camino de armado, dos **estáticos** (Pre-Arm, Arm-Enable) y uno **dinámico** que necesita una señal oscilante válida generada por software; "the software oscillator stops if it is not received or has an incorrect bit pattern". El interruptor dinámico alimenta el DC-DC que carga el capacitor de disparo. — [US5245926](https://patents.google.com/patent/US5245926)
- Misma patente: entradas **bifase**, "both inputs must change to the opposite state to become active" (una línea inactiva en bajo y la otra en alto). Un **contador programable por hardware** ("hard logic derived timing function") arrancado por el primer movimiento, puesto algo más corto que el tiempo de separación segura, es una entrada al AND de armado junto con la señal del procesador: el tiempo del procesador **solo** no alcanza. Cada ASIC controla un interruptor distinto (ASIC1 pre-arm, ASIC2 arm-enable), cita 10⁻⁶ de armado inadvertido de MIL-1316. — [US5245926](https://patents.google.com/patent/US5245926)

### Inferencias
- Respuesta a "¿un mismo micro puede controlar dos rasgos de seguridad?": la guía de ordnance tiende a **no** (separación funcional y física, dispositivos disímiles). Para la placa: si el micro maneja Q1, el bloqueo de 4 s (Q2) debe seguir siendo RC/discreto, no el mismo micro.
- El patrón de US5245926 (AND entre "el micro dice que pasó el tiempo" y "un contador hardware independiente dice que pasó el tiempo mínimo") es exactamente "micro + RC de 4 s que deben coincidir".

### Gaps
- No se leyó el texto de MIL-STD-1316F, MIL-STD-1901A ni STANAG 4187 (pagos/restringidos); las citas de F y JOTP-051 son vía presentaciones NDIA. MIL-STD-1901A (iniciación en línea, energía mínima de "no fuego" y requisito de ESAD con interruptores dinámicos) no se verificó.

## 3. Detonadores electrónicos

### Takeaway
Las patentes describen: comando ARM codificado multibit (difícil de recibir por casualidad), reset si llega fuera de secuencia, MOSFET que descarga el capacitor de disparo en modos no armados, y circuito de time-out de seguridad independiente.

### Cited Findings
- ARM como código de 8 o 16 bits "so that the likelihood of its receipt by coincidence is very slight"; la lógica fuerza la salida a bajo si llega otra cosa que ARM. — [WO1992008932A1](https://patents.google.com/patent/WO1992008932A1/GUID-C5D7CC26-194C-43D0-91A1-9AE8C70A9BFF.html) (resumen de búsqueda)
- ASIC del detonador que en modo "logger" enciende un MOSFET para descargar el capacitor de disparo y/o deshabilita carga y disparo. — [US7054131 (pre-fire countdown)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7054131) (resumen de búsqueda; asignación exacta de la frase a la patente no verificada)
- Circuito secuenciador con "safety time-out" en detonadores de retardo. — [US4674047A](https://patents.google.com/patent/US4674047) (resumen de búsqueda)

### Inferencias
- Aplicable: **bleeder** del capacitor (resistor de descarga o MOSFET normalmente-encendido) para que, si el micro se cuelga, la energía se pierda en vez de quedar disponible; y "la acción de disparo requiere una secuencia, no un nivel".

### Gaps
- No hay hojas de datos públicas de ASICs de detonadores comerciales (Orica, Dyno, etc.).

## 4. Espacio / NASA / CubeSats: tres inhibiciones, temporizador de 30 min, software y FETs high/low como inhibiciones

### Takeaway
NASA pide tres inhibiciones independientes para funciones catastróficas; el handbook de software de NASA advierte que el software "puede quitar todas las inhibiciones con una sola acción" y pone como ejemplo un paracaídas con **tres inhibiciones: banco de potencia pyro, FET high-side y FET low-side**. CubeSats: ≥ 3 inhibiciones por switches de despliegue + RBF, y temporizador ≥ 30 min con "tolerancia a fallas apropiada".

### Cited Findings
- Handbook de seguridad de cargas NASA (era Shuttle): función que pueda causar peligro catastrófico controlada por "a minimum of three independent inhibits". Para cargas desplegables hay exención si los circuitos quedan en un bus desenergizado hasta distancia segura. — [NTRS 19830024564](https://ntrs.nasa.gov/api/citations/19830024564/downloads/19830024564.pdf) (resumen de búsqueda; posiblemente superado por SSP 51700/51721)
- NASA SWEHB: los inhibits "are often controlled by software"; el software puede "easily remove all hazard inhibits with a single action"; se puede diseñar para no quitar más de una inhibición por peligro (a veces no práctico); protecciones: lógica de prerrequisitos, interlocks, parámetros de disparo independientes, múltiples comandos únicos en secuencia dentro de un tiempo. Ejemplo: despliegue de paracaídas con tres inhibits (banco pyro, FET high-side y FET low-side). Despliegue de paneles = MWF y MNWF a la vez. — [NASA SWEHB](https://swehb.nasa.gov/x/7wBiC)
- "One of the prime hazard control strategies is electro-mechanical inhibits." — [NASA SWEHB](https://swehb.nasa.gov/x/7wBiC)
- CubeSat (curso basado en CDS): ≥ 3 inhibiciones independientes accionadas por switches de despliegue; RBF que corta toda la potencia; no operar sistemas (TX, despliegues) por ≥ 30 min post-despliegue; temporizador ≥ 30 min con "appropriate fault tolerance". — [Hawaii EPET302](https://pressbooks-dev.oer.hawaii.edu/epet302/chapter/5-3-typical-requirements-and-design-considerations/)
- Taller UNP/AFRL: switches mecánicos generan señal de enable de baja corriente que maneja una **inhibición FET low-side**; temporizador de operaciones peligrosas típicamente 30–45 min "design to be software configurable". — [UNP workshop](https://universitynanosat.org/downloads/resources/mission-concept-program-workshops/14%20UNP%20Range%20and%20Launch%20Safety,%20Policy,%20and%20Licensing%20Workshop%20Presentation.pdf) (resumen de búsqueda)
- Quemado de hilo: un timer energiza el hilo 2–6 s; microswitch sostenido por el hilo da realimentación de despliegue y avisa al MCU para cortar la corriente. — [Dalhousie poster](https://cdn.dal.ca/content/dam/dalhousie/pdf/engineering/decc-posters/2021/ECED4901/ECED4901-11.pdf); [RS DesignSpark](https://www.rs-online.com/designspark/build-a-cubesat-satellite-that-actually-works-part-2-make-it-reliable) (resúmenes de búsqueda)

### Inferencias
- En CubeSats el **tiempo de 30 min suele estar en software** (configurable) pero las inhibiciones físicas (switches, RBF) son las que garantizan que no haya actuación prematura; es el mismo reparto propuesto: timing de misión en micro, bloqueo anti-prematuro en hardware.
- El ejemplo NASA de "FET high-side + FET low-side = dos inhibiciones" valida contar Q1 y Q2 como inhibiciones separadas **solo si sus controles son independientes**; si un único micro maneja ambos, el software puede quitar las dos de una vez.

### Gaps
- No se leyó SSP 51700 / NASA-STD-8719.24 ni la CDS Rev 14.1 directamente.

## 5. Seguridad funcional industrial: 1oo2/2oo2, diversidad, salidas dinámicas, watchdog de ventana

### Takeaway
La técnica concreta contra "salida trabada en 0 o en 1" es la **salida dinámica**: el switch sólo se energiza si el micro genera una onda alternada que pasa por acople capacitivo / bomba de carga; un pin fijo en cualquier nivel no transfiere energía. Para fallas de software/timing se usa un **watchdog de ventana externo** (p. ej. TPS3430: el pulso debe llegar entre un mínimo y un máximo). ISO 13849 Cat. 3: una sola falla no debe causar pérdida de la función; dos canales, diagnóstico (DC) y medidas de causa común (CCF).

### Cited Findings
- Bomba de carga de dos GPIO en contrafase (doblador Cockcroft-Walton): si un pin queda trabado alto o bajo la salida es cero; ~9,3 V de gate desde 5 V; C2 1 µF, C1 ≥ 100 nF, 1N4148/BAT54, 1–10 kHz, bit-bang por firmware (no PWM por hardware, que puede quedar en estado indefinido en reset/programación). Advertencia: "The RC filter on its own does NOT defeat F-05" (pin trabado alto: el RC termina cargándose y el MOSFET conduce). Dos MOSFET en serie contra cortocircuito de uno. — [Industrial Monitor Direct (blog, secundario)](https://industrialmonitordirect.com/blogs/knowledgebase/mosfet-firing-circuit-safety-charge-pump-and-gate-filter-design)
- Patente de "AND fail-safe": dos micros, cada uno alimenta una bomba de carga; el relé se energiza sólo si ambas están activas; si la onda de A se detiene, la bomba CP1 genera una tensión de polaridad opuesta a la necesaria y el relé cae. — [US6462606](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6462606) (resumen de búsqueda; el PDF devolvió 403); relacionada [US6373333 "Vital AND gate"](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6373333)
- Watchdog con bomba de carga para evitar fallas de stuck-high en la salida del gate. — [US6738934](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6738934) (resumen de búsqueda)
- Modo de falla real: el software puede quedar en un lazo que sigue togglando el pin y alimentando el watchdog → watchdog servido y bloqueo permanente. — [Hackaday discrete watchdog](https://hackaday.io/project/16698-discrete-watchdog) (hobby)
- TPS3430: watchdog de ventana "typically employed in safety critical applications where a traditional watchdog timer is inadequate"; el pulso debe llegar entre tWDL(max) y tWDU(min); ventana por CWD/SET0/SET1; precisión 15 % (−40…125 °C); se puede deshabilitar por pines SET (ojo: eso es un modo a evitar en campo). — [TI TPS3430 datasheet](https://www.ti.com/lit/gpn/tps3430)
- ISO 13849 Cat. 3: "a single fault must not lead to loss of the safety sub-function"; el PL depende de MTTFd por canal, DCavg, CCF y medidas sistemáticas. — [Chalmers thesis](https://odr.chalmers.se/bitstreams/77759179-b294-4468-a5ff-74d971a4e22f/download) (resumen de búsqueda)
- TI: opciones de arquitectura con dos MCU separados para canal 1 y canal 2 en controladores de robots. — [TI SPRY347](https://ti.com/lit/SPRY347) (resumen de búsqueda)
- Objetivos IEC 61508 (white paper TI): SIL 2 SFF ≥ 90 %, SIL 3 SFF ≥ 99 % y PFH ≤ 10 FIT; la versión en inglés da SIL 2 PFH ≤ 1000 FIT y la japonesa ≤ 100 FIT (contradicción entre ediciones; el valor de la norma para SIL 2 es < 10⁻⁶/h = 1000 FIT **[sin fuente primaria leída]**). Ambas normas excluyen fallas sistemáticas del cálculo de métricas de hardware aleatorio. — [TI SLOA294](https://ti.com/lit/SLOA294); [TI JAJA674](https://www.tij.co.jp/jp/lit/JAJA674)

### Inferencias
- Para la placa: si el micro maneja Q1, que lo haga **por bomba de carga/acople capacitivo** y no por nivel; así "micro trabado en 1" y "micro trabado en 0" quedan del lado seguro (no actúa). Lo único que puede cerrar Q1 es el micro funcionando y oscilando — y eso cubre el modo P1 sólo junto con el bloqueo RC de Q2.
- El watchdog de ventana externo agrega costo (~0,5–1 USD **[sin fuente primaria, estimado]**); en la placa de 1,7 USD probablemente no entra; la bomba de carga + RC de 4 s cumplen un rol parecido más barato.

### Gaps
- No se obtuvieron documentos de TÜV/Pilz específicos sobre micro + discreto diverso; ni datos de FMEDA de un micro con desglose "salida trabada".

## 6. ¿Qué va en hardware y qué en el micro? ¿Qué tan seguido falla un micro?

### Takeaway
En todas las industrias revisadas el **bloqueo contra actuación prematura** (retardo mínimo, separación segura, inhibición) se deja en un elemento independiente del procesador principal (hardware, contador lógico, o segundo dispositivo disímil), mientras que el **timing de misión, diagnóstico, tests y reintentos** van en el micro. Motivos: (a) fallas sistemáticas de software (un error afecta a todas las unidades), (b) causa común (un mismo micro que maneja dos inhibiciones las puede quitar juntas), (c) estado indefinido de los pines antes de que corra el firmware y durante brown-out.

### Cited Findings
- Antes de que corra el código el firmware no puede hacer nada; hay que poner pull-ups/pull-downs externos y a veces compuertear el output-enable. — [Altium](https://resources.altium.com/p/why-startup-transition-concern-embedded-systems) (resumen de búsqueda)
- En reset los pines vuelven a su estado de reset; según familia, entrada flotante (ST) o con pull-up (otros); hay un intervalo entre power-up y configuración por software, así que el hardware externo debe ser seguro en ese estado. — [ST community](https://community.st.com/stm32-mcus-products-25/the-behavior-of-the-gpio-pin-when-powering-on-and-powering-off-54667) (foro, secundario)
- MIL-STD-1316 exige que la lógica de safety sea "embedded as firmware or hardware" y JOTP-051 pide dispositivos lógicos no reconfigurables y disímiles. — [MIL-STD-1316 (emilspec)](https://AmmunitionExplosives.emilspec.com/MIL-STD-1316/page13.html); [NDIA 2007](https://ndia.dtic.mil/wp-content/uploads/2007/fuze/SessionVA/hughes1320.pdf)
- FIT = fallas por 10⁹ h-dispositivo; MTTF = 10⁹/FIT; se obtiene de ensayos HTOL (JESD85); TI publica FIT por número de parte en su sección de calidad; error común: tomar el FIT de peor caso como tasa total. — [TI SLAA392](https://ti.com/lit/pdf/slaa392)
- SN 29500: tasa de referencia × factores de temperatura, tensión, etc.; el método es optimista para empaque. — [TI SLOA294](https://ti.com/lit/SLOA294)
- El micro típicamente tiene asignada una porción del FIT total del sistema; la distribución de modos de falla (FMEDA) es lo que dice qué fracción es peligrosa. — [Microchip FMEDA DS00003638A](https://microchip.com/content/dam/mchp/documents/MCU08/ProductDocuments/SupportingCollateral/Failure-Mode-Effect-Diagnostics-Analysis-DS00003638A.pdf)

### Inferencias
- Orden de magnitud **[sin fuente primaria; conocimiento general]**: un micro pequeño tiene una tasa de falla aleatoria de hardware del orden de 1–50 FIT (10⁻⁹–5·10⁻⁸ /h). Para una misión de ~1 min, la probabilidad de falla aleatoria de hardware del micro *durante la misión* es despreciable (~10⁻¹²). Lo que domina no es eso sino: (1) bugs de firmware (sistemáticos: si están, están en todas las placas), (2) brown-out/reset por el propio pulso de 300 ms o por la descarga sobre el calefactor, (3) defectos de fabricación/soldadura, ESD, humedad (submarino de lago), (4) estado de pines durante el arranque. Por eso la norma no se apoya en el FIT del micro para la falla catastrófica.
- Reparto propuesto para la placa (síntesis):
  - **Hardware, independiente del micro**: bloqueo P1 (< 4 s) — RC + Q5A/Q5B + J5 sobre Q2, tal como está; bleeder del capacitor; quizá un temporizador de respaldo superior (TPL5010 o RC) para P4/P3.
  - **Micro**: medir Vcap, timing fino 30–65 s (mejor precisión que RC), test del calefactor, reintentos, telemetría; maneja **Q1 por bomba de carga** (no por nivel) para que stuck-at-0/1 no cierre.
  - **AND**: actuación = (micro oscila) AND (RC ≥ 4 s y J5). Una falla única del micro no causa P1; una falla única del RC tampoco, porque Q1 necesita al micro. Para P4/P3 se puede poner el TPL5010 en OR con el micro sobre Q1 (respaldo tardío), aceptando que eso abre otro camino para Q1 que debe seguir estando en AND con Q2.
  - La idea de "el temporizador de 30 s debe estar antes que el de 60" no apareció como regla en ninguna norma; lo que sí aparece es **un retardo mínimo independiente** (ordnance: contador hardware algo más corto que el tiempo de separación segura, en AND con el procesador — [US5245926](https://patents.google.com/patent/US5245926)).
  - Dos micros, uno por cada switch: es el patrón de US5245926 (dos ASICs, cada uno un interruptor) y US6462606 (dos micros con bombas de carga en AND); pero JOTP-051 pide **disímiles** — dos micros iguales con el mismo firmware comparten falla sistemática. En una placa de 1,7 USD, micro + RC discreto es la diversidad más barata.

### Gaps
- No se encontró un FIT publicado concreto de un micro de bajo costo (p. ej. PIC10/ATtiny/PY32) ni datos de soft errors; habría que bajar el reporte de calidad del fabricante del micro elegido.
- No se encontraron estadísticas de campo de "micro trabado en 1" vs. "trabado en 0".
