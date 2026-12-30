# Sensor inductivo de tres bobinas (adoptado)
Orden: `barrido.py .8 1.5 5.6 A` (acoplamiento en aire), `barrido3.py final 1.0 acero 0|1|2|3` (~2 min cada una, en paralelo), `opt3.py final 1|2|3|4`, `dibujo.py`. Se adopta el primer caso de `resultados.txt`.
Modelo: metales como chapas con flujo normal nulo; acero con impedancia de superficie a 5 MHz (mu relativa 100 y resistividad 2,5e-7 ohm m, supuestas). Bobinas en un solo plano a 1,0 mm del balancín; pared del robot metálica 2,0 mm detrás.
Validación: espira frente a chapa plana, 3 % respecto de la fórmula exacta. Ruido: 2 mV sobre 1,4 V, dato del IPS2200 (supuesto igual en el IPS2550).
