# Polea dentada de emergencia, 7 dientes, eje Ø4

Polea sin pestañas, cara de 19 mm y eje de Ø4. Tiene dos prisioneros separados 10 mm en sentido axial (z = 4,5 y 14,5, simétricos respecto del plano medio), centrados cada uno en un diente y a 102,86° entre sí (2 pasos). Abrazamiento de la correa: 170°.

¿Por qué 102,86° y no 120°? Con 7 dientes, 120° son 2,33 pasos, así que uno de los dos prisioneros caería siempre sobre un flanco. A 2 pasos, los dos quedan en el centro de un diente: la punta queda dentro del diente, lejos de la correa, y la rosca se alarga de 2,0 a 3,4 mm. La alternativa es 3 pasos (154,29°): se cambia `SEP_PITCHES` en el script.

## Archivos (`cad/`)

| Archivo | Contenido |
|---|---|
| `polea_XL_7T_oruga.step/.stl` | **Para imprimir y montar en la oruga.** M2 a 90° separados 8,2 mm, extremos rebajados |
| `polea_XL_7T_M2x2_90_taladrada.step/.stl` | **Para mecanizar en aluminio.** Huecos con broca Ø3,0 en Ø11,00; M2 a 90° |
| `polea_XL_7T_M2x2_90grados.step/.stl` | **Para tu eje (planos de 0,5 mm a 90°).** M2×2 a 90°, a ±6,4° del centro de diente. Pegar con epoxi para 0,3 N·m |
| `polea_XL_7T_M2x2_agujeroD.step/.stl` | Solo si los planos llegan hasta la punta del eje. XL, 7 dientes, agujero en D, 2 M2 sobre el plano |
| `polea_XL_7T_M2x2.step/.stl` | Agujero redondo: solo con epoxi para 0,3 N·m. XL, 7 dientes, agujeros Ø1,6 para roscar M2 |
| `polea_XL_7T_M3x3.step/.stl` | XL, 7 dientes, agujeros Ø2,5 para roscar M3 (ver condiciones) |
| `polea_XL_8T_M3x3.step/.stl` | XL, 8 dientes, M3 a 135°. **No entra: exterior 12,43 > 12** |
| `polea_XL_8T_M2x2.step/.stl` | XL, 8 dientes, M2 a 135°. **No entra: exterior 12,43 > 12** |
| `polea_5M_7T_M2x2.step/.stl` | HTD 5M, 7 dientes. Solo como referencia: no es viable |
| `correa_XL_170grados.stl`, `correa_5M_170grados.stl` | Correa envuelta 170° para verificar el engrane en CAD |
| `datos.json` | Geometría y resultados que usa el visor |

Los agujeros de los prisioneros están modelados al diámetro de la broca de roscado. Hay que pasarles el macho.

El visor 3D está en `visor/index.html`. Necesita `datos.json` en la misma carpeta.

## Resultados

| | XL · M2×2 | XL · M3×3 | 5M · M2×2 |
|---|---|---|---|
| Diámetro primitivo | 11,319 | 11,319 | 11,141 |
| Diámetro exterior | 10,811 | 10,811 | 9,998 |
| Diámetro de fondo | 7,77 | 7,77 | 5,52 |
| Pared bajo el hueco | 1,88 | 1,88 | 0,76 |
| Ancho de diente a media altura | 1,98 | 1,98 | 0,36 |
| Dientes engranados a 170° | 3 | 3 | 3 |
| Juego en el primitivo | 0,14 | 0,14 | 0,86 |
| Rosca útil | 3,40 | 3,40 | 1,08 |
| Prisionero vs. correa, eje redondo | luz 0,41 | **choca 0,22** | **choca 0,23** |
| Prisionero vs. correa, plano de 0,5 mm | luz 0,73 | **choca 0,18** | **choca 0,14** |
| Prisionero vs. correa, plano de 1,0 mm | luz 1,10 | luz 0,09 | luz 0,08 |
| Largo máximo sin tocar, eje redondo | 2,0 | 2,1 | 1,1 |

Cotas en mm.

