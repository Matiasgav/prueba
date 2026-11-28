# Polea dentada de emergencia, 7 dientes, eje Ø4

Polea sin pestañas, cara de 19 mm, eje de Ø4 y dos prisioneros a 120°, separados 10 mm en sentido axial (z = 4,5 y 14,5, simétricos respecto del plano medio). Abrazamiento de la correa: 170°.

## Archivos (`cad/`)

| Archivo | Contenido |
|---|---|
| `polea_XL_7T_M2x2.step/.stl` | **Recomendada.** XL, 7 dientes, agujeros Ø1,6 para roscar M2 |
| `polea_XL_7T_M3x3.step/.stl` | XL, 7 dientes, agujeros Ø2,5 para roscar M3 (ver condiciones) |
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
| Dientes engranados a 170° | 3 | 3 | 3 |
| Juego en el primitivo | 0,14 | 0,14 | 0,86 |
| Punta del prisionero, eje redondo | luz 0,01 | **choca 0,86** | **choca 1,06** |
| Punta del prisionero, plano de 0,5 mm | luz 0,50 | **choca 0,36** | **choca 0,56** |
| Punta del prisionero, plano de 1,0 mm | luz 0,97 | luz 0,02 | **choca 0,06** |

Cotas en mm.

- **XL + M2×2:** funciona. Hacé un plano de 0,5 mm en el eje bajo cada prisionero.
- **XL + M3×3:** solo funciona si acortás el prisionero a 2 mm o hacés un plano de 1 mm en el eje.
- **5M:** no es viable con Dp ≤ 12. Los dientes de la polea miden 0,36 mm de ancho y no hay material para roscar.

## Método

`generar_polea.py` (CadQuery y Shapely) hace todo el proceso:

1. **Perfil por generación.** El diente de la correa, con 0,06 mm de holgura de flanco y 0,25 mm de profundidad extra (0,12 mm en 5M), rueda sin deslizar sobre la circunferencia primitiva y se resta del disco. Es lo que hace la fresa madre. Con 7 dientes el hueco trapezoidal de catálogo no sirve.
2. **Engrane.** La correa se dobla 170° alrededor de su línea primitiva. No hay interferencia entre dientes.
3. **Prisioneros.** Se prueba con un diente de correa en cada uno de los 7 huecos y se elige la posición angular del par (separado 120°) que choca menos y tiene más rosca.

Los datos del diente XL son los de ISO 5296. El diente HTD 5M es una aproximación: punta circular de R1,5 y altura 2,06.

```bash
pip install cadquery shapely
python3 generar_polea.py
```

## Límites de uso

- XL pide como mínimo 10 dientes y 5M, 14. A Ø11,3 los cordones de la correa se fatigan. Trabajá con carga baja y revisá la correa.
- Con 3 dientes engranados la capacidad baja a cerca del 40 % de la nominal. Tensá bien la correa para que no salte de diente.
- Usá traba rosca media en los prisioneros.
