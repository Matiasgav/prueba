"""Huellas SHA-256 de los scripts, datos de entrada y salidas de la revisión B (anexo Archivos).

Se corre al final, después de calculo_B.py, probabilidades_B.py y tablas_B.py. Escribe tab_B_hash.tex.
"""
import hashlib, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ARCH = [("datos_placa.py", "entrada: piezas, conexiones, juntas, precios"),
        ("modelo_fmea_A3_neutro.json", "entrada: modelo FMEA de A3 con sus factores (textos en el vocabulario del informe)"),
        ("calculo_B.py", "script"), ("probabilidades_B.py", "script"), ("tablas_B.py", "script"), ("esquema_B.py", "script"),
        ("costo_B.py", "modelo de precio"), ("variantes_B.py", "registro de versiones"),
        ("disenos_B.py", "diseños A, B, C y D"),
        ("CONSIGNAS.md", "consignas vigentes del usuario (C1 tensión de entrada, C2 respaldo)"), ("consigna_B.py", "script: umbral de subtensión de la consigna C1"), ("consigna_B.json", "salida del script de la consigna"),
        ("resultados_B.json", "salida sin redondear"), ("resultados_prob_B.json", "salida sin redondear"),
        ("filas_B_geo.json", "filas finales del modelo"), ("variantes_B.json", "salida de versiones"), ("disenos_B.json", "salida de los diseños"),
        ("filas_V0.json", "entrada: filas de la versión V0 (A3B.7) para el registro"),
        ("resultados_V0.json", "entrada: resultados de la versión V0 (A3B.7)"),
        ("ajuste_mosfet.py", "ajuste de los MOSFET a sus hojas (A3B.14)"), ("ajuste_mosfet.json", "parámetros ajustados"),
        ("mlcc_samsung.json", "entrada: curvas de MLCC de Samsung"),
        ("simulacion_B.py", "simulación eléctrica (ngspice)"), ("simulacion_tablas_B.py", "figuras y tablas de la simulación y la comparación de diseños"),
        ("simulacion_B.json", "salida de la simulación"), ("simulacion_B_casos.jsonl", "cada caso simulado"),
        ("simulacion_B_formas.json", "formas de onda del caso nominal"),
        ("optimizacion_B.py", "búsqueda exhaustiva de combinaciones de diseño"), ("optimizacion_B.json", "salida de la búsqueda"),
        ("variantes_cf_B.py", "variantes de C\\_F y de la PTC F1 (ngspice)"),
        ("variantes_cf_B.json", "salida de las opciones de C\\_F"), ("variantes_ptc_B.json", "salida de C\\_F × PTC"),
        ("variantes_sens_B.json", "sensibilidad de la esquina de 10,8 V"), ("variantes_ptc_N2.json", "salida de C\\_F × PTC sobre N2"), ("variantes_cf_B_casos.jsonl", "cada caso simulado de las variantes"),
        ("LEEME_auditor.txt", "instrucciones para reproducir (secuencia vigente)"),
        ("VARIANTES.md", "registro de versiones (salida de variantes\\_B.py)"), ("referencias_B.tex", "referencias del informe"),
        ("simulacion_c1_B.py", "simulación de la consigna C1 (A3B.19)"), ("simulacion_c1_B.json", "salida de la simulación C1"),
        ("simulacion_c1_B_casos.jsonl", "cada caso simulado de C1"), ("simulacion_c1_tablas_B.py", "tablas de la consigna C1"),
        ("hojas/PJM2309PSA_PJSEMI.pdf", "hoja de datos [pjm]"), ("hojas/BC846B_FOSAN.pdf", "hoja de datos [bc846]"),
        ("hojas/BZT52C20_FOSAN.pdf", "hoja de datos [bzt]"), ("hojas/JK-mSMD030-60_Jinrui.pdf", "hoja de datos [jk]"),
        ("hojas/225RV0038_KNSCHA_RVT.pdf", "hoja y catálogo [rvt]"), ("hojas/ERJ-P_Panasonic.pdf", "hoja de datos [erjp]"), ("hojas/INR18650-25R_Samsung.pdf", "especificación de la celda [s25r]"),
        ("hashes_B.py", "este script (no se modifica al correr)")]
# Todos los archivos de ARCH, más las tablas que lee el informe, se adjuntan dentro del PDF (paquete embedfile).
EMB = [f for f, _ in ARCH]
def sha(p):
    return hashlib.sha256(open(os.path.join(HERE, p), "rb").read()).hexdigest()
try:
    base = subprocess.run(["git", "-C", HERE, "log", "-1", "--format=%h"], capture_output=True, text=True).stdout.strip()
except Exception:
    base = "?"
o = [r"{\small\begin{longtable}{@{}>{\raggedright}p{5.5cm}>{\raggedright}p{4.2cm}l@{}}", r"\toprule Archivo & Función & SHA-256 (primeros 16)\\\midrule\endhead"]
for f, d in ARCH:
    o.append(r"\texttt{" + f.replace("_", r"\_") + "} & " + d + r" & \texttt{" + sha(f)[:16] + r"}\\")
o.append(r"\bottomrule\end{longtable}}")
open(os.path.join(HERE, "tab_B_hash.tex"), "w").write("\n".join(o))
open(os.path.join(HERE, "tab_B_hash_base.tex"), "w").write(base)
open(os.path.join(HERE, "tab_B_embed.tex"), "w").write("\n".join(r"\embedfile[desc={" + d + "}]{" + f + "}" for f, d in ARCH) + "\n")
assert len(set(EMB)) == len(EMB)
print(base)
