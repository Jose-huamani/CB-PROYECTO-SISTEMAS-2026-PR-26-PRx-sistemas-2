import { Injectable, signal } from '@angular/core';

export interface ImageEditorSnapshot {
  json: Record<string, unknown>;
  width: number;
  height: number;
}

@Injectable()
export class ImageEditorHistoryService {
  readonly canUndo = signal(false);
  readonly canRedo = signal(false);
  readonly dirty = signal(false);

  private snapshots: ImageEditorSnapshot[] = [];
  private index = -1;

  reset(snapshot: ImageEditorSnapshot): void {
    this.snapshots = [snapshot];
    this.index = 0;
    this.updateState();
  }

  push(snapshot: ImageEditorSnapshot): void {
    this.snapshots = this.snapshots.slice(0, this.index + 1);
    this.snapshots.push(snapshot);
    if (this.snapshots.length > 30) this.snapshots.shift();
    this.index = this.snapshots.length - 1;
    this.updateState();
  }

  undo(): ImageEditorSnapshot | null {
    if (this.index <= 0) return null;
    this.index -= 1;
    this.updateState();
    return this.snapshots[this.index] ?? null;
  }

  redo(): ImageEditorSnapshot | null {
    if (this.index >= this.snapshots.length - 1) return null;
    this.index += 1;
    this.updateState();
    return this.snapshots[this.index] ?? null;
  }

  original(): ImageEditorSnapshot | null {
    return this.snapshots[0] ?? null;
  }

  markApplied(): void {
    this.dirty.set(false);
  }

  private updateState(): void {
    this.canUndo.set(this.index > 0);
    this.canRedo.set(this.index >= 0 && this.index < this.snapshots.length - 1);
    this.dirty.set(this.index > 0);
  }
}
