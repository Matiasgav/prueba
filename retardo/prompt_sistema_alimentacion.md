# Pedido de diseño: sistema de alimentación de una placa de retardo autoalimentada

Sos un ingeniero electrónico con experiencia en circuitos de micropotencia, fuentes de bajo costo y análisis de fallas. Tenés que diseñar **un solo bloque**: la etapa que toma el pulso de batería y carga el capacitor de reserva, más lo que haga falta para que la placa **nunca accione con energía insuficiente**. El resto de la placa (temporizador, llaves de descarga y calefactor) no se toca.

Respondé en español. Cada dato que uses (tensión máxima, corriente, precio, tolerancia) tiene que salir de una hoja de datos o de una página del distribuidor, citada con su enlace. Lo que estimes o supongas, marcalo como **supuesto**. No des nada por cierto sin respaldo.

---

## 1. Qué hace la placa

Es la liberación de lastre por tiempo de un vehículo sumergible de observación para lagos:

1. Se conecta una **batería de taladro inalámbrico** durante **300 ms** y se desconecta. La batería es de 12 V (3 celdas) o de 18 V (5 celdas).
2. Ese pulso carga el capacitor de reserva **C_F**: dos electrolíticos de 470 µF y 25 V en paralelo (940 µF nominales; en el peor caso, con tolerancia, frío y envejecimiento, **676 µF efectivos**).
3. Al cargarse C_F arranca un temporizador **TI TPL5010**, alimentado por un LDO **Holtek HT7533** (3,3 V). El temporizador cuenta **30 a 65 s**.
4. Al cumplirse el tiempo, dos MOSFET del lado bajo descargan C_F sobre un **calefactor** que corta un hilo y suelta el lastre.

Durante la espera no hay batería: todo sale de C_F.

---

## 2. El problema que hay que resolver

Si C_F queda **cargado a medias**, el temporizador arranca igual y acciona con poca energía: el hilo no se corta. Pasa en tres situaciones:

- **Batería floja, cerca del umbral de subtensión.** Hoy la llave de entrada (P-MOS controlado por un TL431) entra en zona lineal cerca del umbral, entre ≈ 8,95 y 9,73 V, y C_F carga solo parcialmente (por ejemplo, a 4,3 V con 9,5 V de línea).
- **Pulso cortado** antes de completar la carga.
- **Subida lenta** de la línea hasta la sobretensión.

**El objetivo es que no haya zonas de riesgo en ningún punto del rango de 0 a 40 V.** Para cualquier tensión y forma del pulso, la placa tiene que hacer una de dos cosas:

- **o bien acciona con la energía asegurada,**
- **o bien no arranca.**

No se puede asumir que la batería vaya a estar en un rango determinado. Para eso están las protecciones.

---

## 3. Requisitos

| Código | Requisito |
|---|---|
| C1.1 | Ninguna pieza se daña con **0 a 40 V sostenidos** en la entrada, en cualquier polaridad (hay un puente rectificador). |
| C1.2 | Bloqueo por **subtensión**: debajo de un valor **fijo** (U_SUB) no acciona. U_SUB se calcula: es la tensión que asegura la energía mínima al final del tiempo máximo (ver §4). |
| C1.3 | Bloqueo por **sobretensión**: arriba de un valor fijo, no carga. Hoy está en ≈ 22,4–25,6 V; cuanto más alto, mejor, sin superar los 25 V de C_F. |
| C1.4 | Todo el rango entre los dos umbrales es **completamente operativo**: carga, arranca y acciona con energía suficiente. |
| C1.5 | **Rango de baterías:** de 10 V (incluido, con margen) a **21,25 V** (5 celdas × 4,25 V, recién cargada). |
| Nuevo | **Sin zonas de riesgo:** no puede existir una combinación de tensión, temperatura, tolerancia o forma de pulso que haga arrancar el temporizador con C_F por debajo de la tensión de energía asegurada. |

Temperatura de trabajo: **−20 a +35 °C**.

---

## 4. Energía necesaria (cómo se calcula U_SUB)

- Energía mínima en el calefactor: **I²t ≥ 3,7 A²·ms**.
- Resistencia del lazo de descarga: ≈ **2,73 Ω** en el peor caso (calefactor 2,0 Ω + llaves + pistas + ESR + reserva).
- Tensión de corte del calefactor: **V_c = 2,75 V**.
- Consumo durante la espera: ≈ **9–15 µA** hoy. Todo µA agregado se resta de la energía: **I·t/C_e** (con 65 s y 676 µF, cada µA baja ≈ 0,1 V).
- Tensión mínima en C_F al arrancar la espera:

  V0 = √(2·R_w·E/C_e + V_c²) + I·t/C_e

  Hoy da **V0 ≈ 6,97 V**. La caída en los dos diodos del puente (≈ 0,69 V cada uno) se suma para obtener U_SUB en la línea; hoy **U_SUB ≈ 8,35 V**.

---

## 5. Diseño actual (N10) de la etapa de entrada

