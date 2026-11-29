import { QueryHandler, IQueryHandler } from '@nestjs/cqrs';
import { Inject } from '@nestjs/common';

import { GetNotesQuery } from '@modules/notes/application/queries/get-notes/get-notes.query';
import { NoteRepository } from '@modules/notes/domain/repositories/note.repository';
import { NoteResponseMapper } from '@modules/notes/application/mappers/note-response.mapper';
import { NoteAccessPolicyService } from '@modules/notes/application/services/note-access-policy.service';

@QueryHandler(GetNotesQuery)
export class GetNotesHandler implements IQueryHandler<GetNotesQuery> {
  constructor(
    @Inject(NoteRepository)
    private readonly noteRepository: NoteRepository,
    private readonly accessPolicy: NoteAccessPolicyService,
  ) {}

  async execute(query: GetNotesQuery) {
    await this.accessPolicy.ensureCanRead(query.repositoryId, query.userId);

    const result = await this.noteRepository.findPaginatedByRepositoryId(
      query.repositoryId,
      query.query.page,
      query.query.limit,
    );

    return {
      data: NoteResponseMapper.toPaginatedResponse(result),
    };
  }
}
