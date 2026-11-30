---
name: guia-de-viaje
description: Arma una guía de viaje de bolsillo (PDF A5 + cuadernillo A4 para imprimir y doblar) paso a paso, a partir de pasajes, tarjetas de embarque, boletos de bus/tren, briefing de trabajo y seguro. Usar cuando el usuario pida una guía, cronograma, itinerario o "paso a paso" de un viaje, o adjunte pasajes y pregunte qué le falta o cuál es el cronograma.
---

# Guía de viaje de bolsillo

Produce una guía **A5, un paso por página**, con horarios, QR en vivo, tarjetas de
embarque y boletos incrustados, Plan B y seguro al final. Se entrega en dos PDFs:
- `<Nombre>.pdf`: A5 página por página, para el celular.
- `<Nombre>_CUADERNILLO_A4.pdf`: A4 apaisado con 2 páginas por cara, ordenado para
  doblar al medio y grapar.

## 1. Reunir y verificar la información

1. **Extraé el texto** de cada PDF con `pdftotext -layout` (pasajes, boleto de bus, briefing,
   seguro). Si hay capturas de tarjetas de embarque, recortá el código de barras/Aztec
   con PIL. Si el boleto de bus/tren tiene QR embebido, sacalo con `pdfimages -j`.
2. **Armá la línea de tiempo completa puerta a puerta**: casa → aeropuerto → escalas →
   destino → alojamiento → trabajo → vuelta → casa. Para cada tramo: hora de salida y
   de llegada, **zona horaria**, duración, terminal, asiento, puerta.
3. **Detectá lo que falta** y decilo: tramos sin pasaje (p. ej. del destino al aeropuerto
   de vuelta), traslado al hotel, dirección del trabajo, contactos locales, seguro,
   fechas que no cierran (duración del trabajo contra las fechas de los vuelos).
4. **Preguntá con AskUserQuestion** (opciones de tocar sí/no) solo lo que cambia el plan:
   valija despachada o solo de mano, medio para los traslados (tren/taxi), si va a imprimir o
   usar el celular, si tiene datos en el exterior, quién lo busca.
5. **Verificá en la web todo dato operativo** antes de ponerlo: recorridos de líneas de tren
   y metro (las líneas cambian: confirmá en qué estación hay que cambiar), terminales,
   huelgas y cortes en esas fechas, tarifas fijas de taxi, requisitos de entrada (visa,
   ETIAS/EES), dirección y teléfono del consulado. Si las fuentes no coinciden, decilo y
   enseñale cómo confirmarlo en el lugar (cartel del andén, pantalla de salidas).

## 2. Reglas de contenido (preferencias del usuario)

- **Clara, concisa, profesional.** Nada de relleno. No poner "palabras que cambian",
  recomendaciones de comida típica ni curiosidades.
- **Cada hora con su zona entre paréntesis**: `13:00 (ARG)`, `11:30 (ESP)`. Se hace solo
  con `data-tz` en la sección (ver plantilla). En los vuelos mostrar las dos zonas y avisar
  cuándo cambiar el reloj.
- **Un paso por página** (dos si hace falta). Cada paso dice: qué hacer, a qué hora, cuánto
  tarda y **cuánto tiempo libre** queda (para trabajar, comer o descansar).
- **Marcar los momentos de apuro** (rojo) y los de **tiempo libre** (verde). El resto en
  azul oscuro y gris. **Pocos colores**: no agregar ámbar, violeta ni azul claro.
- **Alarmas** (`ALARMA`): al despertar en casa y a bordo de los vuelos nocturnos, con la
  hora en la zona del destino y en la del celular sin actualizar.
- **Comidas** (`DESAYUNO`, `ALMUERZO`, `CENA`): sugerir en qué momento conviene comer o
  comprar algo, según lo que sirvan a bordo.
- **`PUERTA`** de forma sutil: a qué hora estar cerca de la puerta en cada aeropuerto.
- **Carteles a seguir** como cartel negro con letras amarillas (`.sign`), en línea propia.
- **En cada espera de avión, dos QR oficiales**: la app/sección "Mis viajes" de la
  aerolínea (puerta, demoras) y la pantalla de salidas oficial del aeropuerto. Etiqueta
  `OFICIAL`. Para rutas y trenes, QR `EN VIVO` (Google Maps con tránsito, salidas de la
  estación, avisos del operador). Los mapas de aeropuertos: QR al mapa oficial, no a la
  home.
- **Tarjetas de embarque y boletos** incrustados con el código grande (≥36 mm), con
  asiento, embarque y salida.
- **Reserva y códigos clave** en la página de resumen, no en la portada.
- **Vuelta con el mismo detalle que la ida.** Si no hay tarjetas de la vuelta, dejar
  casilleros para anotar asientos y la fecha y hora en que abre el check-in online.
- **Plan B en una sola página**: 6–8 casos, título y una línea cada uno.
- **Contactos y datos útiles en una página** (emergencias, empresa, seguro, consulado,
  hora, moneda, enchufe, horarios de comida).
- **Seguro al final**: resumen de coberturas y el certificado original como anexo.
- No poner checklist dentro de la guía, salvo que lo pidan (va aparte, en el chat).

## 3. Armar el PDF

1. Copiá `assets/plantilla.html` a una carpeta de trabajo (scratchpad) y completala.
   Duplicá los bloques de paso que hagan falta. Las imágenes van en `img/` al lado.
2. Hacé un `qr.json` con las claves que usás (`assets/qr.ejemplo.json` de modelo).
   Probá con `curl -sIL` que cada URL responda antes de usarla.
3. Si hay contratapa, completá `assets/contratapa.html`.
4. Ejecutá:
   ```bash
   pip install qrcode pypdf pillow   # si faltan
   python3 .claude/skills/guia-de-viaje/scripts/build.py guia.html --qr qr.json \
       --anexo seguro.pdf --contratapa contratapa.html --salida Guia_Viaje_Destino
   ```
   El script agrega páginas en blanco antes de la contratapa para que el total sea
   múltiplo de 4.
5. **Revisá visualmente** (`pdftoppm -r 55` + hoja de contactos con PIL): que nada se
   superponga, que los carteles no tapen texto y que los QR entren en el pie.
6. Entregá los dos PDFs con SendUserFile y explicá cómo imprimir: **A4 apaisado, doble faz,
   girar por el borde corto, escala 100 %, apilar las hojas, doblar al medio y grapar**.

## 4. Durante el viaje

Si el usuario escribe mientras viaja (fotos de pantallas de salidas, links de Maps):
- Leé la pantalla y decile **qué tren o vuelo tomar, por qué vía o acceso y a qué hora**.
  Indicá también cuáles no tomar.
- Resolvé links cortos de Maps con `curl -sIL` para confirmar el lugar.
- Para avisos ("avisame cuando falte 1:30"), programá un `send_later` y mandá un
  `PushNotification` cuando se dispare. Aclarale que el aviso va por horario, no por
  ubicación.
