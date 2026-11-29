import { BadRequestException, Inject, Injectable } from '@nestjs/common';

import { NOTE_MESSAGES } from '@modules/notes/application/constants/note-messages.constants';
import { NoteRepository } from '@modules/notes/domain/repositories/note.repository';

@Injectable()
export class NoteTitlePolicyService {
  constructor(@Inject(NoteRepository) private readonly notes: NoteRepository) {}

  async ensureUnique(
    repositoryId: number,
    title: string,
    excludeId?: number,
  ): Promise<string> {
    const normalizedTitle = title.trim();
    const duplicate = await this.notes.findActiveByRepositoryIdAndTitle(
      repositoryId,
      normalizedTitle,
      excludeId,
    );
    if (duplicate) throw new BadRequestException(NOTE_MESSAGES.DUPLICATE_TITLE);
    return normalizedTitle;
  }
}
