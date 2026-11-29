import { BadRequestException, Inject, Injectable } from '@nestjs/common';

import { NoteFileEntity } from '@modules/notes/domain/entities/note-file.entity';
import { NoteEntity } from '@modules/notes/domain/entities/note.entity';
import { NoteStoragePort } from '@modules/notes/domain/ports/note-storage.port';
import { NoteFileRepository } from '@modules/notes/domain/repositories/note-file.repository';

@Injectable()
export class NoteFileService {
  constructor(
    @Inject(NoteFileRepository) private readonly files: NoteFileRepository,
    @Inject(NoteStoragePort) private readonly storage: NoteStoragePort,
  ) {}

  async addFiles(
    repositoryId: number,
    noteId: number,
    userId: number,
    uploadedFiles: Express.Multer.File[] = [],
  ): Promise<void> {
    for (const [index, file] of uploadedFiles.entries()) {
      const safeName = `${Date.now()}-${index}-${file.originalname}`;
      const path = `repositories/${repositoryId}/notes/${noteId}/${safeName}`;
      await this.storage.upload({
        path,
        body: file.buffer,
        contentType: file.mimetype,
      });
      await this.files.create(
        new NoteFileEntity(null, noteId, file.originalname, path, userId),
      );
    }
  }

  async synchronize(
    note: NoteEntity,
    retainedIds: Set<number>,
    uploadedFiles: Express.Multer.File[],
    userId: number,
  ): Promise<void> {
    const retained = note.files.filter((file) => retainedIds.has(file.id!));
    if (retained.length + uploadedFiles.length > 5) {
      throw new BadRequestException('La nota permite un máximo de 5 archivos');
    }

    for (const file of note.files.filter(
      (item) => !retainedIds.has(item.id!),
    )) {
      await this.files.softDelete(file.id!, userId);
      await this.storage.delete(file.storagePath);
    }
    await this.addFiles(note.repositoryId, note.id!, userId, uploadedFiles);
  }

  getReadUrl(path: string): Promise<string> {
    return this.storage.getReadUrl(path);
  }
}
