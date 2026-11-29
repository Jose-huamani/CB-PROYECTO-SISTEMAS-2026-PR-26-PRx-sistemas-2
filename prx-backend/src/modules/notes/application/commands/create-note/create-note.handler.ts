import { CommandHandler, ICommandHandler } from '@nestjs/cqrs';
import { Inject } from '@nestjs/common';

import { CreateNoteCommand } from '@modules/notes/application/commands/create-note/create-note.command';
import { NoteRepository } from '@modules/notes/domain/repositories/note.repository';
import { NoteEntity } from '@modules/notes/domain/entities/note.entity';
import { NoteResponseMapper } from '@modules/notes/application/mappers/note-response.mapper';
import { NOTE_MESSAGES } from '@modules/notes/application/constants/note-messages.constants';
import { RepositoryRepository } from '@modules/repositories/domain/repositories/repository.repository';
import { NoteAccessPolicyService } from '@modules/notes/application/services/note-access-policy.service';
import { NoteFileService } from '@modules/notes/application/services/note-file.service';
import { NotePayloadParserService } from '@modules/notes/application/services/note-payload-parser.service';
import { NoteTitlePolicyService } from '@modules/notes/application/services/note-title-policy.service';

@CommandHandler(CreateNoteCommand)
export class CreateNoteHandler implements ICommandHandler<CreateNoteCommand> {
  constructor(
    @Inject(NoteRepository)
    private readonly noteRepository: NoteRepository,
    @Inject(RepositoryRepository)
    private readonly repositoryRepository: RepositoryRepository,
    private readonly accessPolicy: NoteAccessPolicyService,
    private readonly fileService: NoteFileService,
    private readonly payloadParser: NotePayloadParserService,
    private readonly titlePolicy: NoteTitlePolicyService,
  ) {}

  async execute(command: CreateNoteCommand) {
    const repository = await this.accessPolicy.ensureCanWrite(
      command.repositoryId,
      command.createdBy,
    );
    const title = await this.titlePolicy.ensureUnique(
      command.repositoryId,
      command.dto.title,
    );
    const content = command.dto.content.trim();
    const links = this.payloadParser.parseLinks(command.dto.links);

    const note = new NoteEntity(
      null,
      command.repositoryId,
      title,
      content,
      command.createdBy,
      [],
      undefined,
      undefined,
      undefined,
      undefined,
      undefined,
      [],
      links,
    );

    const created = await this.noteRepository.create(note);

    await this.fileService.addFiles(
      command.repositoryId,
      created.id!,
      command.createdBy,
      command.files,
    );

    await this.repositoryRepository.markAsUpdated(repository.id!);

    return {
      message: NOTE_MESSAGES.CREATED,
      data: NoteResponseMapper.toNoteResponse(created),
    };
  }
}
