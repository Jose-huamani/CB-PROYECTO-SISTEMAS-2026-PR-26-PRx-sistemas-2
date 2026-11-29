from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "Documento_Requisitos_Mantenimiento_PRX.docx"

BLACK = RGBColor(0, 0, 0)
WHITE = "FFFFFF"
LIGHT_GRAY = "F2F2F2"
MID_GRAY = "D9D9D9"
DARK_GRAY = "BFBFBF"


def set_font(run, name="Aptos", size=None, bold=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run.font.color.rgb = BLACK
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def set_cell_fill(cell, color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = tc_pr.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        tc_pr.append(shading)
    shading.set(qn("w:fill"), color)


def set_cell_margins(cell, top=105, start=110, bottom=105, end=110):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = borders.find(qn(f"w:{edge}"))
        if tag is None:
            tag = OxmlElement(f"w:{edge}")
            borders.append(tag)
        tag.set(qn("w:val"), "single")
        tag.set(qn("w:sz"), "6")
        tag.set(qn("w:color"), MID_GRAY)


def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    marker = OxmlElement("w:tblHeader")
    marker.set(qn("w:val"), "true")
    tr_pr.append(marker)


def prevent_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def keep_with_next(paragraph):
    paragraph._p.get_or_add_pPr().append(OxmlElement("w:keepNext"))


def add_heading(doc, text, level=1):
    paragraph = doc.add_heading(text, level=level)
    keep_with_next(paragraph)
    return paragraph


def add_bullet(doc, text, level=0):
    style = "List Bullet" if level == 0 else "List Bullet 2"
    paragraph = doc.add_paragraph(style=style)
    paragraph.add_run(text)
    return paragraph


def add_number(doc, text):
    paragraph = doc.add_paragraph(style="List Number")
    paragraph.add_run(text)
    return paragraph


def add_labeled_paragraph(doc, label, text):
    paragraph = doc.add_paragraph()
    lead = paragraph.add_run(label)
    lead.bold = True
    paragraph.add_run(text)
    return paragraph


def add_table(doc, headers, rows, widths=None, font_size=9.2, alignments=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)

    header_row = table.rows[0]
    repeat_header(header_row)
    prevent_split(header_row)
    for index, header in enumerate(headers):
        cell = header_row.cells[index]
        set_cell_fill(cell, DARK_GRAY)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(str(header))
        set_font(run, size=font_size, bold=True)
        if widths:
            cell.width = Inches(widths[index])

    for row_index, values in enumerate(rows):
        row = table.add_row()
        prevent_split(row)
        for column_index, value in enumerate(values):
            cell = row.cells[column_index]
            if row_index % 2 == 1:
                set_cell_fill(cell, LIGHT_GRAY)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            paragraph = cell.paragraphs[0]
            if alignments and column_index < len(alignments):
                paragraph.alignment = alignments[column_index]
            else:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = paragraph.add_run(str(value))
            set_font(run, size=font_size)
            if widths:
                cell.width = Inches(widths[column_index])
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(0)
    return table


def add_requirement(doc, code, name, description, priority, acceptance):
    heading = doc.add_paragraph()
    keep_with_next(heading)
    heading.paragraph_format.space_before = Pt(8)
    heading.paragraph_format.space_after = Pt(3)
    run = heading.add_run(f"{code}  {name}")
    set_font(run, "Aptos Display", 12, True)

    description_paragraph = add_labeled_paragraph(doc, "Descripción  ", description)
    priority_paragraph = add_labeled_paragraph(doc, "Prioridad  ", priority)
    keep_with_next(description_paragraph)
    keep_with_next(priority_paragraph)
    add_labeled_paragraph(doc, "Criterio de aceptación  ", acceptance)


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(0.72)
section.bottom_margin = Inches(0.72)
section.left_margin = Inches(0.82)
section.right_margin = Inches(0.82)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Aptos"
normal._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Aptos")
normal._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Aptos")
normal.font.size = Pt(10.2)
normal.font.color.rgb = BLACK
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.05

for style_name, size in (("Title", 27), ("Heading 1", 18), ("Heading 2", 13.5), ("Heading 3", 11.5)):
    style = styles[style_name]
    style.font.name = "Aptos Display"
    style._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Aptos Display")
    style._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Aptos Display")
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = BLACK
    style.paragraph_format.space_before = Pt(12 if style_name != "Title" else 0)
    style.paragraph_format.space_after = Pt(7)

title_pr = styles["Title"].element.get_or_add_pPr()
border = title_pr.find(qn("w:pBdr"))
if border is not None:
    title_pr.remove(border)

for style_name in ("List Bullet", "List Bullet 2", "List Number"):
    styles[style_name].font.name = "Aptos"
    styles[style_name].font.color.rgb = BLACK
    styles[style_name].font.size = Pt(10.2)

header = section.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = header.add_run("PRX  Documento de requisitos")
set_font(run, size=8)

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = footer.add_run("Página ")
set_font(run, size=8)
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
footer._p.append(field)

# Portada
cover_spacer = doc.add_paragraph()
cover_spacer.paragraph_format.space_before = Pt(46)
project = doc.add_paragraph()
project_run = project.add_run("PROYECTO PRX")
set_font(project_run, size=12, bold=True)

title = doc.add_paragraph(style="Title")
title.add_run("Documento de requisitos del mantenimiento del sistema PRX")

subtitle = doc.add_paragraph()
subtitle_run = subtitle.add_run("Módulos de autenticación  bitácora  notas y edición de imágenes")
set_font(subtitle_run, "Aptos Display", 16, True)

doc.add_paragraph(
    "Este documento formaliza los requisitos solicitados para el mantenimiento del sistema PRX. "
    "El cambio principal consiste en mantener temporalmente fuera del flujo obligatorio la verificación "
    "por código, debido a que no se dispone de una base de datos alojada ni de una infraestructura estable "
    "para completar ese proceso. También se amplían Bitácora y Notas con tareas, enlaces URL e imágenes. "
    "Al seleccionar una imagen de una nota, el sistema debe abrir una pantalla de herramientas para editarla."
)

add_table(
    doc,
    ["Dato", "Valor"],
    [
        ["Documento", "Especificación de requisitos de mantenimiento"],
        ["Sistema", "PRX"],
        ["Versión", "1.0"],
        ["Fecha", "16 de octubre de 2026"],
        ["Elaborado para", "Grupo de estudiantes revisores"],
        ["Elaborado por", "Equipo de desarrollo PRX"],
        ["Estado", "Requisitos consolidados para revisión"],
    ],
    [1.7, 5.35],
    9.5,
)

add_heading(doc, "Resumen de cambios solicitados", 2)
add_bullet(doc, "Retirar temporalmente la verificación por código como paso obligatorio de registro o acceso.")
add_bullet(doc, "Agregar tareas y enlaces URL a las bitácoras.")
add_bullet(doc, "Agregar tareas, enlaces URL e imágenes a las notas.")
add_bullet(doc, "Abrir un editor al hacer clic en una imagen y permitir recortar, añadir texto y aplicar otras herramientas de edición.")

doc.add_page_break()

add_heading(doc, "1 Propósito", 1)
doc.add_paragraph(
    "El propósito es establecer una base verificable para revisar el mantenimiento del sistema. Cada requisito "
    "describe el comportamiento esperado y un criterio de aceptación que permite comprobarlo durante la defensa "
    "o las pruebas del proyecto."
)

add_heading(doc, "2 Alcance", 1)
doc.add_paragraph(
    "El mantenimiento comprende cuatro áreas. La primera ajusta el flujo de autenticación para que la verificación "
    "por código no impida usar el sistema mientras falte la infraestructura alojada. La segunda amplía Bitácora con "
    "tareas y enlaces. La tercera amplía Notas con tareas, enlaces e imágenes. La cuarta incorpora una pantalla de "
    "edición de imágenes vinculada a las notas."
)

add_heading(doc, "2 1 Actores", 2)
add_table(
    doc,
    ["Actor", "Responsabilidad o uso"],
    [
        ["Usuario registrado", "Crea y consulta notas y bitácoras dentro de los espacios a los que tiene acceso."],
        ["Propietario o miembro autorizado", "Edita el contenido, las tareas, los enlaces y los archivos permitidos."],
        ["Equipo de desarrollo", "Mantiene la aplicación y restablece la verificación cuando exista infraestructura estable."],
        ["Estudiantes revisores", "Validan cada requisito mediante los criterios y escenarios definidos."],
    ],
    [2.0, 5.05],
)

add_heading(doc, "2 2 Fuera del alcance actual", 2)
add_bullet(doc, "Contratar, desplegar o administrar una base de datos alojada en producción.")
add_bullet(doc, "Configurar un proveedor real de correo o mensajería para códigos de verificación.")
add_bullet(doc, "Sustituir el editor de imágenes por una aplicación profesional de diseño.")
add_bullet(doc, "Eliminar de forma definitiva la verificación por código. La medida es temporal y reversible.")

add_heading(doc, "3 Restricciones y supuestos", 1)
add_table(
    doc,
    ["Código", "Restricción o supuesto", "Efecto"],
    [
        ["RS 01", "No existe una base de datos alojada disponible para el entorno de revisión.", "El sistema debe poder demostrarse con una configuración local o temporal."],
        ["RS 02", "La verificación por código no funciona de manera confiable en el entorno actual.", "No debe bloquear el registro ni el acceso durante esta etapa."],
        ["RS 03", "Los enlaces aceptados deben usar HTTP o HTTPS.", "Se deben rechazar protocolos no permitidos y direcciones inválidas."],
        ["RS 04", "Una nota admite hasta cinco archivos en total.", "El sistema debe impedir superar el límite al crear o actualizar."],
        ["RS 05", "Las imágenes editables son JPEG PNG y WebP.", "Otros adjuntos pueden conservarse, pero no deben abrirse en el editor de imágenes."],
        ["RS 06", "Cada archivo puede tener un tamaño máximo de 50 MB.", "La interfaz y el servidor deben rechazar archivos mayores."],
    ],
    [0.8, 3.0, 3.25],
    8.7,
    [WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
)

add_heading(doc, "4 Requisitos funcionales", 1)

add_heading(doc, "4 1 Autenticación temporal", 2)
add_requirement(
    doc,
    "RF 01",
    "Acceso sin verificación obligatoria por código",
    "El sistema debe omitir temporalmente el segundo paso de verificación por código en el flujo de registro o acceso usado para la demostración. El usuario no debe quedar bloqueado por la ausencia de base de datos alojada o por un servicio de correo no configurado.",
    "Alta",
    "Con la verificación temporalmente desactivada, un usuario con datos válidos completa el flujo previsto sin ingresar un código enviado por correo.",
)
add_requirement(
    doc,
    "RF 02",
    "Reactivación controlada de la verificación",
    "La desactivación debe mantenerse como una decisión temporal. Cuando exista base de datos alojada y un canal de envío configurado, el equipo debe poder restablecer la verificación sin modificar los módulos de notas o bitácora.",
    "Media",
    "La documentación identifica la condición de reactivación y el cambio de autenticación no altera los datos funcionales de otros módulos.",
)

add_heading(doc, "4 2 Bitácora", 2)
add_requirement(
    doc,
    "RF 03",
    "Registro de tareas en bitácora",
    "El usuario autorizado debe poder añadir una o más tareas a una bitácora. Cada tarea debe almacenar un identificador, un título y su estado de cumplimiento.",
    "Alta",
    "Al guardar la bitácora, las tareas aparecen nuevamente al consultar el detalle.",
)
add_requirement(
    doc,
    "RF 04",
    "Cambio de estado de tareas en bitácora",
    "El usuario autorizado debe poder marcar o desmarcar una tarea. El cambio debe persistir aunque se realice desde la vista de detalle.",
    "Alta",
    "Después de cambiar el estado y recargar la vista, la tarea conserva el valor seleccionado.",
)
add_requirement(
    doc,
    "RF 05",
    "Enlaces URL en bitácora",
    "El usuario autorizado debe poder agregar y eliminar enlaces HTTP o HTTPS. Si escribe una dirección válida sin protocolo, el sistema debe normalizarla antes de guardarla.",
    "Alta",
    "Una URL válida queda visible y se abre en una pestaña nueva; una URL inválida produce un mensaje y no se guarda.",
)
add_requirement(
    doc,
    "RF 06",
    "Consulta y edición separadas en bitácora",
    "La bitácora debe presentar una vista de detalle para consulta y un modo de edición explícito para cambiar título, contenido, tareas y enlaces.",
    "Media",
    "El usuario puede consultar sin activar controles de edición y puede entrar y salir del modo de edición sin perder el contenido guardado.",
)

add_heading(doc, "4 3 Notas", 2)
add_requirement(
    doc,
    "RF 07",
    "Tareas en notas",
    "El usuario autorizado debe poder agregar, eliminar, marcar y desmarcar tareas dentro de una nota. Cada tarea debe conservar su título y estado.",
    "Alta",
    "Las tareas permanecen asociadas a la nota después de guardar y volver a abrirla.",
)
add_requirement(
    doc,
    "RF 08",
    "Enlaces URL en notas",
    "El usuario autorizado debe poder agregar y eliminar enlaces web. El sistema debe validar que las direcciones sean HTTP o HTTPS, impedir duplicados equivalentes y limitar su longitud.",
    "Alta",
    "El enlace válido queda guardado y accesible; los enlaces inválidos o duplicados son rechazados.",
)
add_requirement(
    doc,
    "RF 09",
    "Carga de imágenes en notas",
    "El usuario autorizado debe poder adjuntar imágenes JPEG PNG y WebP a una nota, ver una previsualización y retirarlas antes o después de guardar.",
    "Alta",
    "La imagen seleccionada se muestra en la nota y permanece disponible al abrirla nuevamente, respetando los límites de cantidad y tamaño.",
)
add_requirement(
    doc,
    "RF 10",
    "Apertura del editor desde una imagen",
    "Al hacer clic en una imagen editable de la nota, el sistema debe abrir una pantalla de herramientas con la imagen cargada. La pantalla debe permitir volver sin guardar y debe distinguir claramente las acciones de cancelar y guardar.",
    "Alta",
    "Un clic sobre la miniatura abre el editor correspondiente; cancelar conserva la imagen original y guardar devuelve la versión editada a la nota.",
)

add_heading(doc, "4 4 Herramientas de edición de imágenes", 2)
add_requirement(
    doc,
    "RF 11",
    "Recorte de imagen",
    "El editor debe mostrar un marco ajustable y aplicar el recorte únicamente cuando el usuario confirme la acción.",
    "Alta",
    "La imagen resultante contiene el área seleccionada y puede guardarse como reemplazo de la imagen de la nota.",
)
add_requirement(
    doc,
    "RF 12",
    "Texto sobre la imagen",
    "El editor debe permitir insertar texto, modificar su contenido, moverlo y ajustar sus propiedades disponibles.",
    "Alta",
    "El texto insertado aparece en la posición elegida y forma parte del archivo exportado.",
)
add_requirement(
    doc,
    "RF 13",
    "Dibujo y marcador",
    "El editor debe ofrecer lápiz y marcador con controles de color y grosor. Los trazos deben poder seleccionarse y moverse después de crearlos.",
    "Media",
    "Los trazos se visualizan sobre la imagen y se incluyen al guardar.",
)
add_requirement(
    doc,
    "RF 14",
    "Formas y rotación",
    "El editor debe permitir insertar rectángulos, círculos y flechas, además de girar la composición en intervalos de noventa grados.",
    "Media",
    "Cada forma puede añadirse y manipularse; la rotación modifica la orientación del resultado guardado.",
)
add_requirement(
    doc,
    "RF 15",
    "Selección eliminación zoom e historial",
    "El editor debe permitir seleccionar, mover, redimensionar y eliminar elementos. También debe incluir zoom entre 25 y 200 por ciento y acciones de deshacer y rehacer.",
    "Media",
    "El usuario puede corregir al menos una acción mediante deshacer, recuperarla con rehacer y cambiar el nivel de zoom sin alterar el archivo final.",
)
add_requirement(
    doc,
    "RF 16",
    "Guardado de la imagen editada",
    "Al guardar, el editor debe generar una imagen PNG y devolverla a la nota como una nueva versión del archivo seleccionado. El cambio definitivo debe persistir al guardar la nota.",
    "Alta",
    "La nota muestra la versión editada, la envía al servidor y conserva esa versión al volver a abrirse.",
)

add_heading(doc, "4 5 Seguridad y permisos", 2)
add_requirement(
    doc,
    "RF 17",
    "Control de permisos",
    "Solo el propietario o un miembro con permisos debe modificar notas y bitácoras. Los archivos de notas deben entregarse mediante una dirección de lectura autorizada y no mediante una ruta pública permanente.",
    "Alta",
    "Un usuario sin permiso recibe una respuesta de acceso denegado y no puede obtener ni modificar el recurso.",
)
add_requirement(
    doc,
    "RF 18",
    "Validación en cliente y servidor",
    "Las tareas, enlaces, textos y archivos deben validarse en la interfaz y nuevamente en el servidor. El servidor no debe confiar solo en los datos enviados por el navegador.",
    "Alta",
    "Una petición alterada con datos inválidos es rechazada aunque evite los controles de la interfaz.",
)

add_heading(doc, "5 Requisitos no funcionales", 1)
add_table(
    doc,
    ["Código", "Categoría", "Requisito", "Criterio verificable"],
    [
        ["RNF 01", "Usabilidad", "Las acciones principales deben tener nombres comprensibles y mensajes de resultado.", "El usuario identifica agregar guardar cancelar editar y volver sin instrucciones externas."],
        ["RNF 02", "Compatibilidad", "La interfaz debe funcionar en navegadores modernos compatibles con Angular.", "Las funciones principales se prueban en una versión vigente de Chrome o Edge."],
        ["RNF 03", "Seguridad", "Las URL deben abrirse con protección contra acceso a la ventana de origen.", "Los enlaces externos usan una pestaña nueva y las opciones noopener y noreferrer."],
        ["RNF 04", "Integridad", "Los cambios de tareas enlaces e imágenes deben conservarse como una sola actualización coherente.", "Después de guardar no aparecen listas parciales ni archivos eliminados como activos."],
        ["RNF 05", "Rendimiento", "La interfaz debe informar cuando una carga o guardado está en curso y evitar envíos duplicados.", "Los controles de guardado se bloquean durante la petición y se reactivan al finalizar."],
        ["RNF 06", "Mantenibilidad", "La lógica de interfaz validación almacenamiento y persistencia debe permanecer separada.", "Los cambios de almacenamiento no requieren reescribir los componentes de pantalla."],
        ["RNF 07", "Accesibilidad", "Los botones del editor deben tener texto o nombre accesible y permitir reconocer su función.", "Los controles con solo icono exponen una etiqueta para tecnologías de asistencia."],
        ["RNF 08", "Recuperación", "Cancelar una edición no debe sobrescribir la imagen original.", "La imagen original continúa disponible cuando se cierra el editor sin guardar."],
    ],
    [0.8, 1.1, 3.2, 2.0],
    8.2,
    [WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
)

add_heading(doc, "6 Reglas de negocio", 1)
rules = [
    "RB 01  La desactivación de la verificación por código es temporal y solo responde a la falta de infraestructura estable.",
    "RB 02  Una tarea debe tener identificador título no vacío y estado booleano.",
    "RB 03  Una nota puede almacenar como máximo cien tareas y cincuenta enlaces.",
    "RB 04  Una URL debe tener como máximo 2048 caracteres y usar HTTP o HTTPS.",
    "RB 05  Una nota no puede superar cinco archivos entre los conservados y los nuevos.",
    "RB 06  Los archivos mayores de 50 MB deben rechazarse.",
    "RB 07  Solo JPEG PNG y WebP se abren en el editor de imágenes.",
    "RB 08  Guardar una edición de imagen produce un archivo PNG y reemplaza la versión seleccionada dentro de la actualización de la nota.",
    "RB 09  Eliminar un archivo de una nota debe retirarlo de la lista activa y del almacenamiento correspondiente.",
    "RB 10  El sistema debe conservar la autoría y comprobar el acceso antes de leer o modificar datos.",
]
for rule in rules:
    add_bullet(doc, rule)

add_heading(doc, "7 Escenarios de aceptación", 1)
scenarios = [
    ["EA 01", "Flujo sin código", "La verificación está desactivada temporalmente", "El usuario completa el registro o acceso válido", "El sistema no solicita un código ni bloquea el avance por correo o base de datos alojada"],
    ["EA 02", "Tarea de bitácora", "Existe una bitácora editable", "El usuario agrega una tarea y guarda", "La tarea aparece al recargar con estado pendiente"],
    ["EA 03", "URL de bitácora", "Existe una bitácora editable", "El usuario ingresa example.com", "El sistema normaliza y guarda una URL HTTPS utilizable"],
    ["EA 04", "Tareas de nota", "Existe una nota editable", "El usuario agrega y completa una tarea", "El estado permanece después de volver a abrir la nota"],
    ["EA 05", "Imagen de nota", "La nota tiene capacidad disponible", "El usuario adjunta una imagen compatible", "La interfaz muestra la miniatura y el servidor conserva el archivo al guardar"],
    ["EA 06", "Abrir editor", "La nota muestra una imagen editable", "El usuario hace clic en la imagen", "Se abre la pantalla de herramientas con esa imagen cargada"],
    ["EA 07", "Recortar y guardar", "El editor está abierto", "El usuario define un recorte y guarda", "La nota recibe una versión PNG con el área seleccionada"],
    ["EA 08", "Añadir texto", "El editor está abierto", "El usuario inserta y posiciona texto", "El texto forma parte de la imagen guardada"],
    ["EA 09", "Cancelar edición", "El editor contiene cambios sin guardar", "El usuario vuelve o cancela", "La imagen original no se reemplaza"],
    ["EA 10", "Acceso no autorizado", "El usuario no tiene permiso sobre el recurso", "Intenta editar una nota o bitácora", "El servidor rechaza la operación sin modificar datos"],
]
add_table(
    doc,
    ["Código", "Escenario", "Dado", "Cuando", "Entonces"],
    scenarios,
    [0.7, 1.25, 1.65, 1.65, 2.05],
    7.8,
    [WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
)

add_heading(doc, "8 Matriz de trazabilidad", 1)
add_table(
    doc,
    ["Necesidad solicitada", "Requisitos relacionados", "Evidencia esperada"],
    [
        ["Quitar por el momento la verificación de dos pasos", "RF 01 RF 02", "Demostración del flujo sin código y condición documentada para reactivarlo"],
        ["Agregar tareas y URL en bitácora", "RF 03 RF 04 RF 05 RF 06", "Creación edición consulta apertura de enlaces y persistencia del estado"],
        ["Agregar tareas y URL en notas", "RF 07 RF 08", "Listas guardadas y validadas en una nota"],
        ["Agregar imágenes en notas", "RF 09 RF 17 RF 18", "Carga previsualización lectura autorizada y validación"],
        ["Abrir herramientas al hacer clic en una imagen", "RF 10", "Navegación directa desde la miniatura al editor"],
        ["Recortar añadir texto y otras herramientas", "RF 11 RF 12 RF 13 RF 14 RF 15 RF 16", "Edición visible y archivo PNG guardado en la nota"],
    ],
    [2.3, 1.65, 3.1],
    8.5,
)

add_heading(doc, "9 Condiciones para cerrar el mantenimiento", 1)
for item in [
    "Todos los requisitos de prioridad alta cumplen su criterio de aceptación.",
    "Las pruebas principales de Notas y Bitácora terminan sin errores que bloqueen el uso.",
    "El flujo de demostración no depende de una base de datos alojada ni de un correo de verificación operativo.",
    "Las imágenes pueden abrirse editarse cancelarse y guardarse sin perder el archivo original por accidente.",
    "Los permisos y las validaciones del servidor impiden modificaciones no autorizadas o datos inválidos.",
    "La limitación temporal de autenticación queda registrada para su revisión antes de un despliegue real.",
]:
    add_number(doc, item)

add_heading(doc, "10 Trabajo posterior", 1)
doc.add_paragraph(
    "Antes de publicar el sistema en un entorno real, el equipo debe disponer de una base de datos alojada, "
    "configurar un servicio de correo o mensajería, proteger los secretos de despliegue y reactivar la verificación "
    "por código. Después debe ejecutar pruebas de registro, reenvío, caducidad y uso único del código. Esta etapa "
    "posterior no modifica los requisitos funcionales de tareas, enlaces o edición de imágenes."
)

# Force black text for every run, including inherited table and footer content.
for paragraph in doc.paragraphs:
    for run in paragraph.runs:
        run.font.color.rgb = BLACK
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.color.rgb = BLACK
for current_section in doc.sections:
    for container in (current_section.header, current_section.footer):
        for paragraph in container.paragraphs:
            for run in paragraph.runs:
                run.font.color.rgb = BLACK

doc.core_properties.title = "Documento de requisitos del mantenimiento del sistema PRX"
doc.core_properties.subject = "Requisitos de autenticación bitácora notas e imágenes"
doc.core_properties.author = "Equipo de desarrollo PRX"
doc.core_properties.keywords = "PRX requisitos mantenimiento notas bitácora imágenes"
doc.save(OUTPUT)
print(OUTPUT)
