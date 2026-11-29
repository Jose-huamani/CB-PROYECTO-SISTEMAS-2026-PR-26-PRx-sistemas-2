import {
  AfterViewInit,
  Component,
  ElementRef,
  EventEmitter,
  HostListener,
  inject,
  Input,
  OnDestroy,
  Output,
  signal,
  ViewChild,
} from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {
  Canvas,
  Circle,
  FabricImage,
  Group,
  IText,
  Line,
  PencilBrush,
  Rect,
  Triangle,
} from 'fabric';
import { AppConfirmService } from '@core/services/confirm-dialog.service';
import { ImageEditorHistoryService, ImageEditorSnapshot } from './image-editor-history.service';

type EditorMode = 'select' | 'pencil' | 'marker' | 'crop';

@Component({
  selector: 'app-note-image-editor',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './note-image-editor.component.html',
  styleUrl: './note-image-editor.component.scss',
  providers: [ImageEditorHistoryService],
})
export class NoteImageEditorComponent implements AfterViewInit, OnDestroy {
  private readonly history = inject(ImageEditorHistoryService);
  private readonly confirmService = inject(AppConfirmService);

  @Input({ required: true }) file!: File;
  @Output() readonly saved = new EventEmitter<File>();
  @Output() readonly cancelled = new EventEmitter<void>();

  @ViewChild('canvasElement', { static: true })
  private readonly canvasElement!: ElementRef<HTMLCanvasElement>;
  @ViewChild('stageElement', { static: true })
  private readonly stageElement!: ElementRef<HTMLElement>;
  @ViewChild('dialogElement', { static: true })
  private readonly dialogElement!: ElementRef<HTMLElement>;

  protected mode: EditorMode = 'select';
  protected color = '#ef4444';
  protected brushWidth = 5;
  protected readonly loading = signal(true);
  protected readonly saving = signal(false);
  protected readonly error = signal<string | null>(null);
  protected readonly zoom = signal(100);
  protected readonly hasSelection = signal(false);
  protected readonly canUndo = this.history.canUndo;
  protected readonly canRedo = this.history.canRedo;
  protected readonly dirty = this.history.dirty;

  private canvas?: Canvas;
  private cropArea?: Rect;
  private restoringHistory = false;
  private resizeObserver?: ResizeObserver;
  private autoFit = true;

  async ngAfterViewInit(): Promise<void> {
    this.canvas = new Canvas(this.canvasElement.nativeElement, {
      backgroundColor: '#ffffff',
      preserveObjectStacking: true,
      selection: true,
    });

    this.registerHistoryEvents();
    this.resizeObserver = new ResizeObserver(() => {
      if (this.autoFit) this.fitCanvasToStage();
    });
    this.resizeObserver.observe(this.stageElement.nativeElement);
    await this.loadFile(this.file);
    this.dialogElement.nativeElement.focus();
  }

  ngOnDestroy(): void {
    this.resizeObserver?.disconnect();
    this.canvas?.dispose();
  }

  protected setMode(mode: EditorMode): void {
    if (!this.canvas) {
      return;
    }

    if (this.mode === mode && mode !== 'select') {
      mode = 'select';
    }
    this.removeCropArea();
    this.mode = mode;
    this.canvas.isDrawingMode = mode === 'pencil' || mode === 'marker';
    this.canvas.selection = mode === 'select';

    this.canvas.getObjects().forEach((object) => {
      object.selectable = mode === 'select';
      object.evented = mode === 'select';
    });

    if (this.canvas.isDrawingMode) {
      const brush = new PencilBrush(this.canvas);
      brush.color = mode === 'marker' ? 'rgba(250, 204, 21, 0.42)' : this.color;
      brush.width = mode === 'marker' ? Math.max(this.brushWidth * 3, 14) : this.brushWidth;
      this.canvas.freeDrawingBrush = brush;
    }

    if (mode === 'crop') {
      this.addCropArea();
    }

    this.canvas.discardActiveObject();
    this.canvas.requestRenderAll();
  }

  protected updateBrush(): void {
    if (this.mode === 'pencil' || this.mode === 'marker') {
      this.setMode(this.mode);
    }
  }

  protected updateSelectedElement(): void {
    if (!this.canvas) return;
    const selected = this.canvas.getActiveObjects();
    if (!selected.length) return;

    for (const object of selected) {
      this.applyStyle(object);
      object.setCoords();
    }
    this.canvas.requestRenderAll();
    this.history.push(this.createSnapshot());
  }

