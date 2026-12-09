#!/usr/bin/env python3
"""Generador de reportes diarios FO-OEI-011 (Word + PDF) con registro por proyecto.

Uso:
  reporte.py estado [--proyecto NUM]      Lista proyectos, días cargados y próximo día.
  reporte.py fotos RUTA [RUTA ...]        Muestra fecha/hora y GPS de las fotos (EXIF).
  reporte.py generar DATOS.json           Genera Word + PDF y actualiza el registro.

Estructura del registro (raíz del repositorio):
  reportes/config.json                       Datos por defecto (autor, puesto, horario).
  reportes/<NUM>/proyecto.json               Datos fijos del proyecto.
  reportes/<NUM>/Dia_NN_AAAA-MM-DD/          Un directorio por día:
      datos.json, fotos/, <NUM>_Reporte_diario_Dia_NN.docx / .pdf
  Día 00 = reporte sin numerar (fuera de los días en sitio, p. ej. trabajo en hotel o
  viaje): se activa con "sin_numerar": true y el archivo lleva la fecha en vez del día.
  reportes/README.md                         Índice generado automáticamente.
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt

SKILL_DIR = Path(__file__).resolve().parent.parent
PLANTILLA = SKILL_DIR / "plantilla" / "FO-OEI-011_Reporte_diario.docx"


def repo_root() -> Path:
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=SKILL_DIR,
                             capture_output=True, text=True, check=True).stdout.strip()
        return Path(out)
    except Exception:
        return SKILL_DIR.parent.parent.parent


ROOT = repo_root()
REPORTES = Path(os.environ.get("REPORTES_DIR", ROOT / "reportes"))


# ---------------------------------------------------------------- utilidades

def leer_json(p: Path, defecto=None):
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {} if defecto is None else defecto


def escribir_json(p: Path, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def slug(texto: str) -> str:
    texto = re.sub(r"[^\w\-]+", "_", str(texto).strip(), flags=re.UNICODE)
    return texto.strip("_") or "SIN_NUMERO"


def dias_de(proyecto_dir: Path):
    """Devuelve [(n, fecha, carpeta)] ordenado por número de día."""
    res = []
    for d in proyecto_dir.glob("Dia_*"):
        m = re.match(r"Dia_(\d+)_(\d{4}-\d{2}-\d{2})$", d.name)
        if d.is_dir() and m:
            res.append((int(m.group(1)), m.group(2), d))
    return sorted(res)


def fecha_larga(iso: str) -> str:
    f = dt.date.fromisoformat(iso)
    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    return f"{dias[f.weekday()].capitalize()} {f.strftime('%d/%m/%Y')}"


# ---------------------------------------------------------------- estado

def cmd_estado(args):
    hoy = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3)))
    print(f"Fecha y hora actual (Argentina, UTC-3): {hoy:%Y-%m-%d %H:%M} ({fecha_larga(hoy.date().isoformat())})")
    cfg = leer_json(REPORTES / "config.json")
    print("Datos por defecto (reportes/config.json):", json.dumps(cfg, ensure_ascii=False) if cfg else "ninguno cargado")
    proyectos = sorted(p for p in REPORTES.glob("*/") if (p / "proyecto.json").exists())
    if args.proyecto:
        proyectos = [p for p in proyectos if p.name == slug(args.proyecto)]
    if not proyectos:
        print("No hay proyectos registrados" + (f" con número {args.proyecto}." if args.proyecto else "."))
        return
    for p in proyectos:
        info = leer_json(p / "proyecto.json")
        dias = dias_de(p)
        print(f"\n== Proyecto {info.get('numero')} | {info.get('titulo')} | {info.get('ubicacion', '-')}")
        if info.get("zona_horaria"):
            from zoneinfo import ZoneInfo
            local = dt.datetime.now(ZoneInfo(info["zona_horaria"]))
            print(f"   Hora local del proyecto ({info['zona_horaria']}): {local:%Y-%m-%d %H:%M} ({fecha_larga(local.date().isoformat())})")
        print("   Datos:", json.dumps(info, ensure_ascii=False))
        for n, f, d in dias:
            print(f"   Día {n:>2}  {f}  (reportes/{d.relative_to(REPORTES).as_posix()})")
        if dias:
            print(f"   Último: Día {dias[-1][0]} ({dias[-1][1]}). Próximo: Día {dias[-1][0] + 1}.")
        else:
            print("   Sin reportes. Próximo: Día 1.")


# ---------------------------------------------------------------- fotos

def exif_info(ruta: Path):
    from PIL import Image
    info = {"ruta": str(ruta)}
    try:
        im = Image.open(ruta)
        ex = im.getexif()
        sub = ex.get_ifd(0x8769)
        fecha = sub.get(36867) or ex.get(306)
        if fecha:
            info["fecha"] = str(fecha)
        gps = ex.get_ifd(0x8825)
        if gps and 2 in gps and 4 in gps:
            def conv(v, ref):
                g = float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600
                return -g if ref in ("S", "W") else g
            info["gps"] = f"{conv(gps[2], gps.get(1)):.5f}, {conv(gps[4], gps.get(3)):.5f}"
        info["tamano"] = f"{im.width}x{im.height}"
    except Exception as e:
        info["error"] = str(e)
    return info


def cmd_fotos(args):
    for r in args.rutas:
        print(json.dumps(exif_info(Path(r)), ensure_ascii=False))


def preparar_foto(src: Path, dst: Path, max_lado=1600):
    """Corrige orientación EXIF, reduce y comprime para que el PDF pese poco."""
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(src))
    if im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    im.thumbnail((max_lado, max_lado))
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "JPEG", quality=80, optimize=True)
    return im.width, im.height


# ---------------------------------------------------------------- Word

def limpiar_celda(celda):
    """Deja la celda con un solo párrafo vacío conservando el estilo del formulario."""
    ps = celda.paragraphs
    for p in ps[1:]:
        p._element.getparent().remove(p._element)
    base = ps[0]
    for r in list(base.runs):
        r._element.getparent().remove(r._element)
    return base


def escribir_valor(celda, texto):
    p = limpiar_celda(celda)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.add_run(str(texto))


def nuevo_parrafo_tras(parrafo):
    nuevo = copy.deepcopy(parrafo._element)
    for r in nuevo.findall(qn("w:r")):
        nuevo.remove(r)
    parrafo._element.addnext(nuevo)
    from docx.text.paragraph import Paragraph
    return Paragraph(nuevo, parrafo._parent)


def escribir_lista(celda, items, vacio):
    p = limpiar_celda(celda)
    items = [i.strip() for i in (items or []) if str(i).strip()]
    if not items:
        p.add_run(vacio)
        return
    actual = p
    for k, item in enumerate(items):
        if k:
            actual = nuevo_parrafo_tras(actual)
        fmt = actual.paragraph_format
        fmt.left_indent = Cm(0.45)
        fmt.first_line_indent = Cm(-0.45)
        fmt.space_after = Pt(2)
        actual.add_run("•\t" + item)
        fmt.tab_stops.add_tab_stop(Cm(0.45))


def sin_bordes(tabla):
    tblPr = tabla._tbl.tblPr
    bordes = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:val"), "nil")
        bordes.append(e)
    tblPr.append(bordes)


FUENTE_EPIGRAFE = ["/usr/share/fonts/truetype/crosextra/Carlito-Italic.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"]
PX_CM = 80  # resolución de las láminas compuestas (~200 dpi)


def componer_lamina(grupo, numeros, alto_cm, sep_cm, destino):
    """Une 1 o 2 fotos (misma altura) con sus epígrafes debajo en UNA imagen.

    Motivo: dentro de la celda del formulario LibreOffice separa foto y epígrafe
    entre hojas aunque se marquen «conservar juntos»; una sola imagen no se parte.
    """
    from PIL import Image, ImageDraw, ImageFont
    alto = int(alto_cm * PX_CM)
    fotos = []
    for f in grupo:
        im = Image.open(f["archivo"]).convert("RGB")
        w, h = im.size
        fotos.append(im.resize((int(alto * w / h), alto), Image.LANCZOS))
    sep = int(sep_cm * PX_CM)
    ancho = sum(im.width for im in fotos) + sep * (len(fotos) - 1)
    fuente = None
    for ruta in FUENTE_EPIGRAFE:
        if Path(ruta).exists():
            fuente = ImageFont.truetype(ruta, int(0.30 * PX_CM))  # ~8,5 pt
            break
    fuente = fuente or ImageFont.load_default()
    lineas_por_foto = []
    for im, f, n in zip(fotos, grupo, numeros):
        texto = f"Foto {n}. {f.get('descripcion', '').strip()}".strip()
        lineas, actual = [], ""
        for palabra in texto.split():
            prueba = (actual + " " + palabra).strip()
            if fuente.getlength(prueba) <= im.width or not actual:
                actual = prueba
            else:
                lineas.append(actual)
                actual = palabra
        lineas.append(actual)
        lineas_por_foto.append(lineas)
    alto_linea = int(fuente.size * 1.25)
    alto_texto = max(len(l) for l in lineas_por_foto) * alto_linea + int(0.15 * PX_CM)
    lamina = Image.new("RGB", (ancho, alto + alto_texto), "white")
    d = ImageDraw.Draw(lamina)
    x = 0
    for im, lineas in zip(fotos, lineas_por_foto):
        lamina.paste(im, (x, 0))
        y = alto + int(0.12 * PX_CM)
        for l in lineas:
            d.text((x + (im.width - fuente.getlength(l)) / 2, y), l, font=fuente, fill=(40, 40, 40))
            y += alto_linea
        x += im.width + sep
    lamina.save(destino, "JPEG", quality=82, optimize=True)
    return lamina.width / PX_CM, lamina.height / PX_CM


def es_vertical(f):
    w, h = f["px"]
    return h > w


def ordenar_para_pares(fotos):
    """Reordena para que cada par tenga fotos de la misma orientación.

    Un par vertical + horizontal a la misma altura deja la vertical muy chica.
    Se recorre en orden y a cada foto se le busca la siguiente de igual
    orientación; la numeración final sigue este orden (se guarda así en datos.json).
    """
    resto, orden = list(fotos), []
    while resto:
        a = resto.pop(0)
        orden.append(a)
        pareja = next((b for b in resto if es_vertical(b) == es_vertical(a)), None)
        if pareja is not None:
            resto.remove(pareja)
            orden.append(pareja)
        else:
            orden.append(None)  # queda sola en su fila
    return orden


def agrupar_fotos(fotos):
    """Filas de 1 o 2 fotos según ordenar_para_pares (None = fila de una sola)."""
    grupos, fila = [], []
    for f in fotos:
        if f is None:
            grupos.append(fila)
            fila = []
            continue
        fila.append(f)
        if len(fila) == 2:
            grupos.append(fila)
            fila = []
    if fila:
        grupos.append(fila)
    return grupos


def escribir_fotos(celda, fotos, ancho_util_cm):
    """Anexo fotográfico: una lámina (fotos + epígrafes) por grupo, centrada."""
    p = limpiar_celda(celda)
    if not fotos:
        p.add_run("Sin registro fotográfico.")
        return
    ancho_disp = ancho_util_cm - 0.8
    sep = 0.5
    n_fotos = len([x for x in fotos if x is not None])
    alto_max = 10.0 if n_fotos <= 2 else 7.5  # 2 filas + SST + autor entran en una hoja
    carpeta = Path(next(x for x in fotos if x is not None)["archivo"]).parent
    actual = p
    for g, grupo in enumerate(agrupar_fotos(fotos)):
        if g:
            actual = nuevo_parrafo_tras(actual)
        actual.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fmt = actual.paragraph_format
        fmt.line_spacing_rule = WD_LINE_SPACING.SINGLE  # el estilo del formulario tiene interlineado fijo
        fmt.space_before = Pt(4)
        fmt.space_after = Pt(6)
        rel = sum(w / h for (w, h) in (f["px"] for f in grupo))
        tope = alto_max
        if len(grupo) == 1 and not es_vertical(grupo[0]) and n_fotos > 2:
            tope = min(alto_max, 6.0)  # horizontal sola: más baja para que el anexo entre en una hoja
        alto = min(tope, (ancho_disp - sep * (len(grupo) - 1)) / rel)
        reales = [x for x in fotos if x is not None]
        numeros = [reales.index(f) + 1 for f in grupo]
        with tempfile.NamedTemporaryFile(suffix=".jpg", dir=carpeta, delete=False) as tmp:
            destino = Path(tmp.name)
        w_cm, h_cm = componer_lamina(grupo, numeros, alto, sep, destino)
        actual.add_run().add_picture(str(destino), width=Cm(w_cm), height=Cm(h_cm))
        destino.unlink()


def quitar_espaciadores(doc):
    """Elimina los párrafos vacíos sobrantes entre tablas (había 4 tras el anexo)."""
    body = doc.element.body
    hijos = list(body)
    for a, b in zip(hijos, hijos[1:]):
        if a.tag == qn("w:p") and b.tag == qn("w:p") and not a.xpath("string(.)").strip() \
                and not a.findall(".//" + qn("w:sectPr")):
            body.remove(a)


def armar_docx(datos, proyecto, dia_n, fotos_prep, destino: Path):
    doc = Document(str(PLANTILLA))
    t = doc.tables
    sec = doc.sections[0]
    ancho_util_cm = (sec.page_width - sec.left_margin - sec.right_margin) / 360000

    titulo = proyecto["titulo"]
    extra = []
    if proyecto.get("cliente"):
        extra.append(f"Cliente: {proyecto['cliente']}")
    if proyecto.get("ubicacion"):
        extra.append(proyecto["ubicacion"])
    if extra:
        titulo = f"{titulo}. " + ". ".join(extra) + "."
    escribir_valor(t[1].cell(0, 1), titulo)
    escribir_valor(t[1].cell(1, 1), proyecto["numero"])
    escribir_valor(t[1].cell(2, 1), str(dia_n) if dia_n else (datos.get("dias_en_sitio") or "No aplica"))
    escribir_valor(t[1].cell(3, 1), dt.date.fromisoformat(datos["fecha"]).strftime("%d/%m/%Y"))
    escribir_valor(t[1].cell(4, 1), datos.get("horario") or proyecto.get("horario", ""))

    escribir_lista(t[2].cell(1, 0), datos.get("trabajo_completado"), "Sin tareas registradas.")
    escribir_lista(t[3].cell(1, 0), datos.get("trabajo_adicional"), "No aplica.")
    escribir_lista(t[4].cell(1, 0), datos.get("proximo_turno"), "A definir.")
    escribir_lista(t[5].cell(1, 0), datos.get("atrasos"), "Sin atrasos.")
    escribir_fotos(t[6].cell(1, 0), fotos_prep, ancho_util_cm)
    if fotos_prep:  # el título del anexo no queda solo al pie de página
        for par in t[6].cell(0, 0).paragraphs:
            par.paragraph_format.keep_with_next = True
        t[6].rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    escribir_lista(t[7].cell(1, 0), datos.get("eventos_sst"), "Sin eventos SST.")
    escribir_valor(t[8].cell(0, 1), datos.get("autor") or proyecto.get("autor", ""))
    escribir_valor(t[8].cell(1, 1), datos.get("puesto") or proyecto.get("puesto", ""))

    for fila in t[8].rows:  # AUTOR y PUESTO siempre en la misma hoja
        fila._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for par in fila.cells[0].paragraphs:
            par.paragraph_format.keep_with_next = True
    quitar_espaciadores(doc)
    cp = doc.core_properties
    cp.title = f"Reporte diario {'Día ' + str(dia_n) if dia_n else datos['fecha']} - {proyecto['numero']}"
    cp.author = datos.get("autor") or proyecto.get("autor", "")
    cp.comments = ""
    doc.save(str(destino))


def a_pdf(docx: Path):
    with tempfile.TemporaryDirectory() as perfil:
        subprocess.run(["soffice", f"-env:UserInstallation=file://{perfil}", "--headless",
                        "--convert-to", "pdf", "--outdir", str(docx.parent), str(docx)],
                       check=True, capture_output=True, timeout=180)
    pdf = docx.with_suffix(".pdf")
    if not pdf.exists():
        sys.exit("ERROR: LibreOffice no generó el PDF")
    return pdf


def nombre_base(numero, n, fecha):
    if n:
        return f"{slug(numero)}_Reporte_diario_Dia_{n:02d}"
    return f"{slug(numero)}_Reporte_diario_{fecha}"


# ---------------------------------------------------------------- índice

def actualizar_indice():
    lineas = ["# Reportes diarios", "", "Índice generado automáticamente por la habilidad `reporte-diario`.", ""]
    for p in sorted(x for x in REPORTES.glob("*/") if (x / "proyecto.json").exists()):
        info = leer_json(p / "proyecto.json")
        lineas += [f"## {info.get('numero')} · {info.get('titulo')}",
                   f"Ubicación: {info.get('ubicacion', '-')}", "",
                   "| Día | Fecha | PDF | Word |", "|---|---|---|---|"]
        for n, f, d in dias_de(p):
            base = nombre_base(info["numero"], n, f)
            rel = d.relative_to(REPORTES).as_posix()
            lineas.append(f"| {n or 'Sin numerar'} | {dt.date.fromisoformat(f):%d/%m/%Y} | [PDF]({rel}/{base}.pdf) | [Word]({rel}/{base}.docx) |")
        lineas.append("")
    (REPORTES / "README.md").write_text("\n".join(lineas), encoding="utf-8")


# ---------------------------------------------------------------- generar

OBLIGATORIOS_PROYECTO = ["numero", "titulo"]


def cmd_generar(args):
    datos = json.loads(Path(args.datos).read_text(encoding="utf-8"))
    cfg = leer_json(REPORTES / "config.json")
    p_in = datos.get("proyecto", {})
    if not p_in.get("numero"):
        sys.exit("ERROR: falta proyecto.numero")
    pdir = REPORTES / slug(p_in["numero"])
    proyecto = {**{k: cfg[k] for k in ("autor", "puesto", "horario") if k in cfg},
                **leer_json(pdir / "proyecto.json"),
                **{k: v for k, v in p_in.items() if v},
                **{k: datos[k] for k in ("autor", "puesto") if datos.get(k)}}
    faltan = [k for k in OBLIGATORIOS_PROYECTO if not proyecto.get(k)]
    if not datos.get("fecha"):
        faltan.append("fecha")
    if not (datos.get("autor") or proyecto.get("autor")):
        faltan.append("autor")
    if faltan:
        sys.exit("ERROR: faltan datos: " + ", ".join(faltan))
    dt.date.fromisoformat(datos["fecha"])

    existentes = dias_de(pdir)
    mismo = [d for d in existentes if d[1] == datos["fecha"]]
    if datos.get("sin_numerar"):
        dia_n = 0
    elif datos.get("dia"):
        dia_n = int(datos["dia"])
    elif mismo:
        dia_n = mismo[0][0]  # se reemplaza el reporte de esa fecha
    else:
        dia_n = max([n for n, _, _ in existentes] + [0]) + 1

    for n, f, d in existentes:
        if ((n == dia_n and dia_n) or f == datos["fecha"]) and d.name != f"Dia_{dia_n:02d}_{datos['fecha']}":
            if not args.forzar:
                sys.exit(f"ERROR: ya existe {d.name}. Revisá día/fecha o usá --forzar para reemplazarlo.")
            shutil.rmtree(d)
    ddir = pdir / f"Dia_{dia_n:02d}_{datos['fecha']}"
    if ddir.exists():
        shutil.rmtree(ddir / "fotos", ignore_errors=True)
    ddir.mkdir(parents=True, exist_ok=True)

    fotos_prep = []
    for i, f in enumerate(datos.get("fotos", []), 1):
        src = Path(f["ruta"]) if isinstance(f, dict) else Path(f)
        desc = f.get("descripcion", "") if isinstance(f, dict) else ""
        dst = ddir / "fotos" / f"foto_{i:02d}.jpg"
        px = preparar_foto(src, dst)
        fotos_prep.append({"archivo": dst, "descripcion": desc, "px": px})

    disposicion = ordenar_para_pares(fotos_prep)
    fotos_prep = [x for x in disposicion if x is not None]  # numeración = orden del anexo
    base = nombre_base(proyecto["numero"], dia_n, datos["fecha"])
    docx = ddir / f"{base}.docx"
    armar_docx(datos, proyecto, dia_n, disposicion, docx)
    pdf = a_pdf(docx)

    # Registro: datos del día (con rutas relativas) y del proyecto
    guardado = dict(datos)
    guardado["dia"] = dia_n
    guardado["fotos"] = [{"archivo": f"fotos/{x['archivo'].name}", "descripcion": x["descripcion"]} for x in fotos_prep]
    escribir_json(ddir / "datos.json", guardado)
    escribir_json(pdir / "proyecto.json", {k: proyecto[k] for k in
                  ("numero", "titulo", "cliente", "ubicacion", "zona_horaria", "autor", "puesto", "horario") if proyecto.get(k)})
    for k in ("autor", "puesto"):
        if proyecto.get(k) and (not cfg.get(k) or datos.get(k)):
            cfg[k] = proyecto[k]
    escribir_json(REPORTES / "config.json", cfg)
    actualizar_indice()

    print(json.dumps({"dia": dia_n, "fecha": datos["fecha"], "docx": str(docx), "pdf": str(pdf),
                      "pdf_kb": round(pdf.stat().st_size / 1024)}, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    e = sp.add_parser("estado"); e.add_argument("--proyecto"); e.set_defaults(fn=cmd_estado)
    f = sp.add_parser("fotos"); f.add_argument("rutas", nargs="+"); f.set_defaults(fn=cmd_fotos)
    g = sp.add_parser("generar"); g.add_argument("datos"); g.add_argument("--forzar", action="store_true")
    g.set_defaults(fn=cmd_generar)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
