from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

OUTPUT = r"C:\Users\guara\Downloads\PR-26-PRx-main-main (2)\PR-26-PRx-main-main\prx-documentation\Informe_Sprint_1_Modulo_Notas_SOLID_Patrones.docx"

doc = Document()
section = doc.sections[0]
section.top_margin = Cm(2.1)
section.bottom_margin = Cm(2.0)
section.left_margin = Cm(2.3)
section.right_margin = Cm(2.3)

styles = doc.styles
styles['Normal'].font.name = 'Aptos'
styles['Normal']._element.rPr.rFonts.set(qn('w:ascii'), 'Aptos')
styles['Normal']._element.rPr.rFonts.set(qn('w:hAnsi'), 'Aptos')
styles['Normal'].font.size = Pt(10.5)
styles['Normal'].paragraph_format.space_after = Pt(6)
styles['Normal'].paragraph_format.line_spacing = 1.12

for style_name, size in [('Title', 25), ('Heading 1', 17), ('Heading 2', 13), ('Heading 3', 11.5)]:
    style = styles[style_name]
    style.font.name = 'Aptos Display'
    style._element.rPr.rFonts.set(qn('w:ascii'), 'Aptos Display')
    style._element.rPr.rFonts.set(qn('w:hAnsi'), 'Aptos Display')
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.font.bold = True
    style.paragraph_format.keep_with_next = True
    style.paragraph_format.space_before = Pt(10)
    style.paragraph_format.space_after = Pt(5)

styles['Title'].paragraph_format.space_after = Pt(18)
title_ppr = styles['Title']._element.get_or_add_pPr()
title_border = title_ppr.find(qn('w:pBdr'))
if title_border is not None:
    title_ppr.remove(title_border)

def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tc_pr.append(shd)
    shd.set(qn('w:fill'), fill)

def set_cell_margins(cell, top=100, start=120, bottom=100, end=120):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in('w:tcMar')
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar')
        tcPr.append(tcMar)
    for m, value in [('top', top), ('start', start), ('bottom', bottom), ('end', end)]:
        node = tcMar.find(qn(f'w:{m}'))
        if node is None:
            node = OxmlElement(f'w:{m}')
            tcMar.append(node)
        node.set(qn('w:w'), str(value))
        node.set(qn('w:type'), 'dxa')

def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement('w:tblHeader')
    tbl_header.set(qn('w:val'), 'true')
    tr_pr.append(tbl_header)

def table(headers, rows, widths=None):
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = 'Table Grid'
    hdr = tbl.rows[0]
    set_repeat_table_header(hdr)
    for i, value in enumerate(headers):
        cell = hdr.cells[i]
        set_cell_shading(cell, '1F4E78')
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(value)
        run.bold = True
        run.font.color.rgb = RGBColor(255, 255, 255)
        run.font.size = Pt(9)
    for row_index, values in enumerate(rows):
        cells = tbl.add_row().cells
        for i, value in enumerate(values):
            cell = cells[i]
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if row_index % 2:
                set_cell_shading(cell, 'EAF2F8')
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(str(value))
            run.font.size = Pt(8.6)
    if widths:
        for row in tbl.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Cm(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return tbl

def code_block(code):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.45)
    p.paragraph_format.right_indent = Cm(0.25)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_together = True
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), 'F2F2F2')
    pPr.append(shd)
    run = p.add_run(code)
    run.font.name = 'Consolas'
    run._element.rPr.rFonts.set(qn('w:ascii'), 'Consolas')
    run._element.rPr.rFonts.set(qn('w:hAnsi'), 'Consolas')
    run.font.size = Pt(8)

def bullet(text, level=0):
    p = doc.add_paragraph(style='List Bullet' if level == 0 else 'List Bullet 2')
    p.paragraph_format.space_after = Pt(3)
    p.add_run(text)
    return p

def numbered(text):
    p = doc.add_paragraph(style='List Number')
    p.paragraph_format.space_after = Pt(3)
    p.add_run(text)
    return p

