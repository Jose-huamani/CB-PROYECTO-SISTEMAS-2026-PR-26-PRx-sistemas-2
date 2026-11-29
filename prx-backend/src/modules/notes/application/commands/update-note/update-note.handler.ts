import { Inject, NotFoundException } from '@nestjs/common';
import { CommandHandler, ICommandHandler } from '@nestjs/cqrs';

import { UpdateNoteCommand } from './update-note.command';
import { NoteRepository } from '@modules/notes/domain/repositories/note.repository';
import { NoteResponseMapper } from '@modules/notes/application/mappers/note-response.mapper';
import { NOTE_MESSAGES } from '@modules/notes/application/constants/note-messages.constants';
import { RepositoryRepository } from '@modules/repositories/domain/repositories/repository.repository';
import { NoteAccessPolicyService } from '@modules/notes/application/services/note-access-policy.service';
import { NoteFileService } from '@modules/notes/application/services/note-file.service';
import { NotePayloadParserService } from '@modules/notes/application/services/note-payload-parser.service';
import { NoteTitlePolicyService } from '@modules/notes/application/services/note-title-policy.service';

@CommandHandler(UpdateNoteCommand)
export class UpdateNoteHandler implements ICommandHandler<UpdateNoteCommand> {
  constructor(
    @Inject(NoteRepository) private readonly noteRepository: NoteRepository,
    @Inject(RepositoryRepository)
    private readonly repositoryRepository: RepositoryRepository,
    private readonly accessPolicy: NoteAccessPolicyService,
    private readonly fileService: NoteFileService,
    private readonly payloadParser: NotePayloadParserService,
    private readonly titlePolicy: NoteTitlePolicyService,
  ) {}

  async execute(command: UpdateNoteCommand) {
    const note = await this.noteRepository.findById(command.id);
    if (!note) throw new NotFoundException(NOTE_MESSAGES.NOT_FOUND);

    await this.accessPolicy.ensureCanWrite(note.repositoryId, command.userId);
    const tasks = this.payloadParser.parseTasks(command.dto.tasks);
    const links = this.payloadParser.parseLinks(command.dto.links);
    const title = await this.titlePolicy.ensureUnique(
      note.repositoryId,
      command.dto.title,
      command.id,
    );
    const retainedIds = new Set(
      (command.dto.retainedFileIds ?? '')
        .split(',')
        .map((value) => Number(value))
        .filter(Number.isInteger),
    );
    await this.noteRepository.update(command.id, {
      title,
      content: command.dto.content.trim(),
      tasks,
      links,
      updatedBy: command.userId,
    });

    await this.fileService.synchronize(
      note,
      retainedIds,
      command.files,
      command.userId,
    );

    await this.repositoryRepository.markAsUpdated(note.repositoryId);
    const updated = await this.noteRepository.findById(command.id);

    return {
      message: NOTE_MESSAGES.UPDATED,
      data: NoteResponseMapper.toNoteResponse(updated!),
    };
  }
}
