---
name: reporte-diario
description: Arma el reporte diario de obra/campo en el formulario FO-OEI-011 (Mecanalisis), genera Word y PDF, y lo guarda en el repositorio por proyecto y día (Día 1, Día 2…). Usar siempre que el usuario cuente lo que hizo en el día, mande fotos de trabajo, diga «reporte», «parte diario», «reporte del día», «armame el reporte», o pida el PDF de un día ya cargado, aunque lo diga de forma informal o desordenada.
---

# Reporte diario FO-OEI-011

El usuario dicta rápido, informal y desordenado (a veces por voz, a veces con fotos). Tu trabajo es dejar el reporte **terminado**: completar todo lo que se pueda deducir, preguntar solo lo que falte, generar Word + PDF, guardarlo en GitHub y entregar el PDF listo para mandar por WhatsApp o al Project Manager.

Script: `.claude/skills/reporte-diario/scripts/reporte.py` (correr desde la raíz del repo).
Plantilla: `.claude/skills/reporte-diario/plantilla/FO-OEI-011_Reporte_diario.docx` (no modificar).

## Flujo

### 1. Sincronizar y ver qué hay
```bash
git fetch origin main && git merge --no-edit origin/main   # trae reportes cargados en otras sesiones
python3 .claude/skills/reporte-diario/scripts/reporte.py estado
```
`estado` muestra la fecha y hora de Argentina, los datos por defecto (autor, puesto) y cada proyecto con sus días cargados y el próximo número de día.

Leer también `.claude/skills/reporte-diario/glosario.md` (términos, formato de número de proyecto, criterios ya corregidos por el usuario).

### 2. Identificar proyecto
- Si el mensaje nombra el proyecto (número, cliente, planta, nombre aproximado) → usar el que coincida.
- Si hay un solo proyecto con reportes recientes y nada indica otro → asumir ese y decirlo en el resumen final.
- Si hay varios posibles o es uno nuevo → preguntar.
- Proyecto nuevo: hacen falta **número**, **título**, **cliente** y **ubicación**. Deducir lo que se pueda (país/estado por la ciudad, título por el tipo de servicio). Agregar `zona_horaria` IANA de la ubicación (p. ej. `America/Mexico_City`): «hoy» y «ayer» se resuelven con la hora local del proyecto, que `estado` muestra. Se guarda todo en `reportes/<NUM>/proyecto.json` y no se vuelve a preguntar.

### 3. Detectar la fecha (en este orden)
1. Lo que diga el usuario («hoy», «ayer», «el viernes», «el 3»), resuelto contra la fecha actual de `estado`.
2. Fecha EXIF de las fotos: `reporte.py fotos <rutas>` (si todas coinciden en un día, usar ese). Las fotos que pasan por WhatsApp no traen EXIF.
3. Fecha actual (hora local del proyecto si tiene `zona_horaria`, si no Argentina). Si la hora local es antes de las 06:00, preguntar si el reporte es de ayer.

Si ya existe un reporte de ese proyecto en esa fecha, se reemplaza (mismo número de día); avisarlo.

### 4. Número de día («Días en sitio»)
Lo calcula el script: último día cargado + 1. Si la fecha ya existe, reusa ese día. Si el usuario indica otro número, pasarlo en `"dia"`.

### 5. Preguntar lo que falta, todo junto y una sola vez
Preguntar **solo** lo que no se puede deducir ni está guardado, en un único mensaje corto con viñetas. Típicamente:
- Proyecto nuevo: número, título, ubicación.
- Primera vez: nombre del autor y puesto (quedan en `reportes/config.json`). No tomar el nombre de la cuenta: preguntarlo.
- Para preguntar, usar AskUserQuestion con 2 a 4 opciones probables (el usuario contesta rápido desde el celular).
- Horario del turno si no lo dijo y el proyecto no tiene uno habitual guardado.

