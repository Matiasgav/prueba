# Tasas y modos de falla de microcontroladores chicos (y su firmware) para la FMEA del retardo de lastre

Convenciones: FIT = fallas por 10^9 h. Exposición por placa H = 438 h (la de la FMEA existente). Objetivos de referencia: P1 (actuar antes de 4 s) hoy 1 en 215 millones ≈ 4,7·10^-9 por uso; P3 (no actuar) hoy 1 en 8.084 ≈ 1,24·10^-4 por uso.
**[CÁLCULO PROPIO]** marca números que calculé yo a partir de valores de fuente primaria; **[NO PRIMARIO]** marca valores de fuente secundaria o no verificados contra la norma.

## 1. ¿Cuánto falla un micro chico? (FIT de fabricante, SN 29500, IEC 62380, MIL-HDBK-217F)

### Takeaway
Hay dos mundos que difieren 1 a 2 órdenes de magnitud: los reportes de fabricante (HTOL con 0 fallas, 60 % de confianza, 55 °C) dan **≈2–50 FIT** por MCU, y los modelos de manual (SN 29500 ≈ 25–60 FIT para CMOS digital a 55 °C; MIL-HDBK-217F con πQ = 10 por ser "comercial" da **≈190–600 FIT** para un 8/32 bits en plástico, ground benign). Para 438 h esto da entre **≈1·10^-6 y ≈5·10^-4 por placa**. Para PUYA/WCH/Padauk no encontré ningún reporte de confiabilidad publicado.

