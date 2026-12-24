"""Huellas SHA-256 de los scripts, datos de entrada y salidas de la revisión B (anexo Archivos).

Se corre al final, después de calculo_B.py, probabilidades_B.py y tablas_B.py. Escribe tab_B_hash.tex.
"""
import hashlib, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ARCH = [("datos_placa.py", "entrada: piezas, conexiones, juntas, precios"),
        ("modelo_fmea_A3_export.json", "entrada: modelo FMEA de A3 con sus factores"),
        ("lenguaje.py", "vocabulario"),
        ("calculo_B.py", "script"), ("probabilidades_B.py", "script"), ("tablas_B.py", "script"), ("esquema_B.py", "script"),
        ("costo_B.py", "modelo de precio"), ("variantes_B.py", "registro de versiones"),
        ("resultados_B.json", "salida sin redondear"), ("resultados_prob_B.json", "salida sin redondear"),
        ("filas_B_geo.json", "filas finales del modelo"), ("variantes_B.json", "salida de versiones"),
        ("filas_V0.json", "entrada: filas de la versión V0 (A3B.7) para el registro"),
        ("resultados_V0.json", "entrada: resultados de la versión V0 (A3B.7)"),
        ("herramientas/exportar_modelo.js", "exportó el modelo FMEA de A3 a JSON"),
        ("LEEME_auditor.txt", "instrucciones para reproducir")]
# Todos los archivos de ARCH, más las tablas que lee el informe, se adjuntan dentro del PDF (paquete embedfile).
EMB = [f for f, _ in ARCH] + ["referencias_B.tex", "VARIANTES.md"]
def sha(p):
    return hashlib.sha256(open(os.path.join(HERE, p), "rb").read()).hexdigest()
try:
    base = subprocess.run(["git", "-C", HERE, "log", "-1", "--format=%h"], capture_output=True, text=True).stdout.strip()
except Exception:
    base = "?"
o = [r"{\small\begin{tabular}{@{}>{\raggedright}p{5.8cm}>{\raggedright}p{3.6cm}l@{}}", r"\toprule Archivo & Función & SHA-256 (primeros 16)\\\midrule"]
for f, d in ARCH:
    o.append(r"\texttt{" + f.replace("_", r"\_") + "} & " + d + r" & \texttt{" + sha(f)[:16] + r"}\\")
o.append(r"\bottomrule\end{tabular}}")
open(os.path.join(HERE, "tab_B_hash.tex"), "w").write("\n".join(o))
open(os.path.join(HERE, "tab_B_hash_base.tex"), "w").write(base)
open(os.path.join(HERE, "tab_B_embed.tex"), "w").write("\n".join(r"\embedfile[desc={" + d + "}]{" + f + "}" for f, d in ARCH + [("referencias_B.tex", "referencias"), ("VARIANTES.md", "registro de versiones"), ("hashes_B.py", "huellas SHA-256 (este script no se huella a sí mismo)"), ("calculo_A3.py", "script de A3 (historia)"), ("probabilidades_A3.py", "script de A3 (historia)")]) + "\n")
print(base)