- **Puente:** MB10S. **D6:** BAV70, sensa la línea en las dos polaridades y da V_SEN.
- **Llave de carga Q_in:** P-MOS PJM2309PSA (60 V, V_GS ±20 V). R_GS 10 kΩ, R_G 3,3 kΩ.
- **R_s:** 4,7 Ω en serie con C_F.
- **Subtensión:** TL431B con divisor de 21,5 kΩ / 10 kΩ desde V_SEN, C_REF 100 nF y un cascodo BC846B (Q_c).
- **Sobretensión:** zener BZT52C22 + BC846B (Q_ov), que apaga el cascodo; histéresis con R_hy 1 MΩ.
- **Alimentación del temporizador:** C_F → R_D2 100 Ω → D2 (BAS116) → C_loc 10 µF → HT7533 → VDD.
- **Atención:** con la batería desconectada, V_R queda a la tensión de C_F por el diodo interno de Q_in, y la línea flota. La fuga inversa del puente puede alimentar V_SEN con µA. Cualquier circuito que se apoye en "hay línea" tiene que ser inmune a esa fuga.

---

## 6. Lo que ya se probó (no repetirlo sin una mejora concreta)

| Intento | Resultado |
|---|---|
| Histéresis R_UH (1–10 MΩ) de la llave a REF del TL431 | Con 1 MΩ elimina la zona, pero la fuga desde C_F (≈ 12 µA) sube U_SUB a 13,9 V. Con 3,3–10 MΩ queda una franja residual, porque la I_ref del TL431 (hasta 4 µA) obliga a usar un divisor de baja impedancia. |
| Traba de arranque: TL431 sobre V_CF + traba PNP/NPN (BC856B + BC846B) + llave Q_d | Funciona en simulación: nunca arranca con C_F < 7,66 V. Pero agrega 3 transistores, 1 diodo y 7 resistores, **+6 % de precio** y **22 juntas críticas**: P3 empeora de 1/8.084 a 1/6.889. **Rechazada por el usuario.** |
| Conversor a tensión fija (buck-boost, elevador, lineal) | Solo corre la franja de riesgo debajo de la tensión mínima del conversor y no resuelve el pulso cortado. Los buck-boost suben el precio entre +40 y +130 %. |

Práctica relevada en sistemas parecidos: los airbags aseguran la energía por diseño (ventana regulada); el flash, los "solar engines" y el bq25570 usan un detector con histéresis sobre el capacitor; los detonadores miden la tensión del capacitor antes del disparo.

---

## 7. Restricciones de costo y confiabilidad (son las que deciden)

- **Precio:** hoy N10 cuesta **1,662 USD por placa aceptada** (1000 u). El tope es el de N5, **1,6644 USD**. Se acepta subir **"un poquito"** (orientativo: ≤ 0,02 USD por placa).
  - Modelo de costo: costo por placa aceptada ≈ 1,289 × materiales + ensamblado por junta + costo por **tipo de pieza** nuevo. Reusar valores y tipos que ya están en la placa (BC846B, BAV70, PJM2309PSA, TL431B, resistores de 100 Ω, 3,3 kΩ, 10 kΩ, 21,5 kΩ, 100 kΩ, 1 MΩ, 10 MΩ) es más barato que agregar uno nuevo.
- **P3 (no acciona) igual o menor que en N10: 1 en 8.084 por placa y por uso.** Cada junta crítica nueva (aquella cuya apertura impide accionar) suma ≈ 9·10⁻⁷ a P3. Cada BJT tiene ≈ 1,9 FIT y cada resistor ≈ 0,024 FIT. Por eso **el número de juntas críticas importa más que las piezas mismas**.
- **P1 (acciona antes de 4 s), P2 (temprano) y P4 (tarde)** no pueden empeorar.
- **Consumo agregado durante la espera ≤ 1–2 µA.**
- **Piezas:** compradas en LCSC/JLCPCB, con hoja de datos del fabricante.

---

## 8. Qué tenés que entregar

1. **Varias opciones** (al menos 3, distintas entre sí). Para cada una:
   - esquemático, en texto o lista de conexiones con nombres de nodos;
   - cómo funciona y por qué elimina (o no) cada uno de los tres casos de riesgo de §2;
   - lista de piezas con número de parte, código LCSC, precio a 1000 u y fuente;
   - piezas, juntas y **juntas críticas** agregadas y quitadas respecto de N10;
   - consumo durante la espera y su efecto en V0 y U_SUB;
   - umbral de arranque o de bloqueo con su dispersión entre −20 y +35 °C y tolerancias;
   - tensiones máximas de cada pieza con 0–40 V sostenidos, contra su máximo de hoja;
   - modos de falla de cada pieza nueva (abierto, corto, deriva) y su efecto: P1, P2, P3, P4 o latente.
2. **Tabla comparativa** contra N10: precio, P3 estimada, juntas críticas, consumo, si cubre batería floja, pulso cortado y subida lenta, y riesgos que quedan.
3. **Recomendación** con su justificación, y lo que hay que verificar en simulación (ngspice) antes de adoptarla.
4. Si concluís que algún objetivo es **físicamente imposible** con esas restricciones, decilo y explicá por qué, con números, y proponé el mejor compromiso.

## 9. Criterios con los que se va a evaluar tu respuesta

- ¿Elimina **de verdad** las zonas de riesgo, incluido el pulso cortado, o solo las achica?
- ¿Deja el precio igual o apenas mayor y **P3 igual o menor**?
- ¿Cada dato tiene fuente? ¿Lo supuesto está marcado?
- ¿Consideraste la fuga de la línea flotante, la ESR de C_F durante la carga (puede adelantar un umbral 0,1–0,5 V) y el arranque falso por dV/dt al cargar?
- ¿Es simple de fabricar y de verificar?
