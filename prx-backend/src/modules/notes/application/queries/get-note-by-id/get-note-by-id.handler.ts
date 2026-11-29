import { QueryHandler, IQueryHandler } from '@nestjs/cqrs';
import { Inject, NotFoundException } from '@nestjs/common';

import { GetNoteByIdQuery } from '@modules/notes/application/queries/get-note-by-id/get-note-by-id.query';
import { NoteRepository } from '@modules/notes/domain/repositories/note.repository';
import { NOTE_MESSAGES } from '@modules/notes/application/constants/note-messages.constants';
import { NoteResponseMapper } from '@modules/notes/application/mappers/note-response.mapper';
import { NoteAccessPolicyService } from '@modules/notes/application/services/note-access-policy.service';

@QueryHandler(GetNoteByIdQuery)
export class GetNoteByIdHandler implements IQueryHandler<GetNoteByIdQuery> {
  constructor(
    @Inject(NoteRepository)
    private readonly noteRepository: NoteRepository,
    private readonly accessPolicy: NoteAccessPolicyService,
  ) {}

  async execute(query: GetNoteByIdQuery) {
    const note = await this.noteRepository.findById(query.id);

    if (!note) {
      throw new NotFoundException(NOTE_MESSAGES.NOT_FOUND);
    }

    await this.accessPolicy.ensureCanRead(note.repositoryId, query.userId);

    return {
      data: NoteResponseMapper.toNoteResponse(note),
    };
  }
}