- **XL + M2×2:** funciona incluso con el eje redondo. Un plano de 0,5 mm en el eje mejora el agarre.
- **XL + M3×3:** el M3 (Ø3) es más ancho que el diente (unos 2 mm) y roza el flanco de la correa. Funciona si acortás el prisionero a 2 mm o hacés un plano de 1 mm en el eje.
- **5M:** no es viable con Dp ≤ 12. Los dientes de la polea miden 0,36 mm de ancho y no hay material para roscar.

## Opción de 8 dientes (descartada: exterior 12,43 mm > 12 mm)

Con exterior ≤ 12 mm solo entran XL de 7 dientes (10,81) y 5M de 7 u 8 dientes (10,00 / 11,59). La 5M de 8 dientes tiene dientes de 0,54 mm de ancho y 0,7 mm de juego: no es viable. **La polea elegida es XL de 7 dientes con M2×2.**

Con 8 dientes el paso angular es 45°. Los prisioneros centrados en dientes quedan a 135° (3 pasos); la otra opción es 90°.

| XL, 8 dientes | M3×3 | M2×2 |
|---|---|---|
| Diámetro primitivo / exterior | 12,936 / 12,428 | 12,936 / 12,428 |
| Diámetro de fondo / pared bajo el hueco | 9,385 / 2,69 | 9,385 / 2,69 |
| Rosca útil | 4,21 | 4,21 |
| Prisionero vs. correa, eje redondo | luz 0,02 | luz 1,01 |
| Prisionero vs. correa, plano de 0,5 mm | luz 0,37 | luz 1,42 |
| Tensión efectiva a 0,3 N·m | 46 N | 46 N |

El M3×3 entra sin modificar. Con un plano de 0,5 mm en el eje queda con margen.

## Montaje en la oruga 00503-Z-200000 (`polea_oruga.py`)

Medido en el STEP del ensamble:

- Polea original: MXL de 15 dientes; la MXL calculada da 212,8 dientes, lo que valida el modelo.
- Eje: dos rebajes a 90°, centrados a ±4,1 mm (separación **8,2 mm**, no 10) y de 0,9 mm de profundidad en el CAD.
- Tensor: la polea tensora sube 4,2 mm (soporte contra bastidor) y baja 2,6 mm (perno Ø2,5 en ranura).
- Rodillo superior a 13,51 mm del eje motriz, con pestañas Ø16,7 desde |x| = 8,4.
- Abrazamiento real en la motriz: 208°, 4 dientes engranados.

| Correa | Largo primitivo | Tensora en marcha | Sobra con tensora a tope | Resultado |
|---|---|---|---|---|
| 168XL (84 dientes) | 426,72 | sube 5,27 (máx. 4,2) | −2,13 | **No entra** |
| 170XL (85 dientes) | 431,80 | sube 2,73 | 2,95 (hacen falta 3,5) | Entra, hay que sacar la tensora para montarla |
| **172XL (86 dientes)** | 436,88 | sube 0,19 | 8,03 | **Entra y se monta sin desarmar** |

**Por qué la 168XL no entra aunque es solo 0,2" más corta que la 170MXL:** la correa es 5,1–6,1 mm más corta (la 170MXL tiene 212–213 dientes), pero además el recorrido crece 4,9 mm al pasar a XL: +2,8 mm porque los dientes XL (1,27 mm) apoyan sobre los rodillos lisos y +2,1 mm por la motriz XL de 7 dientes. En total faltan 10,5 mm de recorrido: la tensora tendría que subir 5,27 mm y hoy sube 4,2.

**Para usar la 168XL igual:** rebajar 2 mm la cara superior del soporte de la tensora (00503-Z-200007), que hace tope contra el bastidor. El recorrido pasa a 6,2 mm (la ranura del perno permite 6,9) y en marcha la tensora queda a 5,27 mm, con 0,9 mm de reserva. Se monta sacando la polea tensora y reponiéndola con el soporte comprimido. Los resortes quedan 5,3 mm más comprimidos que con la correa original: más tensión en la correa.

**160MXL:** no sirve. Son 200 dientes (406,4 mm): la tensora tendría que subir 13 mm (11 mm aun con una motriz MXL de 10 dientes).