### Cited Findings
- Los reportes de FIT de fabricante se hacen según JEDEC JESD85: FIT a partir de HTOL, con Ea = 0,7 eV, temperatura media 55 °C y 60 % de nivel de confianza (típico industrial) — [Infineon, FIT/CTRR supporting information](https://www.infineon.com/assets/row/public/documents/corporate-quality/fit-ctrr-supporting-information1.pdf)
- TI: TMS320F28355 (DSC/MCU de 32 bits) = 2,26 FIT a 55 °C, 60 % CL, 0,7 eV. Ejemplo trabajado de TI: 0 fallas en 231 muestras × 1.000 h de HTOL a 125 °C ⇒ **50,9 FIT** al 60 % CL a 55 °C (o sea, ese es el "piso" que puede demostrar una calificación típica de 231 unidades sin fallas) — [TI SPRABY3](https://ti.com/lit/pdf/SPRABY3) (valores vía resumen de búsqueda; no abrí el PDF completo) **[verificar]**
- NXP Kinetis: un reporte da 25,5 FIT al 60 % UCL a 55 °C Tj; otro reporte de familia da < 3,8 FIT al 60 % UCL (9,6 FIT al 90 % UCL) derateado a 55 °C Tj — [NXP Kinetis FIT report](https://community.nxp.com:443/pwmxy87654/attachments/pwmxy87654/kinetis/58980/1/Kinetis%20Fit_Rate_Report%20for%20N83J_0N03G_1N03G_2N03G_1N41K_N50M_N51M_N74K_....pdf); [NXP Kinetis E (TSMC 0,18 µm) FIT summary](https://community.nxp.com/pwmxy87654/attachments/pwmxy87654/kinetis/44999/2/TSMC10-0.18um_FIT-55C_Tj.pdf) (valores vía resumen de búsqueda)
- ADI advierte que este cálculo da FIT "artificialmente altos" cuando las muestras son chicas (es una cota superior estadística, no una tasa medida) — [ADI, Details of Reliability Calculations](https://www.analog.com/en/support/quality-and-reliability/reliability/wafer-fabrication-data/details-of-reliability-calculations.html)
- SN 29500-2 (Siemens): las hojas de seguridad de TI citan valores de referencia de 25 FIT (CMOS/BiCMOS analógico o mixto) y **60 FIT para CMOS/BiCMOS digital** a 55 °C de temperatura virtual de juntura; la conversión a otras condiciones se hace con SN 29500-2 sección 4 — [TI SFFS658 DAC539G2-Q1](https://www.ti.com/document-viewer/lit/html/SFFS658/GUID-8BC3628C-4A1D-4FC6-A8EC-A121D94637CA); [TI SFFS979 TSD5402-Q1](https://ti.com/document-viewer/lit/html/SFFS979/GUID-40D37104-1DA7-4A4E-950D-8C1C87259595). No encontré la fila específica "microcontrolador" de SN 29500-2 (la norma no es de acceso libre).
- IEC TR 62380: la tasa del die incluye tipo de IC/tecnología, cantidad de transistores, perfil térmico de misión, Tj y tiempo operando/no operando; el encapsulado se suma aparte; TI usa 25 FIT a 55 °C como referencia para CMOS digital/analógico/mixto — [TI SLOA294](https://ti.com/lit/SLOA294); [TI, IEC TR 62380 mission profile scaling](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/IEC-TR-62380-failure-rate-mission-profile-scaling.pdf)
- MIL-HDBK-217F, sección 5.1 (microcircuitos, gate arrays y microprocesadores): λp = (C1·πT + C2·πE)·πQ·πL [fallas/10^6 h]. C1 microprocesador **MOS: hasta 8 bits = 0,14; hasta 16 bits = 0,28; hasta 32 bits = 0,56** (bipolar 0,060/0,12/0,24). C1 memorias MOS: flash/EEPROM 64k–256 kbit = 0,0034; SRAM MOS 16k–64 kbit = 0,016. C2 encapsulado no hermético SMT: C2 = 3,6·10^-4·Np^1,08 (tabla: 20 pines ≈ 0,0091 por fórmula; 16 pines 0,0072; 24 pines 0,011). πE ground benign = 0,50. πQ "comercial o screening desconocido" = **10** (Clase B = 1). πL = 1 si tiene ≥2 años en producción (πL = 0,01·exp(5,35 − 0,35·Y)). πT = 0,1·exp[−Ea/8,617·10^-5·(1/(Tj+273) − 1/298)] — [MIL-HDBK-217F (copia Univ. Firenze)](https://www.dinfo.unifi.it/upload/sub/laboratori/labmaq/labme_1/mil_hdbk_217f.pdf) (texto OCR; el valor 0,14 para MOS 8 bits salió ilegible ".~4" en el OCR y lo completé con el valor conocido de la tabla, que es consistente con la progresión ×2 0,14/0,28/0,56) **[verificar 0,14 en la tabla impresa]**
- La Ea = 0,35 eV para MOS/CMOS digital en la tabla 5.8 de 217F no la pude leer en el OCR **[NO PRIMARIO / de memoria; verificar]**.
- **[CÁLCULO PROPIO]** 217F, MCU 8 bits, 20 pines SMT plástico, GB, πQ = 10, πL = 1: Tj 25 °C → 186 FIT; **Tj 40 °C → 315 FIT** (P438 = 1,4·10^-4 ≈ 1 en 7.300); Tj 55 °C → 532 FIT. MCU 32 bits (C1 = 0,56), Tj 40 °C → 1.121 FIT (1 en 2.000). Sin sumar los términos de memoria (que según 217F se agregan con su propio C1 y suman poco: ~0,02 adicional en C1).
- **[CÁLCULO PROPIO]** Con FIT de fabricante: 2,26 FIT → 9,9·10^-7 por 438 h (1 en 1,0 millón); 25,5 FIT → 1,1·10^-5 (1 en 90.000); 50,9 FIT → 2,2·10^-5 (1 en 45.000); 60 FIT (SN 29500 digital) → 2,6·10^-5 (1 en 38.000).
- PUYA PY32F002A: la hoja de datos tiene una sección "ESD & LU characteristics" (no pude leer los valores); no apareció reporte de confiabilidad/HTOL de PUYA ni de WCH (CH32V003); de Padauk no busqué específicamente — [Datasheet PY32F003 (PUYA)](https://git.trueserve.org/trueControl/sc7-testo-firmware/raw/branch/master/datasheet/PY32F003%C2%A0datasheet%C2%A0Rev.1.2_EN.pdf); [LCSC, PY32F002B](https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2311101632_PUYA--PY32F002BF15P6TU_C7469098.pdf)
- ST: el manual de seguridad del STM32C0 (MCU Cortex-M0+ de bajo costo, el análogo occidental del PY32F0) **no trae FIT**; dice que las tasas y modos están en "otros documentos de referencia" (FMEDA bajo pedido). Igual para TI MSPM0: el FIT está en el "Functional Safety Analysis Report" aparte — [ST UM3066](https://www.st.com/resource/en/user_manual/um3066-stm32c0-series-safety-manual-stmicroelectronics.pdf); [TI SFFS619 MSPM0L-Q1](https://ti.com/lit/pdf/sffs619)

### Inferences
- Para la FMEA conviene usar **dos casos**: optimista (fabricante, ~25 FIT, típico de una calificación sin fallas) y conservador (217F comercial, ~300 FIT). Para un micro chino sin reporte de confiabilidad no hay base para usar el valor optimista; usar al menos 60 FIT (SN 29500 digital) y analizar sensibilidad hasta ~300 FIT.
- Comparado con P3 actual (1,24·10^-4): un micro con 25–60 FIT aporta 1–3·10^-5 de "falla total" por 438 h; aún en el caso 217F (1,4·10^-4) es comparable a la P3 actual, o sea **no empeora P3 en orden de magnitud**, pero tampoco la mejora sola.
- Comparado con P1 (4,7·10^-9): aun en el mejor caso (2 FIT → 10^-6 por misión), bastaría que **0,5 % de las fallas** del micro fueran "salida a nivel activo" para igualar P1 actual. Un único micro no puede ser la barrera contra P1; hace falta una barrera independiente (hardware) o dos canales con β bajo.

### Gaps
- No hay FIT publicado para PY32F002A, CH32V003 ni PFS154. Tampoco Padauk publica reportes conocidos (no verificado).
- No pude leer FIDES ni la fila "microcontroller" de SN 29500-2 / IEC 62380 (normas pagas).
- Los valores TI/NXP los tomé del resumen de búsqueda, no del PDF completo.

## 2. ¿Cómo falla? Distribución de modos (IEC 61508-2 Anexo A, ISO 26262-11, FMD)

### Takeaway
Las normas **no asignan porcentajes** de modo a un micro: IEC 61508-2 Tabla A.1 dice qué fallas hay que suponer (stuck-at, "DC fault model", ejecución errónea, PC/stack pointer, interrupciones, reloj sub/super-armónico) y el reparto se hace con la FMEDA del fabricante (ISO 26262-11 reparte por área/cantidad de elementos). No encontré un porcentaje primario de "pin de salida trabado en nivel activo" para MCU; las hojas FMD de TI para IC de interfaz usan repartos tipo 5 %/5 %/resto "estado indeterminado".

### Cited Findings
- IEC 61508-2 Tabla A.1 (fallas a detectar o analizar para la SFF), nivel de cobertura Low = 60 %, Medium = 90 %, High = 99 %. Para **I/O digital**: Low → stuck-at; Medium → "DC fault model"; High → DC fault model + **deriva y oscilación**. **CPU** (registros, RAM interna): Low stuck-at; Medium DC fault model; High + cruce dinámico de celdas y direccionamiento erróneo/múltiple. **Codificación y ejecución** (incl. registro de flags): "codificación errónea o no ejecución" / "ejecución errónea" / High: "sin suposición definida de falla". **Program counter, stack pointer**: stuck-at / DC fault model. **Interrupciones**: ninguna o continuas; cruce de interrupciones. **Memoria invariable (flash/ROM)**: stuck-at → DC fault model → "todas las fallas que afecten los datos". **Reloj (cuarzo)**: frecuencia sub- o super-armónica. Nota 2: "stuck-at" = '0' o '1' u 'on' continuo en los pines; Nota 3: "DC fault model" incluye stuck-at, stuck-open, salida abierta o alta impedancia y cortos entre líneas — [IS/IEC 61508-2:2000 (edición 1, adopción india, Tabla A.1, pp. 38–39)](https://law.resource.org/pub/in/bis/S05/is.iec.61508.2.2000.pdf)
- Ojo: lo anterior es la edición 2000; la edición 2010 mantiene la estructura de Tablas A.1–A.14 pero puede diferir en detalles — [eeNews Europe, Functional safety for ICs](https://www.eenewseurope.com/en/functional-safety-for-integrated-circuits)
- ISO 26262-11:2018 tiene cláusulas de "distribución de la tasa base entre modos de falla" y ejemplos de definición de modos para bloques digitales, con un ejemplo cuantitativo (solo vi el índice) — [ISO 26262-11:2018 muestra](https://cdn.standards.iteh.ai/samples/69604/b624f6aed11a4825b23ce88f41d0978a/ISO-26262-11-2018.pdf)
- Las herramientas de FMEDA reparten el FIT según la naturaleza del elemento (flip-flops, bits de RAM, bits de flash), y para relojes usan modos "frecuencia baja / alta / jitter" y para memoria single/double/multi-bit — [Renesas blog functional safety](https://www.renesas.com/blogs/renesas-functional-safety-support-automotive-2-customizable-option-precise-safety-analysis)
- TI en sus FMEDA asume **50 % "seguro"** para fallas transitorias de SRAM, lógica digital y flash; todas las demás fallas 0 % seguras — [TI SLOA294](https://ti.com/lit/SLOA294) (vía resumen de búsqueda)
- Ejemplos de FMD de TI (no MCU): aislador ISO7740: OUT stuck high 5 %, stuck low 5 %, el resto "estado de salida indeterminado"; AMC1306M05-Q1: DOUT stuck high o low 45 % — [TI ISO7740 FIT/FMD](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/1013/ISO7740x-FS-FIT_5F00_FMD_5F00_PFMA.pdf); [TI SFFS178](https://www.ti.com/document-viewer/ja-jp/lit/html/SFFS178/GUID-648177EB-316B-461A-B7F1-D67F8CD43ACB)
- NASA: los dispositivos MSI/LSI exhiben más modos que stuck-at y abierto/corto (fallas funcionales) — [NASA NTRS 19940024008](https://ntrs.nasa.gov/api/citations/19940024008/downloads/19940024008.pdf) (vía resumen)
- FMD-2016 (Quanterion/RIAC) existe con distribuciones por tipo de parte, pero la tabla de "digital IC/microprocessor" no es de acceso libre — [Quanterion FMD-2016 (extracto)](https://www.quanterion.com/wp-content/uploads/2015/12/FMD-2016-1.pdf)
- ST STM32C0: el uso de un **watchdog externo es necesario cuando el MCU dispara elementos finales**, para cumplir IEC 61508-2 Tabla A.1/A.14; el watchdog externo "no está afectado por fallas de causa común porque tiene su propio reloj y alimentación" — [ST UM3066, CPU_SM_5](https://www.st.com/resource/en/user_manual/um3066-stm32c0-series-safety-manual-stmicroelectronics.pdf)
- ST también recomienda correr todos los autotests periódicos (CPU, flash, RAM) **en cada encendido**, porque las fallas permanentes se acumulan con el equipo apagado — [ST UM3066 §4.1](https://www.st.com/resource/en/user_manual/um3066-stm32c0-series-safety-manual-stmicroelectronics.pdf)

### Inferences
- **[ESTIMACIÓN PROPIA, sin fuente primaria]** Para la FMEA, un reparto razonable y conservador del λ total del micro respecto al pin de disparo: ~1/3 "salida inactiva/sin disparo" (stuck en nivel inactivo, Hi-Z, CPU muerta, reloj parado, reset permanente), ~1/3 "comportamiento funcional erróneo" (temporización mala, ejecución errónea) y una fracción no despreciable (tomar 5–50 %, como en las FMD de TI) "salida a nivel activo" en cualquier momento. Para P1 conviene suponer **≥5 % del λ** con efecto "activa prematuramente".
- **[CÁLCULO PROPIO]** P1 aportada por un solo micro = λ·H·f_activo: 25 FIT × 438 h × 5 % = 5,5·10^-7 (≈ 1 en 1,8 millones), **≈120 veces peor** que el P1 actual (4,7·10^-9). Con 300 FIT y 50 %: 6,6·10^-5. Conclusión: el "no disparar antes de 4 s" no puede depender solo de un micro; tiene que haber un bloqueo independiente (p. ej. un retardo analógico de habilitación que sólo arma la etapa de potencia después de ~4 s, o una salida dinámica / bomba de carga que exige una señal que conmute para disparar — "dynamic principles", Tabla A.3, cobertura Medium).
- La salida dinámica (el micro tiene que generar un tren de pulsos, que una bomba de carga convierte en la habilitación) convierte el modo "stuck-at 1" y "stuck-at 0" en modo seguro (no disparo), que pasa a P3 (10^4 USD) en vez de P1 (10^6 USD). Es la técnica de mayor valor para este caso.
- Con el micro, P2/P4 (ventana): la deriva del oscilador interno RC es el modo dominante de "fuera de ventana" no catastrófico; IEC 61508 lo modela como reloj sub/super-armónico (reloj que corre a ×2 o ÷2), que es lo que puede adelantar un disparo; un temporizador independiente de base de tiempo distinta lo detecta (Tabla A.12).

### Gaps
- No pude obtener el % primario de FMD-2016 para "Microprocessor/Digital IC" ni el ejemplo cuantitativo de ISO 26262-11 Anexo.
- No obtuve la FMEDA del STM32C0/MSPM0 (bajo NDA/pedido).

## 3. Errores suaves (SEU) y memoria no volátil

### Takeaway
A nivel del mar, la SRAM sin ECC de nodos viejos (90–180 nm, típicos de micros baratos) anda en el orden de **100–1.000 FIT/Mbit**; un micro con 2–4 kB de SRAM (16–32 kbit) tiene entonces del orden de **1–30 FIT de SER** (≈ 10^-6–10^-5 por 438 h), comparable al FIT de hardware de fabricante. La mayoría de esos bit-flips no tienen efecto (TI asume 50 % seguros).

### Cited Findings
- Regla práctica: SRAM de 180 nm ≈ **1.000 FIT/Mb** a nivel del mar (fuente académica, sin medición propia) — [docta.ucm.es (tesis UCM)](https://docta.ucm.es/bitstreams/82a42b97-7c09-469a-bd3d-aa614b6300d2/download) (vía resumen) **[NO PRIMARIO]**
- FPGA SRAM de configuración 90 nm: ~100 FIT/Mb a nivel del mar — [Microchip, Understanding SEE in networking](https://microchip.com/content/dam/mchp/documents/FPGA/ProductDocuments/SupportingCollateral/Understanding%20the%20Impact%20of%20Single%20Event%20Effects%20in%20Networking%20Applications.pdf) (vía resumen)
- Escalamiento: el SER por neutrones empeora ~×2 de 0,13 µm a 0,09 µm; por debajo de 28 nm dominan los muones a nivel del mar — [arXiv 2411.17198](https://pdf.arxiv.org/pdf/2411.17198) (vía resumen)
- El SER se multiplica ×200–300 de nivel del mar a altitud de avión — [IEEE EDS, Terrestrial radiation induced soft errors](https://eds.ieee.org/images/files/Education/terrestrial_radiation_induced_soft_errors_in_integrated_circuits.pdf) (vía resumen). Relevante si el lastre se suelta en globo/altura.
- JESD89A: método y flujo de referencia, Nueva York a nivel del mar; Cypress escala a NYC con **12 n/cm²·h**; los valores de SEL/LMBU de hoja de datos son límites teóricos porque no observaron eventos en ensayos de 2–3·10^9 n/cm² (> 10.000 años de exposición a NYC). Dependencia térmica SRAM 90 nm: LSBU[T] = LSBU[25 °C] + 1,03·(T−25) FIT/Mb — [Infineon/Cypress AN54908](https://www.infineon.com/assets/row/public/documents/cross-divisions/42/infineon-an54908-accelerated-neutron-ser-testing-and-calculation-of-terrestrial-failure-rates-applicationnotes-en.pdf)
- SRAM con ECC + interleaving: < 0,1 FIT/Mb — [Infineon CY62157G](https://www.infineon.com/assets/row/public/documents/10/49/infineon-cy62157g-automotive-8-mbit-512k-words-x-16-bit-static-ram-with-error-correcting-code-ecc-datasheet-en.pdf)
- IEC 61508-2 Tabla A.6: paridad de RAM = cobertura Low; Hamming/EDC o RAM doble = High; tests march/checkerboard = Low; walk-path = Medium; galpat/Abraham = High. Tabla A.5 (flash): checksum modificado = Low; firma 8 bits = Medium; firma 16 bits (CRC16) o réplica de bloque = High — [IS/IEC 61508-2:2000, pp. 40–41](https://law.resource.org/pub/in/bis/S05/is.iec.61508.2.2000.pdf)
- **[CÁLCULO PROPIO]** 32 kbit de SRAM × 1.000 FIT/Mb = 32 FIT → 1,4·10^-5 por 438 h; × 100 FIT/Mb = 3,2 FIT → 1,4·10^-6.

### Inferences
- Para un programa de temporizador minúsculo (pocos bytes de estado), la fracción de la SRAM "viva" es ínfima; el riesgo real es un flip en el contador de tiempo, en el registro de GPIO o en el PC. Mitigaciones baratas: guardar el contador en forma redundante (valor + complemento), re-escribir el registro de salida cada tick, CRC de flash al arrancar.
- Retención de flash: no encontré tasas de corrupción de campo; las hojas de datos dan retención (típ. 10–20 años) como especificación, no como FIT. Para OTP (Padauk PFS154 es flash MTP; otros Padauk OTP) no encontré datos.

### Gaps
- No encontré FIT/Mbit primario por nodo (Baumann/IBM) ni el nodo de fabricación de PY32/CH32V003/Padauk.
- No hay datos de SER de flip-flops de lógica en micros chicos.

## 4. Firmware (fallas sistemáticas)

### Takeaway
IEC 61508 **no asigna tasa de falla al software**: lo trata como falla sistemática y exige "capacidad sistemática" (SC) por proceso; dos canales sólo mejoran la SC si el software es **diverso**. Los casos documentados (Toyota ETCS) muestran que el modo crítico es "tarea muerta + watchdog que no la detecta", no un error aleatorio.

### Cited Findings
- ST: según IEC 61508-2 cláusula 7.4.3.2, la arquitectura 1oo2 aporta a la capacidad sistemática del software **sólo si se usa software diverso** en los dos canales — [ST UM3066 §3.2.4](https://www.st.com/resource/en/user_manual/um3066-stm32c0-series-safety-manual-stmicroelectronics.pdf)
- IEC 61508-2 Tabla A.16–A.19 trata técnicas contra fallas sistemáticas (no cuantitativas) — [IS/IEC 61508-2:2000](https://law.resource.org/pub/in/bis/S05/is.iec.61508.2.2000.pdf)
- Caso Toyota (Bookout v. Toyota, 2013): el perito M. Barr concluyó que la aceleración no intencional se debió "más probablemente que no" a la muerte de una tarea ("Task X") que también vigilaba el pedal; el watchdog se satisfacía con la ISR del tick de timer y "es incapaz de detectar la muerte de una tarea mayor"; además "un bit flip acá mata una tarea"; también encontró desbordes de buffer, casts inseguros y condiciones de carrera. NASA/NHTSA no encontraron causa electrónica — [Koopman, Toyota UA case study](https://users.ece.cmu.edu/~koopman/toyota/index.html); [Barr 2013 (slides)](https://homepage.cs.uiowa.edu/~tinelli/classes/181/Fall20/Papers/Barr13.pdf); [NASA/NHTSA App. A Software](https://www.nhtsa.gov/staticfiles/nvs/pdf/NASA_FR_Appendix_A_Software.pdf)

### Inferences
- Para un temporizador de ~20 líneas sin RTOS ni interrupciones complejas, la superficie de error sistemático es chica y **verificable exhaustivamente** (todas las ramas, todos los estados), lo que es lo opuesto al caso Toyota. Aún así, no hay número: en la FMEA hay que tratarlo como "cubierto por diseño/verificación" y poner el bloqueo de P1 en hardware independiente.
- El watchdog debe "patearse" desde el lazo principal después de verificar el estado (no desde una ISR), y preferentemente ser externo/ventaneado.

### Gaps
- No encontré datos de campo cuantitativos (fallas de software por hora o por unidad) para productos embebidos simples.

## 5. Brown-out, rampas lentas de alimentación y glitches en pines

### Takeaway
Está bien documentado que sin un reset limpio (POR/BOR o supervisor) un micro puede arrancar y apagarse de forma errática en rampas lentas (~0,9 V) y que hay pines que **glitchean durante el encendido** aun con pull-down; las erratas de fabricantes lo confirman. La mitigación es BOR/supervisor + compuerta de la salida crítica con el reset + rampa controlada.

### Cited Findings
- Rampa lenta: con VCC subiendo, la línea de reset flota/sigue a VCC por el pull-up; alrededor de 0,9 V puede leerse como 1 o 0 y "habilitar o deshabilitar el micro erráticamente"; ADI propone supervisores que no generan glitch a ningún nivel de tensión — [ADI, Is your application protected from glitches?](https://www.analog.com/en/resources/technical-articles/is-your-application-protected-from-glitches.html)
- Freescale AN3394: un brown-out (pérdida temporaria de VDD) puede cambiar el estado de elementos internos de almacenamiento y perturbar la operación; hace falta un circuito LVR para un reset limpio — [NXP/Freescale AN3394](https://investors.freescale.com/docs/en/application-note/AN3394.pdf)
- Errata TI AWR6443/AWR6843: glitch de GPIO al encender si 3,3 V sube antes que 1,8 V; "no se puede evitar sólo con una resistencia de pull-down"; si el GPIO maneja controles críticos, **compuertarlo con el nRESET** — [TI SWRZ097D](https://www.ti.com/document-viewer/lit/html/SWRZ097D/GUID-AB6532FE-0AA3-44DC-B144-D91D319C384D)
- Errata MSP430F5253: workaround = usar una rampa de Vcc controlada — [TI SLAZ538U](https://ti.com/document-viewer/lit/html/SLAZ538U/GUID-XXERRATA-CD0T-XX01-XXXX-XX0000001577)
- Microchip documenta "I/O glitch during power-up" en erratas de sus MCU — [Microchip, I/O Glitch During Power-Up](https://onlinedocs.microchip.com/oxy/GUID-2952C8AA-A592-489E-8058-3FD06065EDDB-en-US-7/GUID-C5456EA2-1B05-4A7C-8DD4-C34B392442C7.html)
- Foro ST (STM32C011): comportamiento no documentado al arrancar; la respuesta sugiere habilitar brown-out (anecdótico) — [ST community](https://community.st.com/stm32-mcus-products-25/undocumented-behaviour-stm32c011f4u6tr-143060)
- IEC 61508-2 Tabla A.9: supervisión de tensión con corte seguro = cobertura High; protección de sobretensión = Low — [IS/IEC 61508-2:2000, p. 43](https://law.resource.org/pub/in/bis/S05/is.iec.61508.2.2000.pdf)

### Inferences
- Para P1, el encendido es el momento más peligroso (justo es t ≈ 0, antes de los 4 s): un glitch de pin en el arranque o una ejecución errática en rampa lenta puede disparar. Con salida dinámica + bomba de carga, un glitch único no alcanza a cargar la bomba; además la etapa de potencia debe estar inhibida por hardware durante los primeros ~4 s (retardo RC/analógico independiente).
- Si el micro tiene BOR configurable, habilitarlo (en los PY32/CH32 suele depender de opción; verificar hoja de datos) y no depender sólo del POR.

### Gaps
- No encontré casos específicos documentados de PY32F002A/CH32V003/PFS154 con glitches en rampa; hay que medir en banco (rampas de 1 V/s a 1 V/ms, con y sin BOR).

## 6. Cobertura del watchdog y causa común (β) entre micro y watchdog o entre dos micros

### Takeaway
Watchdog sin ventana con base de tiempo separada = cobertura **Low (60 %)**; con ventana = **Medium (90 %)** (High para fallas de reloj); temporal + lógico = **High (99 %)**. El watchdog interno comparte alimentación/substrato con el micro → ST recomienda watchdog externo. Para dos canales, IEC 61508-6 Anexo D da β de 0,5 % a 10 % según puntaje (secundario); ST exige que el usuario calcule β y βD.

### Cited Findings
- IEC 61508-2 Tabla A.10 (secuencia de programa): WDT con base de tiempo separada sin ventana = Low; con ventana = Medium; monitoreo lógico de la secuencia = Medium; combinación temporal + lógica = High; monitoreo temporal con chequeo en línea = Medium. Tabla A.12 (reloj): WDT sin ventana = Low; **con ventana = High** ("depende de la restricción de tiempo de la ventana") — [IS/IEC 61508-2:2000, pp. 43–44](https://law.resource.org/pub/in/bis/S05/is.iec.61508.2.2000.pdf)
- Tabla A.4 (unidad de procesamiento): autotest por software con patrones limitados = Low; walking bit = Medium; autotest asistido por hardware = Medium; procesamiento codificado = High; comparación recíproca por software (2 micros) = High. Tabla A.3: "dynamic principles" = Medium; comparador/votador mayoritario = High — misma fuente.
- Watchdog interno (IWDG del STM32C0): es distinto del núcleo digital y eso mitiga fallas dependientes de alimentación, pero alimentación separada o **watchdog externo** aumentan la diversidad; el IWDG tiene reloj propio (LSI) y detecta alteraciones de frecuencia del reloj principal por violación de ventana — [ST UM3066 §4.2.1–4.2.2](https://www.st.com/resource/en/user_manual/um3066-stm32c0-series-safety-manual-stmicroelectronics.pdf)
- 1oo2: canales separados (incluida alimentación separada) para evitar el impacto de causa común; "se requiere el cálculo de β y βD"; en el STM32C0 no hay redundancia on-chip, así que βIC (IEC 61508-2 Anexo E) no aplica — [ST UM3066 §3.2.4, §4.2](https://www.st.com/resource/en/user_manual/um3066-stm32c0-series-safety-manual-stmicroelectronics.pdf)
- IEC 61508-6 da 4 valores de β entre 0,5 % y 10 % (lista de chequeo de 37 preguntas); muchos cálculos de la -6 suponen βD = 0,5·β — [ADI EngineerZone, How to quantify CCF](https://ez.analog.com/ez-blogs/b/engineerzone-spotlight/posts/how-to-quantify-common-cause-failures); [MDU 2024](https://www.es.mdu.se/pdf_publications/7020.pdf) **[NO PRIMARIO]**. De memoria (no verificado): para la lógica (logic subsystem) los valores de Tabla D.4/D.5 son 0,5 % / 1 % / 2 % / 5 % y para sensores/actuadores 1 % / 2 % / 5 % / 10 % **[verificar en la norma]**.
- ADI (secundario): un watchdog simple de base de tiempo propia sin ventana permite reclamar ~60 %; con ventana ~90 % — [ADI, Diagnostics: are they worth the effort?](https://ez.analog.com/ez-blogs/b/engineerzone-spotlight/posts/diagnostics-are-they-worth-the-effort)

### Inferences
- **[CÁLCULO PROPIO]** Dos micros idénticos (misma marca, mismo firmware, misma fuente) en 1oo2 para "permitir el disparo" (ambos deben coincidir): P1 ≈ β·λ_activo·H. Con λ = 60 FIT, f_activo = 10 %, H = 438 h: λ_activo·H = 2,6·10^-6; β = 2 % → 5·10^-8; β = 5 % → 1,3·10^-7. Sigue **10–30 veces peor** que el P1 actual (4,7·10^-9). Con canales diversos (un micro + un retardo analógico independiente con su propia base de tiempo, que debe dar "permiso" de >4 s) el término de causa común baja mucho y la independencia real es la que se puede defender.
- Dos micros que "tienen que ponerse de acuerdo" en AND para disparar mejoran P1 pero **empeoran P3** (falla de cualquiera ⇒ no dispara: P3 ≈ 2·λ·H). En OR mejoran P3 y empeoran P1. Esto sugiere: AND de dos canales diversos para el permiso temprano (P1), y para P3 una ruta de disparo de respaldo independiente (p. ej. un temporizador de "disparo tardío" que no pasa por el micro).
- Lo que **puede ir en el micro**: la ventana nominal (P2/P4), el autotest de arranque, la generación de la señal dinámica, el registro. Lo que **no debería depender sólo del micro**: la inhibición de disparo antes de 4 s (P1) y el disparo de último recurso (P3).

### Gaps
- No pude verificar directamente la Tabla D.4/D.5 de IEC 61508-6 (norma paga; la copia libre consultada es la parte 2).
- No encontré cobertura de diagnóstico cuantitativa para BOR ni para watchdog interno vs. externo más allá de los niveles Low/Medium/High.