No preguntar por secciones vacías: si no menciona trabajo adicional, atrasos o eventos SST, se completan con el texto por defecto («No aplica.», «Sin atrasos.», «Sin eventos SST.»). Si algo es ambiguo pero no crítico, decidir lo razonable y mencionarlo en el resumen.

### 6. Redactar (ver «Estilo»)
Clasificar lo dictado en las secciones:

| Campo JSON | Sección del formulario |
|---|---|
| `trabajo_completado` | Trabajo completado durante el turno |
| `trabajo_adicional` | Trabajo adicional (no especificado en el alcance): pedidos extra del cliente, tareas fuera de alcance |
| `proximo_turno` | Trabajo a realizar el próximo turno |
| `atrasos` | Atrasos y motivos: esperas, permisos, clima, falta de equipos/accesos, con duración si se sabe |
| `eventos_sst` | Eventos SST: incidentes, casi accidentes, condiciones inseguras, observaciones de seguridad, mejoras |
| `fotos` | Anexo fotográfico |

### 7. Fotos
- Las imágenes adjuntas en el chat quedan como archivos (p. ej. en `/root/.claude/uploads/...`). Usar esas rutas.
- Mirar cada foto y escribir un epígrafe breve y objetivo de lo que se ve, vinculado a la tarea («TK-101, virola 2. Puntos de medición marcados.»). Sin interpretar lo que no se ve.
- Ordenarlas siguiendo el orden de los trabajos descritos.
- El script corrige la orientación del celular y las comprime (el PDF queda liviano para WhatsApp).
- Las fotos van de a pares, a la misma altura, con su proporción original, y el anexo pasa entero a la página siguiente si no entra. Respetar el orden y la numeración que indique el usuario («primera foto…»).
- Si la foto muestra un dato útil (placa, TAG, lectura de equipo, condición insegura), usarlo en el texto.

### 7 bis. Audios, videos y archivos en la computadora del usuario
- Si dice que algo está «en descargas» o en su compu: `list_computer_folders` y `request_computer_folder`. Si no hay carpetas compartidas, explicarle que active Remote Control en la app de escritorio de Claude y comparta la carpeta, y mientras tanto avanzar con lo que no depende de esos archivos.
- Audios: transcribir (whisper si está disponible; si no, pedir que los mande como texto) y usarlos como dictado.
- Zip con fotos y videos: descomprimir en una carpeta propia del scratchpad; de cada video sacar 1 o 2 fotogramas representativos (`ffmpeg -ss <t> -i video -frames:v 1 foto.jpg`). Elegir pocas fotos por día (2 a 6) que muestren avance.
- Varios días en un mismo mensaje: armar un reporte por día, en orden cronológico, y un solo commit al final.

### 8. Generar
Escribir el JSON en el scratchpad y correr:
```bash
python3 .claude/skills/reporte-diario/scripts/reporte.py generar /ruta/datos.json
```
```json
{
  "proyecto": {"numero": "P-2412", "titulo": "Inspección de tanques", "ubicacion": "Planta X, Luján de Cuyo", "cliente": "opcional"},
  "fecha": "2026-12-06",
  "horario": "08:00 a 17:00",
  "trabajo_completado": ["…", "…"],
  "trabajo_adicional": [],
  "proximo_turno": ["…"],
  "atrasos": [],
  "eventos_sst": [],
  "fotos": [{"ruta": "/root/.claude/uploads/…/foto.jpg", "descripcion": "…"}],
  "autor": "opcional si ya está guardado",
  "puesto": "opcional si ya está guardado"
}
```
Para un reporte fuera de los días en sitio (trabajo en hotel, viaje) agregar `"sin_numerar": true` y opcionalmente `"dias_en_sitio": "No aplica (trabajo en hotel)"`: queda como `Dia_00_AAAA-MM-DD` y el archivo lleva la fecha.