**Imanes:** la correa XL (2,3 mm) es 1,16 mm más gruesa que la MXL (1,14 mm). El entrehierro entre los imanes y el acero pasa de 0,89 a 2,05 mm; la adherencia estimada baja a ~78 % (cálculo aproximado con el campo en el eje de dos imanes Ø20×4 apilados).

Archivo: `cad/polea_XL_7T_oruga.step/.stl`. Igual que la versión de 7 dientes, con los M2 a 90° separados 8,2 mm (z = 5,4 y 13,6) y los extremos (1,2 mm por lado) rebajados a Ø10,0 para no pisar las pestañas del rodillo superior.

## Solución elegida: 168XL + soporte de tensora impreso + polea PETG con 6 prisioneros

Visor: `visor/index.html` (necesita `oruga_visor.json`, `montaje_172XL.json` y `rodadura.json` en la misma carpeta). Tiene la animación del montaje, el modelo 3D, los cortes por los planos de prisioneros, la rodadura sobre los rodillos lisos y la validación.

Piezas a imprimir en PETG:

| Archivo | Qué es |
|---|---|
| `cad/polea_XL_7T_oruga_B_M3.stl/.step` | Polea para la opción B (rebajes del eje profundizados a 1,2 mm, M3×3 en los rebajes) |
| `cad/polea_XL_7T_oruga_A_M2.5.stl/.step` | Polea para la opción A (rebajes como están, M2,5×2,5 en los rebajes) |
| `cad/00503-Z-200007_rebaje2.0_PETG.stl/.step` | Soporte de la tensora, 2,0 mm más corto (23,0 mm). `cad/00503-Z-200007_original.step` para comparar |

**Tensora:** el soporte original hace tope a 4,0 mm; el vástago 00503-Z-201002 a 6,0 mm; el tornillo de la ranura a 6,5 mm. Con 2,0 mm de rebaje el recorrido es 6,0 mm. La 168XL trabaja a 5,27 mm (reserva 0,48–0,98 mm según la tolerancia de largo de la correa). Montaje: sacar la polea tensora, cambiar el soporte, pasar la correa, empujar el soporte a tope, meter la polea tensora y su eje, soltar.

**Prisioneros (3 por plano; planos a z = 5,4 y 13,6, separados 8,2 mm como los rebajes del eje):**

| Plano | Ángulo | Apoya en | Opción B | Opción A | Luz con la correa |
|---|---|---|---|---|---|
| z = 5,4 | 32,25° | rebaje | M3×3 (rosca 2,01) | M2,5×2,5 | B 0,15 · A 0,42 (rebaje 0,9) |
| z = 5,4 | 128,57° | diente, eje redondo | M2,5×2,5 limado a 2,0 | igual | 0,23 |
| z = 5,4 | 282,86° | diente | M2,5 limado a 2,0 | igual | 0,23 |
| z = 13,6 | 122,25° | rebaje | M3×3 | M2,5×2,5 | igual |
| z = 13,6 | 231,43° | diente | M2,5 limado a 2,0 | igual | 0,23 |
| z = 13,6 | 25,71° | diente | M2,5 limado a 2,0 | igual | 0,23 |

Sin limar, un M2,5×2,5 en el diente queda a 0,07 mm de la correa y choca si el agujero sale corrido 1°. Par estimado sin pegar (sección 10 de `validacion_torque.py`): B 0,37–0,70 N·m (CS 1,2–2,3); A 0,28–0,54 N·m (CS 0,9–1,8).

**Rodadura sobre los rodillos lisos (`rodadura.py`):** los rodillos apoyan sobre los dientes del tramo inferior. Con XL un rodillo baja 0,29 mm en el hueco entre dientes (MXL 0,035). El módulo, apoyado en 3 rodillos, oscila 0,19 mm cada 5,08 mm de avance, con cabeceo de 0,10° (MXL: 0,015 mm). En promedio queda 1,12 mm más alto por el espesor de la correa.

## Fabricación en torno y fresa (`polea_XL_7T_M2x2_90_taladrada`)

