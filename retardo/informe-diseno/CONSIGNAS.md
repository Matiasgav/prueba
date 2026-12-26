# Consignas del usuario vigentes (retardo autoalimentado A3, revisión B)

Este archivo guarda las consignas que fijó el usuario para que no se pierdan entre revisiones.
Cada revisión del informe tiene que cumplirlas o decir, en el informe, cuál no cumple y por qué.
Se adjunta al PDF y el informe lo reproduce (sección «Consigna de tensión de entrada»).

## C1. Tensión de entrada (usuario, 25/12/2026)

Palabras del usuario:

- «Es importante asegurar que no se puedan romper los componentes con una sobre tension. Y que se bloquee
  con una sub tension. El rango que definen estos dos valores debe ser completamente operativo. Puede
  aparecer entre 0 y 40 V.»
- Sobretensión: «Que se bloquee si es lo mas barato a la tensión que se diseñe, cuanto mas tension
  operativo mejor, 26 V seria excelente si es que no varia el precio mas de un 5 %. Pero 16 tambien sirve.»
- Duración de los 40 V: **sostenida**.
- Subtensión: «Hay que calcularla, es la tension que asegura la tension minima (energia) al final del
  tiempo maximo.»
- «Documenta esto en el informe y para que no se pierda la consigna.»

Requisitos que se derivan:

1. **Sin daño de 0 a 40 V sostenidos**, con cualquier polaridad. Ninguna pieza puede quedar fuera de su
   máximo absoluto de hoja de datos, en régimen permanente, en ningún punto de ese rango. Si la protección
   depende de una pieza que absorbe energía (TVS), tiene que estar verificado que la soporta con 40 V
   sostenidos hasta que otra pieza (PTC) corta, y que con la PTC cortada ninguna pieza supera su máximo.
2. **Bloqueo por subtensión:** debajo del umbral U_SUB la placa no carga ni acciona. U_SUB se calcula:
   es la tensión de línea que, en el peor caso, deja en C_F la energía mínima que corta el hilo al final
   del tiempo máximo de espera. Toda la banda de tolerancia del umbral tiene que quedar por encima de ese
   valor. Palabras del usuario: «El valor de subtensión debe ser fijo»: U_SUB y el umbral se fijan por
   diseño, sin ajuste en fábrica.
3. **Bloqueo por sobretensión:** arriba del umbral U_SOB la placa no carga ni acciona, y no se daña
   (punto 1). U_SOB: lo más alto posible. 26 V si el costo por placa aceptada sube como máximo 5 %
   respecto del diseño vigente; si no, al menos 16 V. Se elige la opción más barata que cumpla.
4. **Rango operativo completo:** entre U_SUB y U_SOB (con sus tolerancias), la placa carga, acciona en la
   ventana y entrega la energía mínima en el peor caso.
5. Esta consigna reemplaza al requisito anterior «la protección contra sobretensión protege, nunca bloquea
   el accionamiento» y a los umbrales fijos de 9,0 V (no carga) y 10,8 V (carga).

Dato abierto del que depende: la energía mínima que corta el hilo sumergido no está medida
(entre 2 y 3,7 A²·ms). Mientras no se mida, U_SUB se informa para 2, 3 y 3,7 A²·ms.

## C2. Respaldo (usuario, 25/12/2026)

Palabras del usuario: «Necesito que todo esté respaldado por teoría y simulaciones.»

Requisito que se deriva: cada afirmación de que el diseño cumple (C1 incluida) tiene que tener
(a) un cálculo con los valores de hoja de datos citados y (b) una simulación del circuito completo en
el caso que se afirma. Si falta uno de los dos, el veredicto es «indeterminado», no «cumple». Esto se
suma a las consignas anteriores: no tomar nada por verdadero sin revisarlo con datos de fuentes; todo
referenciado; sin referencias a repositorios; vocabulario sin términos pirotécnicos.

## Estado

Estado (A3B.18): N5 no cumple C1.2 ni C1.3 (C1.1 indeterminado). Se conserva documentado.

## C3. Rediseño sin subir el precio (usuario, 25/12/2026)

Palabras del usuario: «Rediseñá conservando el diseño anterior en la documentación. Busquemos un mejor
diseño que resuelva esto, mejor en múltiples soluciones. No debe subir el precio.» Tope: costo por placa
aceptada de N5, 1,6644 USD. Los veredictos se dan requisito por requisito («no cumple» en bloque no).

Estado (A3B.19): cuatro diseños bajo el tope (N6 −0,13 %, N7 −0,34 %, N8 −3,00 %, N9 −2,25 %).
C1.1, C1.2 y C1.3 cumplen en simulación (C1.1 en régimen permanente; transitorio de V_EB de Q_c en
N6–N8; potencia de pulso de Q_in y energía de R_s sin verificar). C1.4 cumple en simulación dentro del
rango operativo. Riesgo abierto: en la zona de transición del umbral de subtensión (≈ 0,8–0,9 V en las
esquinas) puede haber un accionamiento con poca energía; la histéresis R_UH lo quita pero rompe C1.2
por fuga sobre C_F. Solo N6 opera con la línea de 12 V ±10 %. U_SOB 20,3–23,4 V; 26 V cuesta
+1,4 % (N8) y queda como alternativa, sin simular.

## C4. Baterías de taladro (usuario, 26/12/2026)

Palabras del usuario: «Debe operar entre 12 incluido y seguro y 20,3 está bien. De 10 a 20 V. Se va a
utilizar una batería de taladro inalámbrico de 12 V o 18 V.» «Evaluemos admitir ese rango operativo.»

Requisito que se deriva (C1.5): rango operativo garantizado de 10 V a 21,25 V (5 celdas × 4,25 V, batería
de 18 V recién cargada). Estado (A3B.20): N10 (N6 con R_U1 21,5 kΩ, R_GS 10 kΩ y BZT52C22) cumple en
simulación: opera de 9,73 a 22,73 V en el peor caso, 1,6620 USD (−0,14 % respecto de N5). Abierto: zona de
transición 8,95–9,73 V, potencia de pulso de Q_in, ensayo en banco y confirmar la batería concreta.
