# Candidatos de microcontrolador de bajo costo para reemplazar al TPL5010 (retardo 30–65 s alimentado por capacitor)

Notas de investigación (diciembre 2026). Cómo leer las fuentes:
- **[DS]** = hoja de datos del fabricante, leída directamente (PDF bajado y pasado a texto). Es fuente primaria.
- **[2º]** = fuente secundaria: snapshot de precio en buscador o LCSC cacheado, blog o foro. Hay que confirmarla.
- Los precios de LCSC/JLCPCB salen de snapshots que devolvió el buscador. Las páginas de producto de LCSC y JLCPCB no muestran la escala de precios al bajarlas sin navegador, así que **todos los precios son [2º] y hay que confirmarlos en la página en vivo**.
- Presupuesto de referencia: ≤ 2–5 µA promedio esperando. 1 µA extra ≈ 0,1 V de margen en el capacitor (dato del encargo, no verificado acá).

---

## 1. Tabla comparativa: corriente con timer corriendo, oscilador lento, precio

### Takeaway
De los que pude verificar en hoja de datos, cuatro entran holgados en ≤ 2–5 µA con un timer despertador corriendo:
- **PUYA PY32F002B**: 1,7 µA típ. en Stop con LSI+LPTIM; ≈ 0,10–0,11 USD.
- **Microchip ATtiny202**: 0,7 µA típ. y 3,0 µA máx. a 25 °C en Standby con RTC; ≈ 0,43–0,54 USD.
- **ST STM32L010F4**: Stop 0,34 µA típ. más LSI 0,4 µA; ≈ 0,69 USD.
- **TI MSP430FR2000/FR2100**: LPM3 con VLO 0,87 µA típ. a 25 °C.

El **PY32F002A** queda marginal: 4,5 µA típ., sin máximo publicado. El **CH32V003** no sirve: 10,26 µA típ. en Standby con LSI. El **PY32F002B** es el más barato que cumple. Ningún micro barato publica un **máximo** de corriente en Stop a −20 °C; solo ST, TI y Microchip publican máximos.

### Cited Findings

**Tabla resumen** (detalle y fuentes en las viñetas de abajo):

| Micro | Encapsulado / pines | Alimentación | Modo de espera con timer → corriente | Osc. lento (precisión) | Osc. rápido (precisión de fábrica) | Precio aprox. a 1000 u [2º] |
|---|---|---|---|---|---|---|
| PY32F002B (PUYA) | TSSOP‑20, también SOP8/QFN16 | 1,7–5,5 V | Stop+LPR+LSI+LPTIM: **1,70 µA típ.** (sin máx.) | LSI 32,768 kHz: 31,6–33,6 kHz a 25 °C; ±20 % de −40 a 105 °C | HSI 24 MHz: ±2 % de −40 a 85 °C (VCC 2,0–5,5 V) | ≈ 0,10–0,11 USD |
| PY32F002A (PUYA) | TSSOP‑20, SOP8 y otros | 1,7–5,5 V | Stop+LPR (1,0 V) con LSI/IWDG/LPTIM: **4,5 µA típ.**; con MR 6 µA | LSI: ±1 % a 25 °C/3,3 V; ±10 % de 0 a 70 °C; ±20 % de −40 a 85 °C | HSI: ±2 % de 0 a 85 °C; −4/+2 % de −40 a 85 °C | ≈ 0,08–0,10 USD |
| CH32V003 (WCH) | SOP8, TSSOP20, QFN20 | 2,7–5,5 V | Standby con LSI encendido: **10,26 µA típ.** a 3,3 V | LSI 128 kHz: 100–150 kHz | HSI: −1,2/+1,6 % de 0 a 70 °C; ±2,2 % de −40 a 85 °C | ≈ 0,10 USD (no verificado) |
| ATtiny202 (Microchip) | SOIC‑8 | 1,8–5,5 V | Standby con RTC a 1,024 kHz: **0,7 µA típ.; máx. 3,0 µA a 25 °C y 6,0 µA a 85 °C** | OSCULP32K: ±3 % a 25 °C; ±10 % de 0 a 70 °C; ±30 % en todo el rango | OSC20M: ±2 % (0–70 °C, respecto del valor guardado en fábrica); ±5 % en todo el rango | ≈ 0,43–0,54 USD |
| STM32L010F4 (ST) | TSSOP‑20 | 1,8–3,6 V | Stop sin RTC: **0,34 µA típ. / 0,99 µA máx.** (−40 a 25 °C); Stop+RTC: 0,54 µA típ.; Standby+IWDG+LSI: 0,8 / 1,6 µA máx. | LSI: 26–56 kHz; deriva −10/+4 % de 0 a 85 °C, una vez medida la frecuencia inicial | HSI16: ±1 % a 25 °C (probado en producción); ±2 % de −10 a 70 °C; −5,45/+3,25 % en todo el rango | ≈ 0,69 USD |
| MSP430FR2000 / FR2100 (TI) | TSSOP‑16, VQFN‑24 | 1,8–3,6 V | LPM3 con VLO (sin SVS): **0,87 µA típ. a 25 °C**; máx. 5,70 µA a 85 °C | VLO 10 kHz típ.; 0,5 %/°C; 4 %/V | DCO+FLL con REFO: ±1 % a 25 °C; ±2 % de −40 a 85 °C | no obtenido |
| HC32L110 (XHSC) | WQFN‑20, TSSOP16/20, CSP16 | 1,8–5,5 V (no verificado) | Deep sleep + RTC: **1,0 µA a 3 V** [2º] | no obtenido | no obtenido | ≈ 0,31 USD (WQFN‑20) |

