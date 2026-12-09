# Glosario y criterios del rubro

Lo cargan las correcciones del usuario. Leerlo antes de redactar. Agregar acá cada término o criterio nuevo que el usuario corrija o explique.

## Proyectos
- Número de proyecto: formato `T26-02595` (letra T, año en 2 cifras, guion, 5 cifras). Si el usuario dicta otro formato, normalizarlo a este y confirmarlo en el resumen.
- GRIS: servicio de inspección robótica de generadores (robot que ingresa al entrehierro). Título tipo: «Inspección robótica GRIS de generador».
- Cuando el servicio se hace para un contratista en la planta de un tercero (p. ej. PESS en planta Naturgy), el cliente es el contratista y la planta va en la ubicación.

## Generadores
- Entrehierro (no «intrehierro»/«entrehiero»): espacio entre rotor y estator por donde ingresa el robot.
- Lado excitación = NDE (non drive end). Lado no excitación = DE (drive end, lado turbina). Escribir «lado excitación (NDE)» / «lado DE» la primera vez.
- ELCID: ensayo de imperfecciones de laminación del núcleo del estator. Requiere un bobinado de excitación que se pasa por el entrehierro (cable de excitación).
- Tapa de acceso de hombre (manhole): alternativa para acceder sin desarmar un lado completo.
- Deflectores superiores e inferiores, tapas de ventilador: se desarman para acceder al entrehierro.
- Cabezas de bobina: extremos del bobinado del estator visibles al retirar deflectores.

## Criterios de redacción aprendidos
- Si una tarea la hizo personal del cliente, indicarlo al final de la viñeta («…, realizado por personal de PESS.»).
- Referenciar las fotos desde el texto: «(Foto 2)».
- Cuando no se pudo avanzar por causas del cliente o de otros contratistas, ponerlo en Atrasos sin culpar («por ensayos en curso sobre el equipo»), y lo pendiente en Próximo turno.
- Atrasos es solo lo que demoró o impidió trabajo planificado para el turno (esperas, permisos, equipo ocupado). Una tarea que simplemente falta hacer no es atraso: va en Próximo turno.
- En Atrasos, nombrar la causa de fondo primero: «Generador no disponible para la inspección robótica por ensayos en curso del cliente.» y después la consecuencia.

## Criterios del usuario (09/12/2026)
- Tono con el cliente: no ser duro. Dejar claro que no se pudo trabajar y por qué, en forma neutra («Generador no disponible por…», «Sin suministro eléctrico entre…»), sin calificar ni responsabilizar.
- Sin detalles técnicos de ensayo (tensiones de excitación, calibraciones, ajustes internos). Lo importante es el avance: ranuras inspeccionadas en el día y acumuladas, etapas completadas.
- Horario: hora de llegada a planta a hora de salida de planta. Los traslados hotel-planta no van en el reporte salvo que el usuario lo pida.
- Trabajo fuera de planta (software, preparación en hotel) va en un reporte sin numerar (`"sin_numerar": true`), fuera de los días en sitio.
- Bitácora tipo WhatsApp («[hora, fecha] Matias: …»): cada mensaje lleva la hora en que se envió, pero si el texto trae otra hora («Lunes 7 7:05 salgo»), vale la del texto. «Ayer» se resuelve contra la fecha del mensaje, no contra hoy.
- Videos: extraer fotogramas representativos (ffmpeg) y usarlos como fotos del anexo.
- Personal de apoyo del cliente que cambia de un día a otro: se registra en Atrasos en forma neutra («Cambio del personal de apoyo asignado. Se destinó tiempo a la inducción»).
- Cortes de energía: registrar solo la duración aproximada, sin hora de inicio y fin.
- Siglas del cliente que no se conocen (p. ej. RCO): mantenerlas tal cual, entre paréntesis, sin inventar el significado.
- Sin horas puntuales del reloj en el texto (las horas van solo en HORARIO). Expresar demoras por duración («demora de 1 h 45 min aprox.») o por momento general («durante la tarde», «en la última parte de la jornada»). La bitácora del usuario trae horas: son para calcular duraciones, no para copiarlas.
- Cuando no se pudo trabajar, decir lo que no se pudo hacer en términos de la tarea («No fue posible iniciar la inspección»), no de una acción física que puede leerse como que se intentó y falló («no fue posible ingresar con el robot»).
- Antes de entregar, revisar TODOS los días generados en la misma tanda con estos criterios, no solo el que se corrigió.
- Eventos SST: solo lo que el usuario reporte como evento SST. No convertir en SST comentarios de calor, goteos, izajes o esperas; si no los reporta, «Sin eventos SST.».
- Fotos: mirar cada archivo final antes de escribir el epígrafe (los nombres de WhatsApp se parecen y es fácil cruzarlos). El epígrafe describe solo lo que se ve: no poner «ingreso del robot» si el robot no aparece entrando. No repetir fotos ya usadas en días anteriores.
