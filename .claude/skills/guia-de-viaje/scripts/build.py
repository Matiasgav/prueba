#!/usr/bin/env python3
"""Arma la guía de viaje A5 y el cuadernillo A4 para imprimir y doblar.

Uso:
  python build.py GUIA.html --qr qr.json [--anexo seguro.pdf ...] \
                  [--contratapa contratapa.html] [--salida Guia_Viaje]

- GUIA.html   : copia completada de assets/plantilla.html.
                {{ESTILOS}} y {{SCRIPT}} se reemplazan con assets/estilos.css y
                assets/zonas_y_paginas.js. {{QR:clave}} usa las URLs de qr.json.
                {{IMG:ruta}} incrusta una imagen (ruta relativa a GUIA.html).
- --anexo     : PDFs (p. ej. certificado del seguro) que se agregan al final,
                escalados a A5.
- --contratapa: HTML de una página que va última (contraportada).
- Si el total no es múltiplo de 4, se agregan páginas en blanco antes de la
  contratapa para que el cuadernillo cierre.

Genera <salida>.pdf (A5, para el celular) y <salida>_CUADERNILLO_A4.pdf
(A4 apaisado, 2 páginas por cara, orden de grapado al centro).
Imprimir el cuadernillo: doble faz, girar por el borde corto, escala 100 %.

Requiere: pip install qrcode pypdf pillow ; Playwright con Chromium (node).
"""
import argparse, base64, io, json, os, re, subprocess, tempfile

import qrcode
from qrcode.constants import ERROR_CORRECT_M
from pypdf import PdfReader, PdfWriter, Transformation, PageObject

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A5W, A5H = 148 / 25.4 * 72, 210 / 25.4 * 72


def qr_uri(data):
    q = qrcode.QRCode(error_correction=ERROR_CORRECT_M, box_size=8, border=1)
    q.add_data(data)
    q.make(fit=True)
    b = io.BytesIO()
    q.make_image(fill_color="#0E2A47", back_color="white").save(b, format="PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def img_uri(path):
    ext = "jpeg" if path.lower().endswith((".jpg", ".jpeg")) else "png"
    return f"data:image/{ext};base64," + base64.b64encode(open(path, "rb").read()).decode()


def expand(html, base, qrs):
    html = html.replace("{{ESTILOS}}", open(os.path.join(SKILL, "assets", "estilos.css"), encoding="utf-8").read())
    html = html.replace("{{SCRIPT}}", open(os.path.join(SKILL, "assets", "zonas_y_paginas.js"), encoding="utf-8").read())

    def q(m):
        k = m.group(1)
        if k not in qrs:
            raise SystemExit(f"Falta la clave QR '{k}' en qr.json")
        return qr_uri(qrs[k])

    html = re.sub(r"\{\{QR:([\w-]+)\}\}", q, html)
    html = re.sub(r"\{\{IMG:([^}]+)\}\}", lambda m: img_uri(os.path.join(base, m.group(1))), html)
    return html


def render(pairs):
    """pairs: [(html_path, pdf_path)] → PDFs A5 con Playwright."""
    calls = "\n".join(
        f"  await p.goto({json.dumps('file://' + h)}); await p.waitForTimeout(400);\n"
        f"  await p.pdf({{path:{json.dumps(o)}, width:'148mm', height:'210mm', printBackground:true, preferCSSPageSize:true}});"
        for h, o in pairs)
    js = ("const {chromium} = require('playwright');\n(async () => {\n"
          "  const b = await chromium.launch(); const p = await b.newPage();\n"
          f"{calls}\n  await b.close();\n}})();\n")
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write(js)
    env = dict(os.environ)
    try:
        root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
        if root:
            env["NODE_PATH"] = root
    except FileNotFoundError:
        pass
    subprocess.run(["node", f.name], check=True, env=env)


def to_a5(page):
    sw, sh = float(page.mediabox.width), float(page.mediabox.height)
    s = min(A5W / sw, A5H / sh)
    new = PageObject.create_blank_page(width=A5W, height=A5H)
    new.merge_transformed_page(page, Transformation().scale(s).translate((A5W - sw * s) / 2, (A5H - sh * s) / 2))
    return new


def booklet(src, out):
    pages = PdfReader(src).pages
    n = len(pages)
    b = PdfWriter()

    def side(left, right):
        sh = PageObject.create_blank_page(width=2 * A5W, height=A5H)
        sh.merge_transformed_page(pages[left - 1], Transformation())
        sh.merge_transformed_page(pages[right - 1], Transformation().translate(A5W, 0))
        b.add_page(sh)

    for k in range(n // 4):
        side(n - 2 * k, 1 + 2 * k)    # frente
        side(2 + 2 * k, n - 1 - 2 * k)  # dorso
    b.write(out)
    return len(b.pages)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guia")
    ap.add_argument("--qr", default=None)
    ap.add_argument("--anexo", nargs="*", default=[])
    ap.add_argument("--contratapa", default=None)
    ap.add_argument("--salida", default="Guia_Viaje")
    a = ap.parse_args()

    guia = os.path.abspath(a.guia)
    base = os.path.dirname(guia)
    qrs = json.load(open(a.qr, encoding="utf-8")) if a.qr else {}
    tmp = tempfile.mkdtemp()

    pairs = []
    rh = os.path.join(tmp, "guia.html")
    open(rh, "w", encoding="utf-8").write(expand(open(guia, encoding="utf-8").read(), base, qrs))
    pairs.append((rh, os.path.join(tmp, "guia.pdf")))
    if a.contratapa:
        ch = os.path.join(tmp, "contratapa.html")
        cpath = os.path.abspath(a.contratapa)
        open(ch, "w", encoding="utf-8").write(expand(open(cpath, encoding="utf-8").read(), os.path.dirname(cpath), qrs))
        pairs.append((ch, os.path.join(tmp, "contratapa.pdf")))
    render(pairs)

    w = PdfWriter()
    for pg in PdfReader(pairs[0][1]).pages:
        w.add_page(pg)
    for pdf in a.anexo:
        for pg in PdfReader(pdf).pages:
            w.add_page(to_a5(pg))
    back = PdfReader(pairs[1][1]).pages if a.contratapa else []
    while (len(w.pages) + len(back)) % 4:
        w.add_blank_page(width=A5W, height=A5H)
    for pg in back:
        w.add_page(pg)

    out = os.path.abspath(a.salida + ".pdf")
    w.write(out)
    bout = os.path.abspath(a.salida + "_CUADERNILLO_A4.pdf")
    hojas = booklet(out, bout)
    print(f"{out}  ({len(w.pages)} páginas A5)")
    print(f"{bout}  ({hojas // 2} hojas A4 doble faz)")


if __name__ == "__main__":
    main()
