# Registro de versiones del diseño

Generado por `variantes_B.py`. Calidad = costo por placa puesta (1000 u) + k·(P1+P2+P3+P4).

k del usuario: k1 = 1 000 000, k2 = k3 = k4 = 10 000 USD por falla.

| Versión | Parte de | Título | Estado | Costo USD | P1 | P2 | P3 | P4 | Esperado (k del usuario) | k=1e3 | k=1e4 | k=1e5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V0 | — | A3B.7 (base) | referencia | 2.321 | 4.73e-09 | 2.61e-06 | 1.51e-04 | 2.19e-06 |  | 3.960 | 2.55 | 3.96 | 18.02 |
| V1 | V0 | sin despachante | elegido (decisión del usuario, 24/12/2026) | 2.071 | 4.73e-09 | 2.61e-06 | 1.51e-04 | 2.19e-06 |  | 3.702 | 2.29 | 3.70 | 17.76 |
| V2a | V1 | conectores en J1 y J4 | descartado: no paga con k3 = 10 000 | 2.437 | 4.73e-09 | 2.61e-06 | 1.40e-04 | 2.19e-06 |  | 3.962 | 2.66 | 3.96 | 16.96 |
| V2b | V1 | soldadura con terminación mecánica en J1 y J4 | elegido: mejora en los dos modelos, sin costo | 2.071 | 4.73e-09 | 2.61e-06 | 1.27e-04 | 2.19e-06 |  | 3.463 | 2.27 | 3.46 | 15.36 |
| V3 | V2b | + Q5 doble en serie | implementado en A3B.10 (con R_H 1,3 MΩ por la V_DS de Q5B; P3 del modelo completo 1,1750e-4, igual al registro) | 2.135 | 4.73e-09 | 2.61e-06 | 1.18e-04 | 2.19e-06 |  | 3.429 | 2.32 | 3.42 | 14.43 |
| V4 | V3 | + Q2 doble | candidato: margen chico (20 %), depende de la tasa de familia | 2.200 | 4.92e-09 | 2.61e-06 | 1.10e-04 | 2.19e-06 |  | 3.418 | 2.38 | 3.41 | 13.72 |
| V5 | V4 | + Q1 y Q4 dobles | candidato: margen chico, depende de la tasa de familia | 2.328 | 5.28e-09 | 2.61e-06 | 9.47e-05 | 2.19e-06 |  | 3.401 | 2.50 | 3.40 | 12.35 |
| V6 | V5 | + Q_in doble | candidato: óptimo del modelo por 0,008 USD | 2.393 | 5.28e-09 | 2.61e-06 | 8.75e-05 | 2.19e-06 |  | 3.395 | 2.56 | 3.39 | 11.69 |

## Cambios

### V1: Importación por courier (PSP) sin despachante; gestión del courier 100 USD por envío (estimación del usuario; 50 como extremo bajo)
- Materiales: +0.0000 USD; juntas SMD +0; tipos +0; despachante o gestión 100 USD por envío
- ΔP: ninguno
- Fuente: [rg5608] [dhl26]
- Supuesto: gestión del courier: 100 USD por envío (usuario); guía DHL Argentina 2026: proceso de liberación 63 USD + 3 % de los tributos (mín. 15) ≈ 78 USD; con liberación formal +120, con intervención física +145
- Supuesto: la placa no requiere una intervención previa de otro organismo (exclusión H.I.b de RG 5608)
- Supuesto: cada envío ≤ 3000 USD FOB y ≤ 50 kg por pieza

### V2a: J1 y J4 con conector SMD JST PH (S2B-PH-SM4-TB, PHR-2, SPH-002T) en lugar de cables soldados
- Materiales: +0.2788 USD; juntas SMD +8; tipos +1
- ΔP: P3 -1.18e-05
- ΔP con todo en MIL-HDBK-217F: P3 +5.48e-06
- Fuente: [217F] [lcsc]
- Supuesto: todo modo de falla del conector o del crimpado lleva a P3 (abierto, mal contacto o corto en J1 o J4)
- Supuesto: el conector se enchufa antes de la prueba al 100 % y no se desenchufa después; si se enchufa después, el error de conexión no está cubierto
- Supuesto: PH: 2 A nominal; el pulso de accionamiento (≈ 4 A, < 1 s) excede el nominal continuo: verificar
- Supuesto: el crimpado lo hace el usuario o un proveedor de mazos (herramienta y mano de obra no incluidas)