  protected get toolInstruction(): string {
    const instructions: Record<EditorMode, string> = {
      select: 'Haz clic directamente en un elemento para moverlo, redimensionarlo o eliminarlo.',
      pencil: 'Dibuja un trazo. Al terminar podrás moverlo directamente.',
      marker: 'Resalta una zona. Al terminar podrás mover el marcado directamente.',
      crop: 'Ajusta el marco sobre la imagen y pulsa Aplicar recorte.',
    };
    return instructions[this.mode];
  }

  protected addRectangle(): void {
    if (!this.canvas) {
      return;
    }

    this.setMode('select');
    const rectangle = new Rect({
      left: this.canvas.width / 2 - 80,
      top: this.canvas.height / 2 - 50,
      width: 160,
      height: 100,
      fill: 'transparent',
      stroke: this.color,
      strokeWidth: this.brushWidth,
    });
    this.canvas.add(rectangle);
    this.canvas.setActiveObject(rectangle);
  }

  protected addCircle(): void {
    if (!this.canvas) {
      return;
    }

    this.setMode('select');
    const circle = new Circle({
      left: this.canvas.width / 2 - 60,
      top: this.canvas.height / 2 - 60,
      radius: 60,
      fill: 'transparent',
      stroke: this.color,
      strokeWidth: this.brushWidth,
    });
    this.canvas.add(circle);
    this.canvas.setActiveObject(circle);
  }

  protected addArrow(): void {
    if (!this.canvas) {
      return;
    }

    this.setMode('select');
    const line = new Line([0, 30, 120, 30], {
      stroke: this.color,
      strokeWidth: this.brushWidth,
    });
    const head = new Triangle({
      left: 120,
      top: 30,
      width: 32,
      height: 38,
      fill: this.color,
      angle: 90,
      originX: 'center',
      originY: 'center',
    });
    const arrow = new Group([line, head], {
      left: this.canvas.width / 2 - 60,
      top: this.canvas.height / 2 - 30,
    });
    this.canvas.add(arrow);
    this.canvas.setActiveObject(arrow);
  }

  protected addText(): void {
    if (!this.canvas) {
      return;
    }

    this.setMode('select');
    const text = new IText('Escribe aquí', {
      left: Math.max(20, this.canvas.width / 2 - 90),
      top: Math.max(20, this.canvas.height / 2 - 20),
      fill: this.color,
      fontFamily: 'Arial',
      fontSize: 36,
      fontWeight: '500',
    });
    this.canvas.add(text);
    this.canvas.setActiveObject(text);
    text.enterEditing();
    text.selectAll();
  }

  protected deleteSelection(): void {
    if (!this.canvas) {
      return;
    }

    const selected = this.canvas.getActiveObjects();
    if (selected.length === 0) {
      return;
    }

    this.canvas.discardActiveObject();
    selected.forEach((object) => this.canvas?.remove(object));
    this.canvas.requestRenderAll();
    this.hasSelection.set(false);
  }

  protected async applyCrop(): Promise<void> {
    if (!this.canvas || !this.cropArea) {
      return;
    }

    const bounds = this.cropArea.getBoundingRect();
    const left = Math.max(0, Math.round(bounds.left));
    const top = Math.max(0, Math.round(bounds.top));
    const width = Math.max(1, Math.min(Math.round(bounds.width), this.canvas.width - left));
    const height = Math.max(1, Math.min(Math.round(bounds.height), this.canvas.height - top));
    const dataUrl = this.canvas.toDataURL({
      format: 'png',
      left,
      top,
      width,
      height,
      multiplier: 1,
    });

    this.removeCropArea();
    await this.replaceCanvasWithImage(dataUrl);
    this.mode = 'select';
  }

  protected async rotate(): Promise<void> {
    if (!this.canvas) {
      return;
    }

    this.removeCropArea();
    const source = this.canvas.toDataURL({ format: 'png', multiplier: 1 });
    const image = await this.loadHtmlImage(source);
    const rotatedCanvas = document.createElement('canvas');
    rotatedCanvas.width = image.height;
    rotatedCanvas.height = image.width;

    const context = rotatedCanvas.getContext('2d');
    if (!context) {
      return;
    }

    context.translate(rotatedCanvas.width / 2, rotatedCanvas.height / 2);
    context.rotate(Math.PI / 2);
    context.drawImage(image, -image.width / 2, -image.height / 2);
    await this.replaceCanvasWithImage(rotatedCanvas.toDataURL('image/png'));
    this.mode = 'select';
  }

  protected async undo(): Promise<void> {
    const snapshot = this.history.undo();
    if (snapshot) await this.restoreSnapshot(snapshot);
  }

  protected async redo(): Promise<void> {
    const snapshot = this.history.redo();
    if (snapshot) await this.restoreSnapshot(snapshot);
  }

