import { describe, expect, it } from 'vitest';

import { ImageEditorHistoryService, ImageEditorSnapshot } from './image-editor-history.service';

describe('ImageEditorHistoryService', () => {
  const snapshot = (width: number): ImageEditorSnapshot => ({ json: {}, width, height: 100 });

  it('starts clean and becomes dirty after a change', () => {
    const history = new ImageEditorHistoryService();
    history.reset(snapshot(100));
    expect(history.dirty()).toBe(false);
    history.push(snapshot(200));
    expect(history.dirty()).toBe(true);
    expect(history.canUndo()).toBe(true);
  });

  it('supports undo and redo', () => {
    const history = new ImageEditorHistoryService();
    history.reset(snapshot(100));
    history.push(snapshot(200));
    expect(history.undo()?.width).toBe(100);
    expect(history.redo()?.width).toBe(200);
  });

  it('returns the original image state', () => {
    const history = new ImageEditorHistoryService();
    history.reset(snapshot(100));
    history.push(snapshot(200));
    expect(history.original()?.width).toBe(100);
  });
});
