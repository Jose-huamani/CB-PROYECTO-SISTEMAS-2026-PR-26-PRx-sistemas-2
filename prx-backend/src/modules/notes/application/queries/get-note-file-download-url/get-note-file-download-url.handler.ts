import { Inject, NotFoundException } from '@nestjs/common';
import { IQueryHandler, QueryHandler } from '@nestjs/cqrs';

import { NOTE_FILE_MESSAGES } from '@modules/notes/application/constants/note-file-messages.constants';
import { GetNoteFileDownloadUrlQuery } from '@modules/notes/application/queries/get-note-file-download-url/get-note-file-download-url.query';
import { NoteFileRepository } from '@modules/notes/domain/repositories/note-file.repository';
import { NoteRepository } from '@modules/notes/domain/repositories/note.repository';
import { NoteAccessPolicyService } from '@modules/notes/application/services/note-access-policy.service';
import { NoteFileService } from '@modules/notes/application/services/note-file.service';

@QueryHandler(GetNoteFileDownloadUrlQuery)
export class GetNoteFileDownloadUrlHandler implements IQueryHandler<GetNoteFileDownloadUrlQuery> {
  constructor(
    @Inject(NoteFileRepository)
    private readonly noteFileRepository: NoteFileRepository,
    @Inject(NoteRepository)
    private readonly noteRepository: NoteRepository,
    private readonly accessPolicy: NoteAccessPolicyService,
    private readonly fileService: NoteFileService,
  ) {}

  async execute(query: GetNoteFileDownloadUrlQuery) {
    const { fileId, userId } = query;

    const noteFile = await this.noteFileRepository.findById(fileId);

    if (!noteFile) {
      throw new NotFoundException(NOTE_FILE_MESSAGES.NOT_FOUND);
    }

    const note = await this.noteRepository.findById(noteFile.noteId);

    if (!note) {
      throw new NotFoundException(NOTE_FILE_MESSAGES.NOTE_NOT_FOUND);
    }

    await this.accessPolicy.ensureCanRead(note.repositoryId, userId);
    const url = await this.fileService.getReadUrl(noteFile.storagePath);

    return {
      data: {
        url,
        fileName: noteFile.name,
      },
    };
  }
}