  protected async resetToOriginal(): Promise<void> {
    const snapshot = this.history.original();
    if (!snapshot) return;
    this.confirmService.confirm({
      header: 'Restablecer imagen',
      message: '¿Deseas eliminar todas las ediciones y volver a la imagen original?',
      acceptLabel: 'Restablecer',
      accept: () => {
        void this.restoreSnapshot(snapshot).then(() => this.history.reset(snapshot));
      },
    });
  }

  protected zoomIn(): void {
    this.setZoom(Math.min(200, this.zoom() + 25));
  }

  protected zoomOut(): void {
    this.setZoom(Math.max(25, this.zoom() - 25));
  }

  protected actualSize(): void {
    this.setZoom(100);
  }

  protected fitToScreen(): void {
    this.autoFit = true;
    this.fitCanvasToStage();
  }

  protected requestClose(): void {
    if (!this.dirty()) {
      this.cancelled.emit();
      return;
    }
    this.confirmService.confirm({
      header: 'Salir del editor',
      message: 'Los cambios realizados en esta imagen se perderán. ¿Deseas salir?',
      acceptLabel: 'Salir sin aplicar',
      rejectLabel: 'Continuar editando',
      acceptButtonStyleClass: 'p-button-danger',
      accept: () => this.cancelled.emit(),
    });
  }

  protected async save(): Promise<void> {
    if (!this.canvas || this.saving()) {
      return;
    }

    this.saving.set(true);
    this.removeCropArea();
    this.canvas.discardActiveObject();
    this.canvas.requestRenderAll();

    try {
      const blob = await this.canvas.toBlob({ format: 'png', multiplier: 1 });
      if (!blob) throw new Error();
      const baseName = this.file.name.replace(/\.[^/.]+$/, '');
      this.history.markApplied();
      this.saved.emit(
        new File([blob], `${baseName}-editada.png`, {
          type: 'image/png',
          lastModified: Date.now(),
        }),
      );
    } catch {
      this.error.set('No se pudo preparar la imagen editada. Inténtalo nuevamente.');
    } finally {
      this.saving.set(false);
    }
  }