Los huecos se hacen con broca: 7 agujeros Ø3,0 en una circunferencia Ø11,00, en barra de Ø16, y después se tornea el exterior a Ø10,81. Sin interferencia con la correa doblada; juego de 0,37 mm. Tolerancia de la circunferencia de agujeros: +0,05 mm interfiere en Ø11,10; hacia abajo solo aumenta el juego.

1. Torno: barra de Al 6061 de Ø16; agujero Ø3,9 y escariado Ø4 H7.
2. Fresa con divisor, pieza sobre perno de Ø4: 7 agujeros Ø3,0 pasantes, con picoteo, en Ø11,00. Divisor 40:1: 5 vueltas + 35 agujeros (círculo de 49).
3. Desde el centro de un hueco, girar 32,25° y 122,25°: agujeros Ø1,6 a z = 4,5 y 14,5, roscar M2.
4. Torno sobre perno de Ø4: exterior a Ø10,81 (−0,05/0), largo 19.
5. Desbarbar y achaflanar 0,2 mm las aristas.

En aluminio los M2 sobre los planos transmiten unos 0,64 N·m solo por roce (CS 2,1), sin pegar.

## Validación a 0,3 N·m en PETG, correa de 17 mm (`validacion_torque.py`)

Tensión efectiva Fe = 0,3 N·m ÷ 5,66 mm = **53 N**, 3 dientes engranados, el más cargado ~26 N.

| Elemento | Resultado |
|---|---|
| Dientes de la polea en PETG (correa de 17 mm) | flexión 1,6 MPa → CS 6,4. Cumple |
| Salto de dientes | cumple con tensión de montaje de 50–60 N por ramal (ramal flojo ≥ 22 N) |
| Correa XL de 17 mm | 0,6× a 1,6× de la capacidad de catálogo (vida larga). Aceptable para 24 h; revisar |
| Prisioneros M2 en agujero redondo | 0,16 N·m por roce → CS 0,5. **No alcanza** |
| Agujero en D, eje con plano de 0,5 mm | CS 1,7 (pico) / 3,3 (media). Cumple |
| Agujero redondo + epoxi | 0,96 N·m → CS 3,2. Cumple |

**Eje real con planos de 0,5 mm a 90°** (`polea_90.py`): prisioneros M2×2 a 90°, rosca útil 2,23 mm, 0,56 mm de luz con la correa. Por roce más la traba del plano transmiten ~0,17 N·m (CS 0,57): no alcanza solo. Con epoxi en el agujero: 1,06 N·m (CS 3,5).

Archivo con agujero en D: `cad/polea_XL_7T_M2x2_agujeroD.step/.stl` (`polea_D.py`): Ø4,10, plano a 1,55 mm del centro, los dos M2×2 sobre el plano a z = 4,5 y 14,5.

Control de tensión: en el centro del ramal, unos 350 g deben flechar 1/64 del largo del ramal (1,6 mm cada 100 mm).

## Método

`generar_polea.py` (CadQuery y Shapely) hace todo el proceso:

1. **Perfil por generación.** El diente de la correa, con 0,06 mm de holgura de flanco y 0,25 mm de profundidad extra (0,12 mm en 5M), rueda sin deslizar sobre la circunferencia primitiva y se resta del disco. Es lo que hace la fresa madre. Con 7 dientes el hueco trapezoidal de catálogo no sirve.
2. **Engrane.** La correa se dobla 170° alrededor de su línea primitiva. No hay interferencia entre dientes.
3. **Prisioneros.** Se prueba con un diente de correa en cada uno de los 7 huecos. Se mide cuánto se mete el prisionero, con el chaflán de su punta, dentro de la correa. Al barrer el ángulo, el mejor lugar resultó el centro del diente.

Los datos del diente XL son los de ISO 5296. El diente HTD 5M es una aproximación: punta circular de R1,5 y altura 2,06.

```bash
pip install cadquery shapely
python3 generar_polea.py
```

## Límites de uso

- XL pide como mínimo 10 dientes y 5M, 14. A Ø11,3 los cordones de la correa se fatigan. Trabajá con carga baja y revisá la correa.
- Con 3 dientes engranados la capacidad baja a cerca del 40 % de la nominal. Tensá bien la correa para que no salte de diente.
- Usá traba rosca media en los prisioneros.
