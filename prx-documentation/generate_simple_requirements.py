from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUTPUT = Path(__file__).resolve().parent / "Requisitos_Sistema_Mantenimiento_PRX.docx"
BLACK = RGBColor(0, 0, 0)


def apply_font(run, name="Aptos", size=None, bold=None):
    run.font.name = name
    fonts = run._element.get_or_add_rPr().rFonts
    fonts.set(qn("w:ascii"), name)
    fonts.set(qn("w:hAnsi"), name)
    run.font.color.rgb = BLACK
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def keep_with_next(paragraph):
    paragraph._p.get_or_add_pPr().append(OxmlElement("w:keepNext"))


def add_section(doc, title, requirements):
    heading = doc.add_heading(title, level=1)
    keep_with_next(heading)
    for code, text in requirements:
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.left_indent = Inches(0.28)
        paragraph.paragraph_format.first_line_indent = Inches(-0.28)
        paragraph.paragraph_format.space_after = Pt(7)
        code_run = paragraph.add_run(f"{code}  ")
        apply_font(code_run, bold=True)
        text_run = paragraph.add_run(text)
        apply_font(text_run)


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(0.75)
section.bottom_margin = Inches(0.75)
section.left_margin = Inches(0.85)
section.right_margin = Inches(0.85)

normal = doc.styles["Normal"]
normal.font.name = "Aptos"
normal._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Aptos")
normal._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Aptos")
normal.font.size = Pt(11)
normal.font.color.rgb = BLACK
normal.paragraph_format.line_spacing = 1.08

title_style = doc.styles["Title"]
title_style.font.name = "Aptos Display"
title_style._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Aptos Display")
title_style._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Aptos Display")
title_style.font.size = Pt(23)
title_style.font.bold = True
title_style.font.color.rgb = BLACK
title_style.paragraph_format.space_after = Pt(16)
title_border = title_style.element.get_or_add_pPr().find(qn("w:pBdr"))
if title_border is not None:
    title_style.element.get_or_add_pPr().remove(title_border)

heading_style = doc.styles["Heading 1"]
heading_style.font.name = "Aptos Display"
heading_style._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Aptos Display")
heading_style._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Aptos Display")
heading_style.font.size = Pt(15)
heading_style.font.bold = True
heading_style.font.color.rgb = BLACK
heading_style.paragraph_format.space_before = Pt(11)
heading_style.paragraph_format.space_after = Pt(7)

title = doc.add_paragraph(style="Title")
title.alignment = WD_ALIGN_PARAGRAPH.LEFT
title.add_run("Requisitos del sistema de mantenimiento PRX")

add_section(
    doc,
    "Autenticación",
    [
        ("RF 01", "El sistema debe desactivar temporalmente la verificación de dos pasos mientras no exista una base de datos alojada y el proceso de verificación no funcione correctamente."),
        ("RF 02", "El usuario debe poder completar el registro o acceso sin ingresar un código de verificación durante esta etapa."),
        ("RF 03", "La verificación de dos pasos debe poder reactivarse cuando exista una base de datos alojada y un servicio de correo configurado."),
    ],
)

add_section(
    doc,
    "Bitácora",
    [
        ("RF 04", "El usuario debe poder agregar tareas a una bitácora."),
        ("RF 05", "El usuario debe poder eliminar tareas de una bitácora."),
        ("RF 06", "El usuario debe poder marcar y desmarcar las tareas como completadas."),
        ("RF 07", "El estado de las tareas debe conservarse después de guardar la bitácora."),
        ("RF 08", "El usuario debe poder agregar y eliminar enlaces URL en una bitácora."),
        ("RF 09", "Los enlaces de la bitácora deben aceptar únicamente direcciones HTTP o HTTPS válidas."),
    ],
)

add_section(
    doc,
    "Notas",
    [
        ("RF 10", "El usuario debe poder agregar, eliminar, marcar y desmarcar tareas en una nota."),
        ("RF 11", "El usuario debe poder agregar y eliminar enlaces URL en una nota."),
        ("RF 12", "Los enlaces de la nota deben aceptar únicamente direcciones HTTP o HTTPS válidas."),
        ("RF 13", "El usuario debe poder adjuntar imágenes JPEG, PNG y WebP a una nota."),
        ("RF 14", "La nota debe mostrar una previsualización de las imágenes adjuntas."),
        ("RF 15", "Una nota debe admitir como máximo cinco archivos."),
        ("RF 16", "Cada archivo adjunto debe tener un tamaño máximo de 50 MB."),
        ("RF 17", "El usuario debe poder eliminar una imagen adjunta antes o después de guardar la nota."),
    ],
)

add_section(
    doc,
    "Editor de imágenes",
    [
        ("RF 18", "Al hacer clic en una imagen de una nota, el sistema debe abrir una pantalla con herramientas de edición."),
        ("RF 19", "El editor debe permitir recortar la imagen."),
        ("RF 20", "El editor debe permitir añadir y editar texto sobre la imagen."),
        ("RF 21", "El editor debe permitir dibujar con lápiz y marcador."),
        ("RF 22", "El editor debe permitir cambiar el color y el grosor de los trazos."),
        ("RF 23", "El editor debe permitir agregar rectángulos, círculos y flechas."),
        ("RF 24", "El editor debe permitir rotar la imagen."),
        ("RF 25", "El editor debe permitir seleccionar, mover, redimensionar y eliminar elementos."),
        ("RF 26", "El editor debe permitir acercar y alejar la imagen."),
        ("RF 27", "El editor debe permitir deshacer y rehacer cambios."),
        ("RF 28", "Al guardar la edición, el sistema debe generar una imagen PNG y reemplazar la imagen seleccionada en la nota."),
        ("RF 29", "Al cancelar la edición, el sistema debe conservar la imagen original sin modificaciones."),
    ],
)

add_section(
    doc,
    "Seguridad y validación",
    [
        ("RF 30", "Solo los usuarios autorizados deben poder modificar notas y bitácoras."),
        ("RF 31", "El sistema debe validar tareas, enlaces, textos e imágenes tanto en la interfaz como en el servidor."),
        ("RF 32", "El sistema debe impedir el guardado de enlaces, archivos o datos que no cumplan los límites definidos."),
    ],
)

for paragraph in doc.paragraphs:
    for run in paragraph.runs:
        run.font.color.rgb = BLACK

doc.core_properties.title = "Requisitos del sistema de mantenimiento PRX"
doc.core_properties.author = ""
doc.core_properties.subject = ""
doc.core_properties.keywords = ""
doc.save(OUTPUT)
print(OUTPUT)