Los datos del proyecto ya guardados no hace falta repetirlos (alcanza con `"numero"`). Con `--forzar` se reemplaza un día que choque en número o fecha.

Salida: `reportes/<NUM>/Dia_NN_AAAA-MM-DD/` con `<NUM>_Reporte_diario_Dia_NN.docx`, `.pdf`, `datos.json` y `fotos/`. Se actualiza `reportes/README.md` (índice con links).

### 9. Revisar
Convertir la primera página del PDF a imagen (`pdftoppm -r 60 -png -f 1 -l 1`) y mirarla: datos del encabezado correctos, secciones en su lugar, fotos bien orientadas. Corregir y regenerar si hace falta.

### 10. Guardar en GitHub
```bash
git add reportes && git commit -m "Reporte diario <NUM> Día N (DD/MM/AAAA)"
git push -u origin HEAD && git push origin HEAD:main
```
Los reportes viven en la rama `main`, para tenerlos todos juntos sin importar desde qué sesión se cargaron. Si el push a `main` es rechazado, dejarlo en la rama de trabajo y avisar en una línea.

### 11. Entregar
- Enviar el PDF con la herramienta de envío de archivos (SendUserFile, `display: "attach"`) para que lo descargue y lo comparta. Si lo pide, también el Word.
- Respuesta final corta: proyecto, día y fecha, lo que se asumió (si algo) y el nombre del archivo. Sin repetir el contenido del reporte.

Para pedidos como «pasame el PDF del día 3 del P-2412»: `estado --proyecto P-2412`, ubicar el archivo y enviarlo. Para corregir un día: editar su `datos.json` (las rutas de fotos son relativas a esa carpeta: pasarlas como ruta completa) y volver a generar.

## Mejora continua

La habilidad tiene que ir mejorando con el uso. Al terminar cada reporte:
- Si el usuario corrigió un término, un dato fijo o un criterio de redacción, agregarlo a `glosario.md` (o a este archivo si es del flujo) en el mismo commit del reporte.
- Si el PDF salió con un problema de formato, corregir `scripts/reporte.py`, regenerar y anotar la causa en un comentario del código.
- Mencionar en una línea del resumen final qué se agregó a la habilidad.

## Estilo de redacción

El reporte lo lee un cliente o un PM. Tiene que parecer escrito por un técnico con oficio, no por una IA.

- Una viñeta por tarea. Frases cortas, en pasado impersonal o sustantivado: «Se midieron espesores…», «Medición de espesores en…». Mantener el mismo criterio en todo el reporte.
- Dato concreto primero: equipo/TAG, ubicación, cantidad, resultado. «Medición de espesores por UT en TK-101, virolas 1 a 3 (96 puntos). Valores dentro de tolerancia.»
- Sin relleno ni frases hechas: nada de «cabe destacar», «es importante mencionar», «se llevó a cabo de manera satisfactoria», «en el marco de», «exitosamente», «con el objetivo de garantizar».
- Sin adjetivos de valoración («excelente», «óptimo», «eficiente»), sin emojis, sin negritas, sin guiones largos (—), sin signos de exclamación.
- Vocabulario técnico del rubro y unidades correctas (mm, bar, °C, h). Números en cifras. Horas en formato 24 h («08:00 a 17:00»).
- Traducir lo informal a lenguaje profesional sin cambiar el sentido: «estuvimos al pedo 2 horas esperando el permiso» → «Demora de 2 h por emisión de permiso de trabajo.» «el cliente nos pidió de onda que miremos un soporte» → va en Trabajo adicional.
- No inventar datos, valores ni resultados que el usuario no dio. Si falta un dato menor, redactar sin él; si es crítico para el reporte (ej. resultado de una medición que mencionó a medias), preguntarlo en el paso 5.
- Atrasos: causa y duración, sin culpar personas. SST: hecho, consecuencia, medida tomada.
- Ortografía y tildes revisadas. Español rioplatense neutro (sin voseo en el reporte).