  @HostListener('document:keydown', ['$event'])
  protected handleKeyboard(event: KeyboardEvent): void {
    if (event.key === 'Escape') {
      event.preventDefault();
      if (this.mode !== 'select') this.setMode('select');
      else this.requestClose();
      return;
    }
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'z') {
      event.preventDefault();
      void (event.shiftKey ? this.redo() : this.undo());
      return;
    }
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'y') {
      event.preventDefault();
      void this.redo();
      return;
    }
    if (
      (event.key === 'Delete' || event.key === 'Backspace') &&
      this.canvas?.getActiveObjects().length
    ) {
      event.preventDefault();
      this.deleteSelection();
    }
  }

  private async loadFile(file: File): Promise<void> {
    try {
      const dataUrl = await this.readFileAsDataUrl(file);
      const htmlImage = await this.loadHtmlImage(dataUrl);
      const image = new FabricImage(htmlImage);
      const sourceWidth = image.width || 1;
      const sourceHeight = image.height || 1;
      const width = Math.max(1, Math.round(sourceWidth));
      const height = Math.max(1, Math.round(sourceHeight));

      image.set({
        left: 0,
        top: 0,
        scaleX: 1,
        scaleY: 1,
        selectable: true,
        evented: true,
      });

      this.restoringHistory = true;
      this.canvas?.setDimensions({ width, height });
      this.canvas?.clear();
      this.canvas?.set({ backgroundColor: '#ffffff' });
      this.canvas?.add(image);
      this.canvas?.setActiveObject(image);
      this.canvas?.requestRenderAll();
      this.restoringHistory = false;
      this.fitCanvasToStage();
      this.history.reset(this.createSnapshot());
    } catch {
      this.error.set('No pudimos abrir esta imagen. Comprueba que sea JPG, PNG o WEBP.');
    } finally {
      this.loading.set(false);
    }
  }

  private async replaceCanvasWithImage(dataUrl: string): Promise<void> {
    if (!this.canvas) {
      return;
    }

    const htmlImage = await this.loadHtmlImage(dataUrl);
    const image = new FabricImage(htmlImage);
    const width = Math.max(1, Math.round(image.width || 1));
    const height = Math.max(1, Math.round(image.height || 1));

    this.restoringHistory = true;
    this.canvas.clear();
    this.canvas.setDimensions({ width, height });
    this.canvas.set({ backgroundColor: '#ffffff' });
    image.set({ left: 0, top: 0, selectable: true, evented: true });
    this.canvas.add(image);
    this.canvas.setActiveObject(image);
    this.canvas.requestRenderAll();
    this.restoringHistory = false;
    this.fitCanvasToStage();
    this.history.push(this.createSnapshot());
  }

  private addCropArea(): void {
    if (!this.canvas) {
      return;
    }

    const width = this.canvas.width * 0.8;
    const height = this.canvas.height * 0.8;
    this.cropArea = new Rect({
      left: this.canvas.width * 0.1,
      top: this.canvas.height * 0.1,
      width,
      height,
      fill: 'rgba(13, 148, 136, 0.08)',
      stroke: '#0d9488',
      strokeWidth: 2,
      strokeDashArray: [8, 6],
      transparentCorners: false,
      cornerColor: '#0d9488',
      cornerStyle: 'circle',
      excludeFromExport: true,
    });
    this.canvas.add(this.cropArea);
    this.canvas.setActiveObject(this.cropArea);
    this.canvas.requestRenderAll();
  }

  private removeCropArea(): void {
    if (this.canvas && this.cropArea) {
      this.canvas.remove(this.cropArea);
      this.cropArea = undefined;
      this.canvas.requestRenderAll();
    }
  }

  private registerHistoryEvents(): void {
    const save = (): void => {
      if (!this.restoringHistory && !this.cropArea) {
        this.history.push(this.createSnapshot());
      }
    };

    this.canvas?.on('object:added', save);
    this.canvas?.on('object:modified', save);
    this.canvas?.on('object:removed', save);
    this.canvas?.on('path:created', () => {
      save();
      this.setMode('select');
    });
    this.canvas?.on('selection:created', () => this.hasSelection.set(true));
    this.canvas?.on('selection:updated', () => this.hasSelection.set(true));
    this.canvas?.on('selection:cleared', () => this.hasSelection.set(false));
  }

  private createSnapshot(): ImageEditorSnapshot {
    if (!this.canvas) return { json: {}, width: 1, height: 1 };
    return {
      json: this.canvas.toJSON() as Record<string, unknown>,
      width: this.canvas.width,
      height: this.canvas.height,
    };
  }

  private applyStyle(object: unknown): void {
    if (object instanceof FabricImage) return;
    if (object instanceof Group) {
      object.getObjects().forEach((child) => this.applyStyle(child));
      return;
    }
    if (object instanceof IText || object instanceof Triangle) {
      object.set({ fill: this.color });
      return;
    }
    if (object instanceof Rect || object instanceof Circle || object instanceof Line) {
      object.set({ stroke: this.color, strokeWidth: this.brushWidth });
      return;
    }
    if (object && typeof object === 'object' && 'set' in object) {
      (object as { set: (values: Record<string, unknown>) => void }).set({
        stroke: this.color,
        strokeWidth: this.brushWidth,
      });
    }
  }

  private async restoreSnapshot(snapshot: ImageEditorSnapshot): Promise<void> {
    if (!this.canvas) {
      return;
    }

    this.restoringHistory = true;
    this.removeCropArea();
    this.canvas.setDimensions({ width: snapshot.width, height: snapshot.height });
    await this.canvas.loadFromJSON(snapshot.json);
    this.enableDirectManipulation();
    this.canvas.requestRenderAll();
    this.fitCanvasToStage();
    this.restoringHistory = false;
    this.mode = 'select';
    this.canvas.isDrawingMode = false;
  }

  private enableDirectManipulation(): void {
    this.canvas?.getObjects().forEach((object) => {
      object.selectable = true;
      object.evented = true;
    });
  }

  private loadHtmlImage(source: string): Promise<HTMLImageElement> {
    return new Promise((resolve, reject) => {
      const image = new Image();
      image.onload = () => resolve(image);
      image.onerror = () => reject(new Error('No se pudo cargar la imagen.'));
      image.src = source;
    });
  }

  private readFileAsDataUrl(file: File): Promise<string> {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(String(reader.result));
      reader.onerror = () => reject(new Error('No se pudo leer la imagen.'));
      reader.readAsDataURL(file);
    });
  }

  private fitCanvasToStage(): void {
    if (!this.canvas) {
      return;
    }

    const stage = this.stageElement.nativeElement;
    const availableWidth = Math.max(1, stage.clientWidth - 32);
    const availableHeight = Math.max(1, stage.clientHeight - 32);
    const scale = Math.min(
      1,
      availableWidth / this.canvas.width,
      availableHeight / this.canvas.height,
    );
    this.zoom.set(Math.max(1, Math.round(scale * 100)));
    this.applyCanvasZoom(scale);
  }

  private setZoom(percentage: number): void {
    this.autoFit = false;
    this.zoom.set(percentage);
    this.applyCanvasZoom(percentage / 100);
  }

  private applyCanvasZoom(scale: number): void {
    if (!this.canvas) return;
    this.canvas.setDimensions(
      {
        width: `${Math.round(this.canvas.width * scale)}px`,
        height: `${Math.round(this.canvas.height * scale)}px`,
      },
      { cssOnly: true },
    );
  }
}