def manual_numbered(number, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.first_line_indent = Cm(-0.7)
    p.paragraph_format.space_after = Pt(3)
    p.add_run(f'{number}.').bold = True
    p.add_run('  ' + text)
    return p

def path_line(label, path):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(label + ': ')
    r.bold = True
    r2 = p.add_run(path)
    r2.font.name = 'Consolas'
    r2._element.rPr.rFonts.set(qn('w:ascii'), 'Consolas')
    r2._element.rPr.rFonts.set(qn('w:hAnsi'), 'Consolas')
    r2.font.size = Pt(9)

# Portada
p = doc.add_paragraph(style='Title')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('Informe del Sprint 1 del módulo de Notas')
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Aplicación de SOLID y patrones de diseño')
r.bold = True
r.font.size = Pt(15)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(18)
p.add_run('Proyecto PRX Plataforma de Gestión de Repositorios').font.size = Pt(12)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('Sprint 1  Módulo de Notas').font.size = Pt(11)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(28)
p.add_run('Documento técnico elaborado a partir de la implementación del repositorio').italic = True
doc.add_page_break()

doc.add_heading('Rutas rápidas para encontrar el trabajo', level=1)
doc.add_paragraph(
    'Estas son las carpetas que utilizo para ubicar rápidamente la implementación. '
    'La raíz del proyecto es PR-26-PRx-main-main. Desde esa raíz, las rutas principales son las siguientes.'
)
table(
    ['Área', 'Ruta principal', 'Qué se encuentra'],
    [
        ['Backend de Notas', 'prx-backend/src/modules/notes/', 'Reglas de negocio, casos de uso, DTO, controladores, entidades y persistencia.'],
        ['Frontend de Notas', 'prx-frontend/src/app/features/notes/', 'Pantallas, formularios, fachada, estado, contratos y consumo de API.'],
        ['Modelo de base de datos', 'prx-backend/prisma/schema.prisma', 'Modelos Note y NoteFile, relaciones y auditoría.'],
        ['Migraciones', 'prx-backend/prisma/migrations/', 'Cambios para tareas y enlaces asociados a las notas.'],
        ['Rutas de navegación', 'prx-frontend/src/app/features/notes/presentation/notes.routes.ts', 'Listado, creación y detalle para repositorios normales e íntimos.'],
        ['Documentación del proyecto', 'prx-documentation/', 'Informes, guías y evidencias técnicas del Sprint.'],
    ],
    [3.0, 7.2, 7.0],
)

doc.add_heading('Archivos clave por responsabilidad', level=2)
for label, path in [
    ('Creación', 'prx-backend/src/modules/notes/application/commands/create-note/create-note.handler.ts'),
    ('Edición', 'prx-backend/src/modules/notes/application/commands/update-note/update-note.handler.ts'),
    ('Eliminación', 'prx-backend/src/modules/notes/application/commands/delete-note/delete-note.handler.ts'),
    ('Contrato de persistencia', 'prx-backend/src/modules/notes/domain/repositories/note.repository.ts'),
    ('Persistencia Prisma', 'prx-backend/src/modules/notes/infrastructure/persistence/prisma-note.repository.ts'),
    ('API REST', 'prx-backend/src/modules/notes/presentation/controllers/notes.controller.ts'),
    ('Listado de notas', 'prx-frontend/src/app/features/notes/presentation/pages/notes-page/'),
    ('Creación de notas', 'prx-frontend/src/app/features/notes/presentation/pages/create-note-page/'),
    ('Detalle y edición', 'prx-frontend/src/app/features/notes/presentation/pages/note-detail-page/'),
    ('Coordinación frontend', 'prx-frontend/src/app/features/notes/application/facades/note.facade.ts'),
]:
    path_line(label, path)

doc.add_heading('Resumen del trabajo realizado', level=1)
doc.add_paragraph(
    'Durante el Sprint 1 implementé el módulo de Notas como una funcionalidad completa de frontend y backend. '
    'El resultado permite crear, consultar, editar y eliminar notas asociadas a un repositorio, respetando permisos '
    'de propietario, creador y miembros autorizados. También incorporé tareas, enlaces, archivos e imágenes, '
    'paginación, descarga segura, validaciones y confirmaciones antes de acciones que pueden eliminar información.'
)
table(
    ['Funcionalidad', 'Resultado implementado', 'Evidencia principal'],
    [
        ['Crear nota', 'Título, contenido, enlaces y hasta cinco archivos o imágenes.', 'CreateNoteHandler y CreateNotePageComponent'],
        ['Listar notas', 'Listado paginado por repositorio con vista previa y autor.', 'GetNotesHandler y NotesPageComponent'],
        ['Ver detalle', 'Contenido completo, tareas, enlaces y adjuntos.', 'GetNoteByIdHandler y NoteDetailPageComponent'],
        ['Editar nota', 'Actualización de campos, tareas, enlaces y archivos conservados o nuevos.', 'UpdateNoteHandler y NoteDetailPageComponent'],
        ['Eliminar nota', 'Eliminación lógica con control de permisos y confirmación visual.', 'DeleteNoteHandler y AppConfirmService'],
        ['Validar título', 'No permite dos notas activas con el mismo título en un repositorio.', 'findActiveByRepositoryIdAndTitle'],
        ['Validar campos', 'Obligatorios, longitudes, URL, cantidad y tamaño de archivos.', 'DTO, pipes y validaciones Angular'],
        ['Gestionar imágenes', 'Carga, vista previa y edición antes de guardar.', 'NoteImageEditorComponent'],
    ],
    [3.0, 7.0, 7.2],
)

doc.add_heading('Arquitectura del módulo', level=1)
doc.add_paragraph(
    'Organicé Notas con una arquitectura por capas. La presentación recibe la solicitud; la aplicación ejecuta '
    'el caso de uso; el dominio define las entidades y contratos; y la infraestructura implementa el acceso a '
    'Prisma y al almacenamiento. Esta separación reduce el acoplamiento y facilita cambiar una tecnología sin '
    'reescribir la regla de negocio.'
)
table(
    ['Capa', 'Backend', 'Frontend'],
    [
        ['Presentación', 'Controller, pipes y endpoints HTTP.', 'Pages, componentes HTML y rutas.'],
        ['Aplicación', 'Commands, queries, handlers, DTO y mappers.', 'Facade y formularios.'],
        ['Dominio', 'NoteEntity, NoteFileEntity y contratos Repository.', 'Models, requests y contratos API.'],
        ['Infraestructura', 'Repositorios Prisma y almacenamiento Tigris.', 'NoteApi, configuración de endpoints y NoteStore.'],
    ],
    [3.0, 7.0, 7.0],
)

doc.add_heading('Flujo de una operación de Notas', level=2)
table(
    ['Paso', 'Descripción'],
    [
        ['1', 'La pantalla captura y valida los datos ingresados por el usuario.'],
        ['2', 'NoteFacade coordina el estado de carga y delega la operación a NoteApi.'],
        ['3', 'NoteApi construye la solicitud multipart y la envía al endpoint de NestJS.'],
        ['4', 'NotesController crea un Command o Query y lo entrega al bus correspondiente.'],
        ['5', 'El Handler valida permisos y reglas de negocio mediante contratos de repositorio.'],
        ['6', 'PrismaNoteRepository persiste o consulta los datos y un Mapper prepara la respuesta.'],
        ['7', 'La respuesta actualiza NoteStore y la interfaz muestra el resultado o el error.'],
    ],
    [1.5, 15.7],
)

doc.add_heading('Aplicación de los principios SOLID', level=1)
doc.add_paragraph(
    'A continuación explico los principios SOLID que apliqué, dónde se observan y por qué ayudan al módulo. '
    'Las rutas aparecen antes de cada evidencia para que el código pueda localizarse rápidamente.'
)

doc.add_heading('S  Responsabilidad única', level=2)
path_line('Ruta', 'prx-backend/src/modules/notes/application/commands/delete-note/delete-note.handler.ts')
doc.add_paragraph(
    'Apliqué responsabilidad única al separar cada caso de uso en su propio Handler. DeleteNoteHandler se ocupa '
    'de eliminar una nota: obtiene la entidad, valida permisos, ejecuta el borrado lógico y actualiza la fecha del repositorio. '
    'No conoce detalles de SQL ni construye respuestas de interfaz.'
)
code_block("@CommandHandler(DeleteNoteCommand)\nexport class DeleteNoteHandler implements ICommandHandler<DeleteNoteCommand> {\n  async execute(command: DeleteNoteCommand) {\n    const note = await this.noteRepository.findById(command.id);\n    // validación de existencia y permisos\n    await this.noteRepository.softDelete(command.id, command.userId);\n    await this.repositoryRepository.markAsUpdated(note.repositoryId);\n  }\n}")
path_line('Ruta complementaria', 'prx-frontend/src/app/features/notes/infrastructure/store/note.store.ts')
doc.add_paragraph(
    'En el frontend, NoteStore tiene una sola responsabilidad: mantener el estado reactivo de notas, nota seleccionada, '
    'carga, acción y error. La comunicación HTTP queda en NoteApi y la coordinación queda en NoteFacade.'
)

doc.add_heading('O  Abierto y cerrado', level=2)
path_line('Ruta', 'prx-backend/src/modules/notes/notes.module.ts')
doc.add_paragraph(
    'La estructura CQRS permite ampliar el módulo agregando un nuevo Command, Query y Handler sin modificar los casos '
    'de uso ya existentes. Por ejemplo, la descarga de archivos se incorporó mediante GetNoteFileDownloadUrlHandler '
    'y su Query, manteniendo intactos CreateNoteHandler y DeleteNoteHandler. El módulo solo registra el nuevo proveedor.'
)
code_block("providers: [\n  CreateNoteHandler,\n  DeleteNoteHandler,\n  UpdateNoteHandler,\n  GetNotesHandler,\n  GetNoteByIdHandler,\n  GetNoteFileDownloadUrlHandler,\n]")

doc.add_heading('L  Sustitución de Liskov', level=2)
path_line('Ruta', 'prx-backend/src/modules/notes/infrastructure/persistence/prisma-note.repository.ts')
doc.add_paragraph(
    'PrismaNoteRepository implementa el contrato NoteRepository y puede utilizarse donde el sistema espera dicho contrato. '
    'Los Handlers dependen de las operaciones prometidas por NoteRepository, no de métodos exclusivos de Prisma. '
    'Por eso una implementación alternativa, por ejemplo en memoria para pruebas, puede sustituir a Prisma siempre que '
    'respete los mismos resultados y reglas del contrato.'
)
code_block("export class PrismaNoteRepository\n  extends BasePrismaRepository\n  implements NoteRepository {\n  async findById(id: number): Promise<NoteEntity | null> { /* ... */ }\n  async create(entity: NoteEntity): Promise<NoteEntity> { /* ... */ }\n  async softDelete(id: number, updatedBy: number): Promise<void> { /* ... */ }\n}")

doc.add_heading('I  Segregación de interfaces', level=2)
path_line('Rutas', 'prx-backend/src/modules/notes/domain/repositories/note.repository.ts  y  note-file.repository.ts')
doc.add_paragraph(
    'Separé el contrato de notas del contrato de archivos de nota. Así, un caso de uso que solo consulta o elimina una '
    'nota no está obligado a depender de operaciones específicas de archivos. UpdateNoteHandler usa ambos contratos '
    'porque su responsabilidad sí necesita coordinar la nota y sus adjuntos.'
)
code_block("constructor(\n  @Inject(NoteRepository) private readonly noteRepository: NoteRepository,\n  @Inject(NoteFileRepository) private readonly noteFileRepository: NoteFileRepository,\n) {}")

doc.add_heading('D  Inversión de dependencias', level=2)
path_line('Rutas', 'prx-backend/src/modules/notes/domain/repositories/note.repository.ts  y  prx-backend/src/modules/notes/notes.module.ts')
doc.add_paragraph(
    'Los casos de uso dependen de la abstracción NoteRepository. NotesModule decide que la implementación concreta será '
    'PrismaNoteRepository. De esta forma, la lógica de alto nivel no crea ni importa directamente el cliente Prisma.'
)
code_block("{\n  provide: NoteRepository,\n  useClass: PrismaNoteRepository,\n}\n\n@Inject(NoteRepository)\nprivate readonly noteRepository: NoteRepository")

doc.add_heading('Matriz de evidencia SOLID', level=2)
table(
    ['Principio', 'Dónde lo apliqué', 'Beneficio'],
    [
        ['SRP', 'Handlers, Store, API, Mapper y Controller separados.', 'Cada clase cambia por una razón principal.'],
        ['OCP', 'Commands, Queries y Handlers registrables.', 'Puedo agregar casos de uso con cambios localizados.'],
        ['LSP', 'PrismaNoteRepository cumple NoteRepository.', 'La persistencia puede sustituirse por otra implementación compatible.'],
        ['ISP', 'NoteRepository y NoteFileRepository separados.', 'Cada caso de uso depende solo de contratos relacionados con su trabajo.'],
        ['DIP', 'Inyección por token abstracto en NotesModule.', 'La aplicación no queda unida directamente a Prisma.'],
    ],
    [2.2, 8.0, 7.0],
)

doc.add_heading('Patrones de diseño utilizados', level=1)
doc.add_paragraph(
    'No utilicé los patrones solo por nombre. Cada patrón resuelve un problema concreto de organización, comunicación '
    'o mantenimiento. En cada apartado indico la ubicación exacta y el motivo de uso.'
)

doc.add_heading('Patrón CQRS', level=2)
path_line('Ruta', 'prx-backend/src/modules/notes/application/commands/  y  application/queries/')
doc.add_paragraph(
    'Separé las operaciones que cambian estado, como crear, actualizar y eliminar, de las consultas que recuperan notas '
    'o enlaces de descarga. NotesController usa CommandBus para cambios y QueryBus para lecturas. Esto hace explícita '
    'la intención de cada operación y evita controladores con reglas de negocio acumuladas.'
)
code_block("return this.commandBus.execute(\n  new CreateNoteCommand(repositoryId, dto, userId, files),\n);\n\nreturn this.queryBus.execute(\n  new GetNotesQuery(repositoryId, userId, query),\n);")

doc.add_heading('Patrón Repository', level=2)
path_line('Contrato', 'prx-backend/src/modules/notes/domain/repositories/note.repository.ts')
path_line('Implementación', 'prx-backend/src/modules/notes/infrastructure/persistence/prisma-note.repository.ts')
doc.add_paragraph(
    'Encapsulé el acceso a datos detrás de NoteRepository. Los Handlers solicitan operaciones del dominio como findById, '
    'create, update o softDelete, mientras PrismaNoteRepository traduce esas operaciones a consultas Prisma. Esto protege '
    'la aplicación de los detalles de la base de datos.'
)

doc.add_heading('Patrón Facade', level=2)
path_line('Ruta', 'prx-frontend/src/app/features/notes/application/facades/note.facade.ts')
doc.add_paragraph(
    'NoteFacade ofrece a los componentes una entrada simple para listar, crear, consultar, actualizar, eliminar y descargar. '
    'La fachada coordina NoteApi y NoteStore, administra indicadores de carga y evita que las páginas conozcan todos los '
    'detalles de HTTP y estado.'
)
code_block("update(id: number, data: UpdateNoteRequest, files: File[]) {\n  return this.executeWithActionLoading(\n    this.noteApi.update(id, data, files).pipe(\n      tap(response => this.noteStore.setNote(response.data ?? null)),\n    ),\n  );\n}")

doc.add_heading('Patrón Mapper', level=2)
path_line('Ruta', 'prx-backend/src/modules/notes/application/mappers/note-response.mapper.ts')
doc.add_paragraph(
    'NoteResponseMapper transforma NoteEntity en NoteResponseDto. La entidad conserva la forma del dominio y la API '
    'expone una respuesta controlada. También reutilizo mappers de usuario y archivos, evitando conversiones repetidas '
    'en cada Handler.'
)
code_block("static toNoteResponse(note: NoteEntity): NoteResponseDto {\n  return {\n    id: note.id as number,\n    title: note.title,\n    tasks: note.tasks ?? [],\n    links: note.links ?? [],\n    files: NoteFileResponseMapper.toNoteFileResponseList(note.files ?? []),\n  };\n}")

doc.add_heading('Patrón Store reactivo', level=2)
path_line('Ruta', 'prx-frontend/src/app/features/notes/infrastructure/store/note.store.ts')
doc.add_paragraph(
    'Centralicé el estado de Notas mediante signals y computed de Angular. Las páginas consumen valores de solo lectura '
    'y la fachada realiza las actualizaciones. Esto mantiene sincronizada la interfaz y reduce estados duplicados.'
)

doc.add_heading('Inyección de dependencias', level=2)
path_line('Backend', 'prx-backend/src/modules/notes/notes.module.ts')
path_line('Frontend', 'prx-frontend/src/app/features/notes/application/facades/note.facade.ts')
doc.add_paragraph(
    'NestJS resuelve repositorios y Handlers mediante providers; Angular resuelve NoteApi, NoteStore y servicios con inject. '
    'Esto disminuye el acoplamiento, facilita pruebas y concentra la configuración de dependencias.'
)

doc.add_heading('Eliminación lógica', level=2)
path_line('Ruta', 'prx-backend/src/modules/notes/infrastructure/persistence/prisma-note.repository.ts')
doc.add_paragraph(
    'En lugar de borrar físicamente una nota, softDelete cambia status a 0 y conserva la auditoría. Las consultas normales '
    'filtran status igual a 1. Elegí este patrón porque permite trazabilidad y reduce el riesgo de pérdida irreversible.'
)
code_block("async softDelete(id: number, updatedBy: number): Promise<void> {\n  await this.prisma.note.update({\n    where: { id },\n    data: { status: 0, updatedBy },\n  });\n}")

doc.add_heading('Validaciones y seguridad funcional', level=1)
doc.add_paragraph(
    'La validación se realiza en más de una capa. El frontend mejora la experiencia del usuario, pero el backend vuelve '
    'a validar porque es la frontera confiable del sistema.'
)
table(
    ['Regla', 'Frontend', 'Backend'],
    [
        ['Título', 'Obligatorio, sin espacios vacíos y máximo 150.', 'DTO normalizado, máximo 150 y búsqueda de duplicado activo.'],
        ['Contenido', 'Obligatorio, sin espacios vacíos y máximo 65535.', 'DTO obligatorio, normalizado y máximo 65535.'],
        ['Título duplicado', 'Muestra el error devuelto por la API.', 'Valida por repositorio al crear y editar; excluye la nota actual.'],
        ['Enlaces', 'Normaliza protocolo, valida URL, longitud y repetición.', 'JSON válido, máximo 50, URL HTTP o HTTPS y máximo 2048.'],
        ['Tareas', 'Título obligatorio y máximo 200.', 'JSON válido, máximo 100 y título máximo 200.'],
        ['Archivos', 'Máximo cinco y 50 MB por archivo.', 'Interceptor, pipe de carga y comprobación al actualizar.'],
        ['Permisos', 'Oculta o desactiva acciones según usuario.', 'Verifica propietario, creador, miembro o copropietario.'],
    ],
    [3.0, 7.0, 7.2],
)

doc.add_heading('Validación de títulos duplicados', level=2)
path_line('Ruta', 'prx-backend/src/modules/notes/application/commands/create-note/create-note.handler.ts')
doc.add_paragraph(
    'Antes de crear una nota busco otra nota activa del mismo repositorio y con el mismo título normalizado. Si existe, '
    'detengo la operación y devuelvo el mensaje: Ya existe una nota con este título. Cambia el título. En la edición '
    'excluyo el identificador de la nota actual para permitir conservar su propio título.'
)
code_block("const duplicate = await this.noteRepository\n  .findActiveByRepositoryIdAndTitle(repositoryId, title);\n\nif (duplicate) {\n  throw new BadRequestException(\n    'Ya existe una nota con este título. Cambia el título.',\n  );\n}")

doc.add_heading('Confirmaciones de acciones', level=2)
path_line('Servicio', 'prx-frontend/src/app/core/services/confirm-dialog.service.ts')
path_line('Uso', 'prx-frontend/src/app/features/notes/presentation/pages/')
doc.add_paragraph(
    'Agregué confirmaciones antes de eliminar notas, tareas, enlaces, archivos e imágenes. También agregué una pregunta '
    'antes de guardar cambios al editar una nota. El usuario puede cancelar la operación antes de modificar el estado.'
)
code_block("this.confirmService.confirm({\n  header: 'Guardar cambios',\n  message: '¿Deseas guardar los cambios realizados en esta nota?',\n  acceptLabel: 'Guardar',\n  rejectLabel: 'Cancelar',\n  accept: () => this.persist(true),\n});")

doc.add_heading('Endpoints entregados', level=1)
path_line('Ruta', 'prx-backend/src/modules/notes/presentation/controllers/notes.controller.ts')
table(
    ['Método', 'Endpoint', 'Uso'],
    [
        ['GET', '/notes/repository/:repositoryId', 'Lista paginada de notas del repositorio.'],
        ['GET', '/notes/:id', 'Detalle de una nota.'],
        ['POST', '/notes/repository/:repositoryId', 'Crea una nota con adjuntos.'],
        ['PUT', '/notes/:id', 'Actualiza datos, tareas, enlaces y adjuntos.'],
        ['DELETE', '/notes/:id', 'Realiza eliminación lógica autorizada.'],
        ['GET', '/notes/files/:id/download', 'Genera acceso de descarga a un archivo.'],
    ],
    [2.2, 6.5, 8.5],
)

doc.add_heading('Evidencias para la defensa del Sprint', level=1)
doc.add_paragraph('Para demostrar la implementación durante la exposición, seguiría este recorrido:')
defense_table = table(
    ['Paso', 'Demostración'],
    [
        ['1', 'Abrir prx-frontend/src/app/features/notes y mostrar la separación entre application, domain, infrastructure y presentation.'],
        ['2', 'Crear una nota con título, contenido, enlace e imagen para demostrar el flujo completo.'],
        ['3', 'Intentar crear otra nota con el mismo título y mostrar el mensaje que solicita cambiarlo.'],
        ['4', 'Abrir el detalle, agregar una tarea y editar un enlace o archivo.'],
        ['5', 'Pulsar Guardar cambios y mostrar la confirmación antes de persistir.'],
        ['6', 'Pulsar un botón de eliminar y mostrar la confirmación correspondiente.'],
        ['7', 'Abrir NotesController y los Handlers para explicar CQRS y responsabilidad única.'],
        ['8', 'Abrir NoteRepository, PrismaNoteRepository y NotesModule para explicar Repository e inversión de dependencias.'],
        ['9', 'Abrir NoteFacade, NoteApi y NoteStore para explicar la fachada y el estado reactivo del frontend.'],
    ],
    [1.5, 15.7],
)
for row in defense_table.rows[1:]:
    for cell in row.cells:
        set_cell_margins(cell, top=55, start=110, bottom=55, end=110)
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(8.0)

doc.add_heading('Conclusión del Sprint 1', level=1)
doc.add_paragraph(
    'En el Sprint 1 implementé el módulo de Notas de extremo a extremo, con permisos, adjuntos, tareas, enlaces, '
    'validaciones, confirmaciones y auditoría. SOLID se evidencia en la separación de responsabilidades, los contratos '
    'y la inyección de dependencias. CQRS, Repository, Facade, Mapper, Store reactivo y eliminación lógica hacen que '
    'la solución sea comprensible, extensible y mantenible.'
)

# Pie de página con número de página
for sec in doc.sections:
    footer = sec.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run('Sprint 1  Módulo de Notas   ')
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), 'PAGE')
    p._p.append(fld)

# Metadatos
doc.core_properties.title = 'Informe del Sprint 1 del módulo de Notas'
doc.core_properties.subject = 'SOLID y patrones de diseño aplicados al módulo de Notas'
doc.core_properties.author = 'Equipo PRX'

doc.save(OUTPUT)
print(OUTPUT)
