# T26-02595 · Notas de campo para la interpretación de datos

Lo que anotaste en audios y mensajes durante la inspección (05 a 08/12/2026) y que afecta la lectura de los resultados. Es de uso interno y no va en los reportes diarios.

## ELCID: excitación
- **No se llegó a la tensión prevista.** Se buscaba excitar a 25 V, pero el variac no tenía potencia suficiente.
  - Se excitó a **21 V** y, desde la **ranura 2**, a **19 V**.
  - Un audio del lunes a las 12:39 dice **16,5 V**: confirmar cuál fue la tensión real en cada tramo.
- **Normalizar cada ranura a su propia excitación** antes de comparar contra el umbral (que está definido a flujo nominal de ensayo). Si hay ranuras medidas con tensiones distintas, no se pueden comparar tal cual.
- **Calibración pendiente de corregir** («hay que corregir calibración luego»).
- **Datos de la calibración** (audio del lunes, 12:39, a 16,5 V):

  | Dato | Valor |
  |---|---|
  | Corriente de falla | 72 mA |
  | Constante de calibración | 830 mA |
  | Lectura con falla | 225 mA |
  | Lectura sin falla | 153 mA |
- **Alimentación:** hasta que el cliente trajo otra extensión (lunes, ~12:18) la alimentación estuvo al límite. Revisar si la excitación fue estable en las ranuras medidas antes de ese cambio.

## ELCID: posición del bobinado de excitación
- El cable de excitación quedó montado cerca de la **ranura 60**, con los conductores a las **12 y a las 6**.
- Las ranuras cercanas al cable pueden mostrar distorsión de campo. Revisarlas con cuidado y, si dan dudosas, compararlas con una medición con el cable en otra posición.
- El cable se pasó por la tapa de acceso de hombre del lado DE, sin desarmar ese lado.

## Referencia axial y cobertura de cuñas
- **Referencia axial:** la parte de atrás de la guía se alineó con la primera cuña. Así se golpea la primera cuña, pero **es muy probable que la última cuña del otro extremo (DE) no se haya golpeado**. Marcarla como «sin dato», no como ajustada.
- **Ranura 1** (relevada el domingo): da la longitud de cuña y la cantidad de cuñas por ranura. Usarla como referencia de la grilla axial.
- **Ranura 25:** se midió como prueba antes de arrancar el barrido desde la ranura 1. Si quedaron dos registros, quedarse con el del barrido.

## Interrupciones: ranuras a revisar
- **Lunes 07/12**
  - Corte de luz de ~10:34 a ~12:10.
  - Corte de luz de ~15:05 a ~16:07.
  - Parada por RCO desde las 17:53.

  Las ranuras medidas justo antes o justo después de cada corte o parada pueden haber quedado con un registro incompleto, o con la excitación y la calibración cambiadas al retomar. Verificar continuidad.
- **Martes 08/12**
  - En la **ranura 32** se hizo el avance.
  - En la **ranura 39** se hizo el avance y **solo parte del retroceso**: el retroceso de la 39 está incompleto.
- **Avance:** 26 ranuras el lunes. El martes se completaron todas (11:18 en la 33; 12:18 en la 40).

## Otros
- **Megado:** el domingo el cliente hizo un megado (terminó a las 20:32), después de nuestras mediciones de ese día. No afecta los datos de ELCID ni de cuñas, pero conviene dejar constancia del estado del equipo.
- **Personal de apoyo:** el lunes hubo un acompañante nuevo. Si hubo maniobra manual del robot, revisar la consistencia de los registros de ese día.
