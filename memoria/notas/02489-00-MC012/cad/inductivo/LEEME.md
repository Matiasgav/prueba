# Sensor inductivo
## Diseño adoptado: una sola placa con LDC1612, microcontrolador, potencia y CAN (numpy, scipy, shapely, matplotlib y KiCad 7)
Estado: componentes ubicados, pistas sin trazar.
1. `dos_bobinas.py`: pistas de las dos bobinas y control de separaciones. `placa_datos.py`: componentes y patas.
2. `borde.py`: contorno y tornillos, tomados de `../conjunto.py`. `ubicar.py SEMILLA SEGUNDOS`: ubica la potencia y escribe `placa/lugar_N.json`; el elegido es `placa/lugar.json`.
3. `armar.py` y `/usr/bin/python3 kicad.py`: arma `placa/sensor.kicad_pcb` y corre el control de reglas (`placa/control.txt`). Hoy solo marca las conexiones sin trazar y avisos de huellas sin biblioteca.
   Para más adelante: `rutear.py SEMILLA SEGUNDOS` traza las pistas (`placa/rutas_N.json`), `armar.py` toma el mejor y `kicad.py -f` exporta la fabricación. Las pruebas quedaron con un cruce sin resolver.
4. `figuras.py` y, después de `reales.py 0`, `senal.py`: figuras de la nota.
5. `reales.py 0..4` en paralelo y `reales_errores.py`: errores de ángulo y velocidad, ruido y temperatura. `reales.py 5 9.46`, `reales.py 6 7.26` y `reales.py 6 7.7` (sin R2, que va en paralelo): resistencia equivalente de cada bobina, de -20 a 70 °C. `golpe.py`: golpe completo simulado con cada chip (usa rea_0.npz y rea_1.npz; por ejemplo `golpe.py 20 5 corte=2 ruido=3`).

   Las bobinas y su simulación son las del diseño anterior, con dos LDC1101: no cambiaron de forma.

## Alternativa: IPS2550
Orden (python con numpy, scipy, shapely, ezdxf, matplotlib):
1. `real.py 0|1|2|3`: campo de la emisora con todos los metales (unos 2 min cada parte, en paralelo). `real.py 0 30 mub` y `real.py 0 300 mu`: otra permeabilidad del acero.
2. `tx.py`: inductancia y resistencia en alterna de la emisora. `layout.py 0|1|2`: búsqueda de los bordes de los lóbulos (alternativas probadas).
3. `final.py`: diseño adoptado contra los límites de la hoja, errores y corrección por temperatura; escribe `ips2550.json`.
4. `trazado.py`: pistas reales, control de separaciones, figura y `bobinas.dxf`. `verif.py`: continuidad y señal de esas pistas. `lugar.py`: componentes. `circuito.py`: figura.
5. `una.py 0|1|2|3` y `ldc1101.py`: comparación con el LDC1101 y una sola bobina. `dos_lados.py 0|1|2|3`: una bobina de cada lado. `ldc1101_carga.py 2|4`: si el chip puede excitarla.
6. Primera estimación de los dos LDC1101 en una placa: `par.py 0|1|2|3|4` en paralelo, después `par_errores.py`, `par_carga.py 6.5 5`.
7. Imán con TMAG6180 (carpeta `../iman`): `errores.py 0..5`; `sol.py amper-vueltas entrehierro`, campo que escapa del solenoide (medidas internas supuestas).

Modelo (`sim.py`): metales como chapas con flujo normal nulo; acero con impedancia de superficie a 4,5 MHz (permeabilidad relativa 100, resistividad 2,5e-7 ohm m, supuestas). Validado al 3 % con la fórmula de una espira frente a una chapa.
Tensión de la emisora: 4/pi por corriente por resistencia equivalente; supuesto, coincide con los límites de la hoja. Factor 10 entre la corriente de referencia (registro 0x07) y la de la emisora: deducido de 2016 uA y 20 mA máximos.

Fuentes: LDC1612 https://www.ti.com/lit/ds/symlink/ldc1612.pdf ; hoja del IPS2550 https://www.renesas.com/us/en/document/dst/ips2550-datasheet ; manual de programación https://www.renesas.com/document/man/ips2550-programming-guide ; guía de bobinas con blindaje R36AN0026EE0100 (Renesas); LDC1101 https://www.ti.com/lit/ds/symlink/ldc1101.pdf ; TMAG6180-Q1 https://www.ti.com/lit/ds/symlink/tmag6180-q1.pdf ; solenoide, 130 °C máximo en la bobina https://www.farnell.com/datasheets/3208119.pdf