### V2b: J1 y J4 soldados con terminación mecánica previa (cable pasado y doblado en el agujero, o terminal tipo torreta)
- Materiales: +0.0000 USD; juntas SMD +0; tipos +0
- ΔP: P3 -2.39e-05
- ΔP con todo en MIL-HDBK-217F: P3 -4.31e-06
- Fuente: [217F]
- Supuesto: la mejora de 217F entre soldadura a mano con y sin envoltura (× 0,054) se aplica al término de juntas a mano
- Supuesto: el cable doblado en el agujero equivale a «con envoltura» (no verificado; un terminal tipo torreta sí lo es)

### V3: Q5 doble en serie (un corto de Q5 ya no deja HAB a masa)
- Materiales: +0.0467 USD; juntas SMD +3; tipos +0
- ΔP: P3 -9.98e-06
- Fuente: [fet]
- Supuesto: el tiempo mínimo no cambia: lo fija el V_th más alto, ya tomado en el peor caso
- Supuesto: las dos V_DS en serie siguen por debajo del umbral de Q2 con 0,3 mA (a verificar en banco)
- Supuesto: la deriva de V_th de cualquiera de las dos puede alargar la liberación (se duplica esa fila)

### V3: Regla de clasificación B12: el WAKE forzado de U4 se cuenta una sola vez (P1 o P2, excluyentes)
- Materiales: +0.0000 USD; juntas SMD +0; tipos +0
- ΔP: P2 -4.27e-09
- Fuente: modelo (B12)
- Supuesto: corrección del modelo, no del diseño; agregada al registro en A3B.13 para que V3 coincida con el modelo completo

### V4: Q2 doble en paralelo (llave del lado bajo)
- Materiales: +0.0467 USD; juntas SMD +3; tipos +0
- ΔP: P3 -7.79e-06
- Fuente: [fet]
- Supuesto: la segunda pieza no agrega modos que lleven a P3
- Supuesto: las 3 juntas de Q2 dejan de ser críticas (la otra pieza conduce)
- Supuesto: los cortos de la segunda pieza son latentes y suben la combinación Q1 + Q2 de P1

### V5: Q1 doble en paralelo (llave del lado alto)
- Materiales: +0.0469 USD; juntas SMD +3; tipos +0
- ΔP: P3 -7.79e-06
- Fuente: [fet]
- Supuesto: la segunda pieza no agrega modos que lleven a P3
- Supuesto: las 3 juntas de Q1 dejan de ser críticas (la otra pieza conduce)
- Supuesto: los cortos de la segunda pieza son latentes y suben la combinación Q1 + Q2 de P1

### V5: Q4 doble en paralelo (mando de Q1)
- Materiales: +0.0467 USD; juntas SMD +3; tipos +0
- ΔP: P3 -7.23e-06
- Fuente: [fet]
- Supuesto: la segunda pieza no agrega modos que lleven a P3
- Supuesto: las 3 juntas de Q4 dejan de ser críticas (la otra pieza conduce)
- Supuesto: los cortos de la segunda pieza son latentes y suben la combinación Q1 + Q2 de P1

### V6: Q_in doble en paralelo (llave de carga)
- Materiales: +0.0469 USD; juntas SMD +3; tipos +0
- ΔP: P3 -7.23e-06
- Fuente: [fet]
- Supuesto: la segunda pieza no agrega modos que lleven a P3
- Supuesto: las 3 juntas de Q_in dejan de ser críticas (la otra pieza conduce)
- Supuesto: los cortos de la segunda pieza son latentes y suben la combinación Q1 + Q2 de P1