**PUYA PY32F002B** (hoja de datos en chino, V1.2 2024, bajada de szlcsc) [DS]
- IDD(stop) con LPR y LSI encendido, con IWDG+LPTIM, solo IWDG o solo LPTIM: 1,70 µA típ. Con LSI apagado: 1,50 µA. Con MR (regulador principal): 75,3 µA. No publica máximo; el típico sale de caracterización, no de prueba en producción — [PY32F002B DS](https://atta.szlcsc.com/upload/public/pdf/source/20240614/9BF7F04977E783D9DE6B16365A17B529.pdf)
- LSI: fLSI = 31,6–33,6 kHz a TA = 25 °C y VCC = 3,3 V. Deriva por temperatura: ±10 % de 0 a 105 °C y ±20 % de −40 a 105 °C. Paso de trim 0,2 % — [misma DS](https://atta.szlcsc.com/upload/public/pdf/source/20240614/9BF7F04977E783D9DE6B16365A17B529.pdf)
- HSI 24 MHz: 23,83–24,17 MHz a 25 °C y 3,3 V (≈ ±0,7 %). Deriva: ±2 % de −40 a 85 °C con VCC 2,0–5,5 V, y −4/+2 % de 0 a 85 °C con VCC 1,7–5,5 V. La tabla del PDF se lee ambigua — [misma DS](https://atta.szlcsc.com/upload/public/pdf/source/20240614/9BF7F04977E783D9DE6B16365A17B529.pdf)
- VCC 1,7–5,5 V. VREFINT 1,17/1,2/1,23 V (±2,5 %), 100 ppm/°C máx. VREFINT necesita ≥ 15 µs de muestreo — [misma DS](https://atta.szlcsc.com/upload/public/pdf/source/20240614/9BF7F04977E783D9DE6B16365A17B529.pdf)
- Estado de pines: "salvo indicación contraria, todos los puertos están como **entrada analógica antes y después del reset**" (nota de la tabla de pines) — [misma DS](https://atta.szlcsc.com/upload/public/pdf/source/20240614/9BF7F04977E783D9DE6B16365A17B529.pdf)
- Precio: LCSC C7469098 (TSSOP‑20), escalón 490+ entre 0,1002 y 0,1132 USD según el snapshot; 4970+ ≈ 0,0936 USD [2º] — [LCSC C7469098](https://www.lcsc.com/product-detail/C7469098.html), [snapshot DS LCSC](https://www.lcsc.com/datasheet/lcsc_datasheet_2312180911_PUYA--PY32F002BF15P6TU_C7469098.pdf). En JLCPCB figura como parte "Extended" — [JLCPCB C7469098](https://jlcpcb.com/partdetail/C7469098)

**PUYA PY32F002A** (hoja de datos Rev0.4 y versión 2026; mismos valores) [DS]
- IDD(stop): 4,5 µA típ. con LPR y VDD de núcleo 1,0 V, con o sin LSI/IWDG/LPTIM. Con MR a 1,2 V: 6 µA. Sin máximo — [PY32F002A DS Rev0.4](https://hestore.hu/prod_getfile.php?id=16039), [PY32F002A DS 2026](https://atta.szlcsc.com/upload/public/pdf/source/20260722/4A8EF0D6AAA591A15F1E67AFA96A81B4.pdf)
- LSI: ±1 % a 25 °C y 3,3 V. Deriva ±10 % de 0 a 70 °C y ±20 % de −40 a 85 °C. Consumo del LSI 210 nA — [DS Rev0.4](https://hestore.hu/prod_getfile.php?id=16039)
- HSI: 7,94–8,06 / 23,83–24,17 MHz a 25 °C. Deriva ±2 % de 0 a 85 °C y −4/+2 % de −40 a 85 °C. Trim 0,1 % — [DS Rev0.4](https://hestore.hu/prod_getfile.php?id=16039)
- POR/PDR: subida 1,50/1,60/1,70 V, bajada 1,45/1,55/1,65 V. BOR elegible por option byte en 8 niveles de 1,8 a 3,2 V (subida), cada uno con ±0,1 V. Consumo del BOR 0,6 µA. tRSTTEMPO 4,0 típ. / 7,5 máx. ms. Rampa de VCC: subida sin límite (0 a ∞ µs/V); bajada ≥ 20 µs/V — [DS Rev0.4](https://hestore.hu/prod_getfile.php?id=16039)
- Corriente en Run: 8 MHz desde Flash 0,7 mA; con LSI 32 kHz, 95–170 µA. Wake-up desde Stop: 3,5 µs con MR, 6 µs con LPR — [DS Rev0.4](https://hestore.hu/prod_getfile.php?id=16039)
- Pines: "todos los puertos son **entradas flotantes** antes y después del reset". NRST tiene pull-up débil — [DS Rev0.4](https://hestore.hu/prod_getfile.php?id=16039)
- IWDG con reloj LSI. Se puede forzar por hardware desde option byte. "Despierta" de Stop por reset — [DS Rev0.4](https://hestore.hu/prod_getfile.php?id=16039)
- VREFINT 1,17/1,2/1,23 V — [DS Rev0.4](https://hestore.hu/prod_getfile.php?id=16039)
- Precio: LCSC/JLCPCB C5292059 (TSSOP‑20), ≈ 0,096–0,098 USD en 490+ y 4970+ según el snapshot; JLCPCB ≈ 0,081 USD en 4970+ [2º] — [JLCPCB C5292059](https://jlcpcb.com/partdetail/PUYA-PY32F002AF15P6TU/C5292059), [LCSC DS snapshot](https://www.lcsc.com/datasheet/lcsc_datasheet_2303271200_PUYA--PY32F002AF15P6TU_C5292059.pdf)

**WCH CH32V003** (hoja de datos V1.1, en inglés) [DS]
- Standby: con LSI encendido 10,26 µA a 3,3 V y 10,65 µA a 5 V; con LSI apagado 8,76 µA a 3,3 V. Son "valores medidos", sin máximo — [CH32V003 DS V1.1](https://static.chipdip.ru/lib/164/DOC045164018.pdf)
- VDD 2,7–5,5 V. POR/PDR: subida 2,32/2,5/2,68 V, bajada 2,3/2,48/2,66 V. Retardo de POR 12–22 ms. PVD de 2,7 a 4,4 V — [misma DS](https://static.chipdip.ru/lib/164/DOC045164018.pdf)
- LSI 100/128/150 kHz, 0,6 µA. HSI 24 MHz: −1,2/+1,6 % de 0 a 70 °C y ±2,2 % de −40 a 85 °C. VREFINT 1,17–1,23 V. Wake-up desde Standby: 200 µs — [misma DS](https://static.chipdip.ru/lib/164/DOC045164018.pdf)
- ADC: el error especificado vale con RAIN < 10 kΩ a fADC = 12 MHz — [misma DS](https://static.chipdip.ru/lib/164/DOC045164018.pdf)
- Medición de la comunidad: ≈ 10–11 µA en Standby [2º] — [element14](https://community.element14.com/technologies/embedded/b/blog/posts/low-cost-microcontrollers-using-a-ch32v003-risc-v-device?pifragment-7298=3), [ch32v003fun standby_autowake](https://git.c3pb.de/ahorn/ch32v003fun/-/raw/e44c7f40c297c76ed6d457cb85977f01742cab8a/examples/standby_autowake/README.md)

**Microchip ATtiny202** (DS40002318A) [DS]
- Standby con RTC a 1,024 kHz desde OSCULP32K, VDD = 3 V: 0,7 µA típ.; máx. 3,0 µA a 25 °C, 6,0 µA a 85 °C y 8,0 µA a 125 °C. Power-down con todo detenido: 0,1 µA típ., 2,0 µA máx. a 25 °C — [ATtiny202 DS](https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny202-204-402-404-406-DataSheet-DS40002318A.pdf)
- Consumo por periférico: RTC 1 µA, WDT 1 µA, OSCULP32K 0,5 µA. BOD continuo 19 µA; BOD muestreado a 1 kHz 1 µA — [misma DS](https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny202-204-402-404-406-DataSheet-DS40002318A.pdf)
- OSCULP32K: ±3 % a 25 °C y 3 V; ±10 % de 0 a 70 °C con 1,8–3,6 V; **±30 % en todo el rango** — [misma DS](https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny202-204-402-404-406-DataSheet-DS40002318A.pdf)
- OSC20M: ±2 % de 0 a 70 °C respecto del valor guardado en fábrica; ±3 % a 25 °C; ±5 % en todo el rango — [misma DS](https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny202-204-402-404-406-DataSheet-DS40002318A.pdf)
- POR: bajada 0,8–1,6 V, subida 1,4–1,8 V. BOD: nivel 0 1,7/1,8/2,0 V, nivel 2 2,4/2,6/2,9 V, nivel 7 3,9/4,2/4,5 V. VLM (aviso temprano) a +4/+13/+25 % sobre el BOD — [misma DS](https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny202-204-402-404-406-DataSheet-DS40002318A.pdf)
- Referencia interna de 1,1 V: ±2 % con VDD 1,8–3,6 V; la de 0,55 V: ±3 % — [misma DS](https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny202-204-402-404-406-DataSheet-DS40002318A.pdf)
- Precio: LCSC C2052951 (SOIC‑8), ≈ 0,43–0,54 USD en 1000+; Octopart 0,466 USD en 1000 [2º] — [LCSC C2052951](https://www.lcsc.com/product-detail/C2052951.html), [Octopart](https://octopart.com/part/microchip/ATTINY202-SSNR)

**ST STM32L010F4** (DS12323 Rev 3) [DS]
- Stop con todos los relojes apagados: 0,34 µA típ. / 0,99 µA máx. de −40 a 25 °C; 0,43 / 1,9 µA a 55 °C; 0,94 / 4,2 µA a 85 °C. Stop + RTC: 0,54 µA típ. (dato de la portada). Standby con IWDG y LSI: 0,8 / 1,6 µA máx. de −40 a 25 °C — [STM32L010F4 DS](https://www.st.com/resource/en/datasheet/stm32l010f4.pdf)
- LSI: 26/38/56 kHz (probado en producción); deriva −10/+4 % de 0 a 85 °C "una vez medida la frecuencia inicial"; consumo 400 nA típ., 510 nA máx. — [misma DS](https://www.st.com/resource/en/datasheet/stm32l010f4.pdf)
- HSI16: ±1 % a 25 °C y 3 V (garantizado en producción); ±1,5 % de 0 a 55 °C; ±2 % de −10 a 70 °C; −5,45/+3,25 % en todo el rango de V y T — [misma DS](https://www.st.com/resource/en/datasheet/stm32l010f4.pdf)
- VDD 1,8–3,6 V. Cinco umbrales de BOR de 1,8 a 3 V por option byte. VREFINT 1,202/1,224/1,242 V, **calibrado de fábrica en cada pieza** (VREFINT_CAL a 25 °C y 3 V) — [misma DS](https://www.st.com/resource/en/datasheet/stm32l010f4.pdf)
- Precio: LCSC C529415, ≈ 0,69 USD en 1000+ y 1,35 USD por unidad [2º] — [búsqueda LCSC C529415](https://www.lcsc.com/product-image/C529415.html), [JLCPCB C529415](https://jlcpcb.com/partdetail/C529415)

**TI MSP430FR2000 / FR2100** (SLASE78E) [DS]
- LPM3 con VLO, sin SVS: 0,76 µA típ. a −40 °C, 0,87 µA a 25 °C y 1,94 µA típ. / 5,70 µA máx. a 85 °C, a 3 V. Con SVS y XT1: 1,07 µA a 25 °C. LPM4 con RTC desde VLO: 0,59 µA a 25 °C — [MSP430FR2000 DS](https://www.ti.com/lit/ds/symlink/msp430fr2000.pdf)
- **El FR2000 no tiene ADC**: la columna "10-bit ADC channels" dice "–", y solo trae eCOMP. Para medir el capacitor con ADC hace falta el FR2100/FR2110/FR2111, que tienen 8 canales — [misma DS, tabla 6‑1](https://www.ti.com/lit/ds/symlink/msp430fr2000.pdf)
- VLO 10 kHz típ.; deriva 0,5 %/°C y 4 %/V. No publica tolerancia absoluta. REFO: ±3,5 % de −40 a 85 °C, pero consume 15 µA. DCO con FLL sobre REFO: ±1 % a 25 °C y ±2 % de −40 a 85 °C — [misma DS](https://www.ti.com/lit/ds/symlink/msp430fr2000.pdf)
- SVSH: bajada 1,71/1,81/1,86 V, subida 1,74/1,88/1,99 V. VREF+ de 1,2 V: 1,158–1,242 V — [misma DS](https://www.ti.com/lit/ds/symlink/msp430fr2000.pdf)

**XHSC HC32L110** [2º, la hoja de datos no se pudo bajar]
- 0,5 µA en deep sleep y 1,0 µA a 3 V con RTC corriendo — [CNX Software](https://www.cnx-software.com/2022/02/18/hc32l110-world-smallest-arm-mcu/), [blog allankliu](https://allankliu.blogspot.com/2023/05/hc32l110-cortex-m0-mcu-low-pin-count.html)
- Precio del HC32L110C6UA (WQFN‑20, LCSC C493490): ≈ 0,31 USD en 1000+; 0,3769 en 500+ y 0,3444 en 2500+ según la página más reciente [2º] — [LCSC C493490](https://www.lcsc.com/product-detail/C493490.html)

### Inferences
- **Mejor candidato por costo: PY32F002B.** Cuesta 1/2–1/7 de lo que cuestan ATtiny202 o STM32L010 y entra en presupuesto con 1,7 µA típ. El riesgo es que no publica corriente máxima ni a −20 °C. Hay que medir varias piezas en frío antes de comprometerse.
- **Si se exige un máximo garantizado,** STM32L010 y ATtiny202 son los únicos con máximos publicados por debajo de 5 µA a ≤ 25 °C: STM32L010 ≈ 1–1,6 µA máx. y ATtiny202 3,0 µA máx. Cuestan ≈ 0,5–0,7 USD.
- El PY32F002A consume 4,5 µA típ. Con la regla de 0,1 V/µA eso es ≈ 0,3 V más de pérdida que el PY32F002B, por ≈ 0,01 USD de diferencia. No conviene.
- El CH32V003 (≈ 10 µA) queda descartado por consumo. Además su POR sube hasta 2,68 V máx., que deja poco margen respecto de 3,3 V.
- Una medición de ADC cuesta muy poco energía. Ejemplo: 1 ms a ≈ 1 mA (Run a 8 MHz consume 0,7 mA según la DS del PY32F002A) son ≈ 1 µC, que en 676 µF son ≈ 1,5 mV. El costo real es el divisor de MΩ si queda conectado siempre (≈ 3,3 µA con 3 MΩ a 10 V). Conviene conmutarlo con un MOSFET o usar 10 MΩ y más.

### Gaps
- No obtuve datos primarios de **PY32L020** (dicen 0,7 µA en "deep stop" según [búsqueda](https://openpuya-website.pages.dev/en/mcu/PY32L020xx), sin verificar), **CH32V002**, **CH32L103**, **Padauk PFS154/PMS150C/PFS122**, **HC32L130**, **STM32C011/G030**, **PIC10F320/PIC12LF1552/PIC16LF15313**, **Nuvoton**, **Holtek**, **EFM8SB** ni **RL78**. Las hojas de datos de LCSC (wmsc.lcsc.com) y de Microchip para el PIC no se pudieron bajar desde este entorno.
- Padauk: un log de hobbista mide ≈ 0,3–0,5 µA con "stopsys" [2º] — [hackaday.io](https://hackaday.io/project/189464/log/216312). Otro comentario dice que el watchdog no despierta desde "stopexe" [2º] — [mikrocontroller.net](https://www.mikrocontroller.net/attachment/499899/main.c). No verificado. Hay que confirmar si el timer de ILRC puede despertar con menos de 5 µA.
- No hay máximo de corriente en Stop para PUYA ni WCH, y nadie publica el valor a −20 °C.
- Precio del MSP430FR2100 en LCSC: no obtenido.

---

## 2. Precisión de tiempo con oscilador RC interno (±5 s en 30–65 s)

### Takeaway
±5 s sobre 65 s es ±7,7 %. Ningún LSI barato lo garantiza **sin calibrar** en −20…+35 °C: PY32 da ±20 %, ATtiny ±30 % y STM32L010 26–56 kHz. Calibrando el LSI contra el HSI de fábrica al arrancar, el error queda acotado por el HSI: ≈ ±2 % en PY32F002B y STM32L010 y ±5 % en ATtiny202. Eso da ±1,3–3,3 s en 65 s, dentro del objetivo, sin cristal.

### Cited Findings
- PY32F002B: LSI 31,6–33,6 kHz a 25 °C (≈ −3,6/+2,5 % sobre 32,768 kHz), ±20 % de −40 a 105 °C. HSI ±2 % de −40 a 85 °C (VCC ≥ 2,0 V) — [PY32F002B DS](https://atta.szlcsc.com/upload/public/pdf/source/20240614/9BF7F04977E783D9DE6B16365A17B529.pdf)
- PY32F002A: LSI ±1 % a 25 °C y ±10 % de 0 a 70 °C. HSI −4/+2 % de −40 a 85 °C — [PY32F002A DS](https://hestore.hu/prod_getfile.php?id=16039)
- STM32L010: LSI 26–56 kHz sin calibrar. Deriva de −10/+4 % "una vez medida la frecuencia inicial", que es justamente el caso de calibrar al arranque. HSI16 ±1 % a 25 °C y ±2 % de −10 a 70 °C — [STM32L010 DS](https://www.st.com/resource/en/datasheet/stm32l010f4.pdf)
- ATtiny202: OSCULP32K ±30 % en todo el rango; OSC20M ±5 % en todo el rango — [ATtiny202 DS](https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny202-204-402-404-406-DataSheet-DS40002318A.pdf)
- MSP430: VLO deriva 0,5 %/°C y 4 %/V. FLL con REFO ±2 % de −40 a 85 °C — [MSP430FR2000 DS](https://www.ti.com/lit/ds/symlink/msp430fr2000.pdf)
- CH32V003: LSI 100–150 kHz (−22/+17 %) — [CH32V003 DS](https://static.chipdip.ru/lib/164/DOC045164018.pdf)

### Inferences
- **Procedimiento sugerido:**
  1. Al arrancar, con HSI encendido, contar N ciclos de LSI con un timer clockeado por HSI. En STM32 y PY32 se puede usar captura del LSI o el LPTIM; en el ATtiny, TCB en modo frecuencia contra el RTC. Tarda ≈ 10–50 ms, unos pocos µC.
  2. Calcular la cuenta de LPTIM o RTC equivalente a 30/45/60 s.
  3. Entrar en Stop.
- La temperatura cambia poco en 65 s, así que la deriva del LSI entre la calibración y el disparo es chica. La alimentación la regula el LDO a 3,3 V mientras haya headroom, lo que anula la deriva por tensión (4 %/V en el VLO del MSP430). **Inferencia, no medido.**
- **Error resultante (inferido):**
  - PY32F002B, −20…+35 °C: HSI ±2 % → 60 s ± 1,2 s.
  - ATtiny202: OSC20M ±5 % → 60 s ± 3 s, todavía dentro de ±5 s.
  - STM32L010: ±2 % más la deriva residual del LSI.
- **Sin calibrar (inferido):**
  - El PY32F002B a 25 °C (≈ ±3,6 %) cumple, pero a −20 °C no está garantizado: la especificación es ±20 % de −40 a 105 °C y hay que medirlo.
  - Con el 30 s ± 5 s (±16,7 %) el PY32 sin calibrar casi cumple; con 60–65 s ± 5 s no.
- **Cristal de 32 kHz:** no busqué precio. Agrega cargas y ≈ 1 s de arranque (tSTART,LFXT ≈ 1000 ms en el MSP430 — [DS](https://www.ti.com/lit/ds/symlink/msp430fr2000.pdf)) y no hace falta si se calibra contra el HSI.

### Gaps
- No encontré la deriva LSI vs. temperatura entre −20 y 0 °C en ninguna hoja de datos china; solo se publican bandas anchas.
- Precio del cristal de 32,768 kHz: no buscado.

---

## 3. Reset, brown-out y estado de pines durante la rampa (riesgo de disparo espurio del MOSFET)

### Takeaway
En el PY32F002A los pines son **entrada flotante** antes, durante y después del reset; en el PY32F002B son **entrada analógica**. Ninguno empuja la salida, pero tampoco la sujetan. El gate del MOSFET necesita **sí o sí una resistencia pull-down externa** para que, con el micro en reset o en la rampa, el heater no pueda dispararse. Conviene habilitar BOR o BOD (PY32: 1,8–3,2 V, ±0,1 V, 0,6 µA) y no el BOD continuo del ATtiny (19 µA).

### Cited Findings
- PY32F002A: "todos los puertos son entradas flotantes antes y después del reset". POR 1,50–1,70 V (subida). BOR por option byte en 8 niveles, 1,8–3,2 V ±0,1 V, 0,6 µA. Reset tRSTTEMPO 4–7,5 ms. Bajada de VCC ≥ 20 µs/V — [PY32F002A DS](https://hestore.hu/prod_getfile.php?id=16039)
- PY32F002B: puertos como "entrada analógica antes y después del reset" — [PY32F002B DS](https://atta.szlcsc.com/upload/public/pdf/source/20240614/9BF7F04977E783D9DE6B16365A17B529.pdf)
- CH32V003: POR/PDR de 2,3 a 2,68 V; retardo de POR 12–22 ms — [CH32V003 DS](https://static.chipdip.ru/lib/164/DOC045164018.pdf)
- ATtiny202: POR de subida 1,4–1,8 V. BOD continuo 19 µA, muestreado a 1 kHz 1 µA. Niveles de BOD 1,8/2,6/4,2 V típ. — [ATtiny202 DS](https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny202-204-402-404-406-DataSheet-DS40002318A.pdf)
- STM32L010: BOR de 1,8 a 3 V en cinco niveles — [STM32L010 DS](https://www.st.com/resource/en/datasheet/stm32l010f4.pdf)
- MSP430FR2xxx: SVSH de 1,71 a 1,99 V; el SVS suma ≈ 0,2 µA en LPM3 (1,07 contra 0,87 µA) — [MSP430FR2000 DS](https://www.ti.com/lit/ds/symlink/msp430fr2000.pdf)

### Inferences
- Para el PY32F002B conviene el BOR a ≈ 2,8–3,0 V (subida 3,0 V, bajada 2,9 V en los niveles de la tabla del 002A; los valores exactos del 002B no los extraje). Así el micro no arranca ni corre con VDD a medio camino mientras el LDO sube, y se apaga limpio cuando el capacitor se agota.
- Para la seguridad funcional: el micro no puede "quedar en 1" en reset porque el pin está en alta impedancia. El modo de falla peligroso es el firmware ejecutando y poniendo el pin en 1 antes de tiempo. Eso se mitiga con el IWDG por hardware vía option byte, con un AND con un temporizador analógico independiente y con un código que exija una secuencia en lugar de un solo bit. **Inferencia de diseño; no lo cubre ninguna fuente.**

### Gaps
- Tasas de falla (FIT) de estos micros: no busqué. PUYA y WCH no publican FIT.
- No encontré datos sobre glitches en los pines durante la rampa de VDD por debajo del POR (región < 1,5 V) para ningún fabricante.

---

## 4. ADC, referencia y divisores de MΩ

### Takeaway
Todos los candidatos con ADC traen bandgap de ≈ 1,2 V. Con ella se mide VDD midiendo VREFINT contra VDD. Su precisión va de ±2,5 % en PY32 y WCH a ±2 % en el ATtiny (1,1 V); ST calibra cada pieza en fábrica. Con divisores de MΩ el ADC necesita un capacitor externo en la entrada (≈ 10–100 nF) porque las especificaciones piden RAIN ≤ 10 kΩ.

### Cited Findings
- PY32F002A y PY32F002B: VREFINT 1,17/1,2/1,23 V, 100 ppm/°C máx. El 002B pide ≥ 15 µs de muestreo para VREFINT — [PY32F002B DS](https://atta.szlcsc.com/upload/public/pdf/source/20240614/9BF7F04977E783D9DE6B16365A17B529.pdf), [PY32F002A DS](https://hestore.hu/prod_getfile.php?id=16039)
- CH32V003: VREFINT 1,17–1,23 V. El error del ADC se especifica con RAIN < 10 kΩ a 12 MHz — [CH32V003 DS](https://static.chipdip.ru/lib/164/DOC045164018.pdf)
- STM32L010: VREFINT 1,202–1,242 V, medido en cada pieza y guardado en VREFINT_CAL — [STM32L010 DS](https://www.st.com/resource/en/datasheet/stm32l010f4.pdf)
- ATtiny202: ADC de 10 bits; referencia de 1,1 V ±2 % y de 0,55 V ±3 % (1,8–3,6 V) — [ATtiny202 DS](https://ww1.microchip.com/downloads/en/DeviceDoc/ATtiny202-204-402-404-406-DataSheet-DS40002318A.pdf)
- MSP430FR2100: ADC de 10 bits; VREF+ de 1,2 V entre 1,158 y 1,242 V; RI,MUX ≤ 2 kΩ — [MSP430FR2000 DS](https://www.ti.com/lit/ds/symlink/msp430fr2000.pdf)

### Inferences
- Para decidir "¿alcanza la tensión del capacitor para calentar?" alcanza con ±3–5 %. Con un divisor de 10 MΩ y un capacitor de 100 nF en el nodo, el ADC toma la carga de muestreo del capacitor sin error apreciable (la constante de tiempo es ≈ 1 s, así que hay que dejarlo cargar antes de la primera medición). **Inferencia.**

### Gaps
- No extraje la tabla de ADC (RAIN máx. vs. tiempo de muestreo) del PY32F002B ni del ATtiny202.

---

## 5. Programación en producción

### Takeaway
Todos los candidatos verificados tienen Flash o FRAM reprogramable por SWD, SDI o UPDI. No encontré información sobre el servicio de programación de JLCPCB ni costos; queda como gap.

### Cited Findings
- PY32F002A/B: Cortex‑M0+ con Flash de 20–24 KB, se programa por SWD — [openpuya PY32F002A](https://openpuya-website.pages.dev/en/mcu/PY32F002Axx)
- CH32V003: interfaz de un solo cable (SDI); existe bootloader UART comunitario [2º] — [ch32v003-uart-bootloader](https://github.com/74th/ch32v003-uart-bootloader)
- MSP430FR2000: FRAM, programación por SBW (Spy-Bi-Wire), según el diagrama de bloques — [MSP430FR2000 DS](https://www.ti.com/lit/ds/symlink/msp430fr2000.pdf)

### Inferences
- Para un lote de 1000 placas, programar con un pogo-pin SWD o UPDI en el banco de prueba (≈ 2–5 s por placa) es lo habitual. El OTP de Padauk o PMS150C abarata la pieza pero obliga a usar su programador y no permite corregir el firmware.

### Gaps
- Servicio y costo de programación de JLCPCB: no investigado en esta pasada.
- El ATtiny202 usa UPDI (dato conocido, no extraído de la DS en esta sesión).
