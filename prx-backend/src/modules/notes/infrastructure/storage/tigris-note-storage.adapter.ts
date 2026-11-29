import { Injectable } from '@nestjs/common';

import {
  NoteStoragePort,
  NoteStorageUpload,
} from '@modules/notes/domain/ports/note-storage.port';
import { TigrisStorageService } from '@shared/infrastructure/storage/tigris-storage.service';

@Injectable()
export class TigrisNoteStorageAdapter implements NoteStoragePort {
  constructor(private readonly storage: TigrisStorageService) {}

  upload(file: NoteStorageUpload): Promise<void> {
    return this.storage.uploadObject({
      ...file,
      isPublic: false,
      multipart: true,
    });
  }

  delete(path: string): Promise<void> {
    return this.storage.deleteObject(path, false);
  }

  getReadUrl(path: string): Promise<string> {
    return this.storage.getReadUrl(path, false);
  }
}
