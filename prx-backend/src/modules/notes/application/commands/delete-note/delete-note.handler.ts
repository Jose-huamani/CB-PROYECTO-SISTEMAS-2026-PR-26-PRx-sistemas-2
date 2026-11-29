import { CommandHandler, ICommandHandler } from '@nestjs/cqrs';
import { Inject, NotFoundException } from '@nestjs/common';

import { DeleteNoteCommand } from '@modules/notes/application/commands/delete-note/delete-note.command';
import { NoteRepository } from '@modules/notes/domain/repositories/note.repository';
import { RepositoryRepository } from '@modules/repositories/domain/repositories/repository.repository';
import { NOTE_MESSAGES } from '@modules/notes/application/constants/note-messages.constants';
import { NoteAccessPolicyService } from '@modules/notes/application/services/note-access-policy.service';

@CommandHandler(DeleteNoteCommand)
export class DeleteNoteHandler implements ICommandHandler<DeleteNoteCommand> {
  constructor(
    @Inject(NoteRepository)
    private readonly noteRepository: NoteRepository,
    @Inject(RepositoryRepository)
    private readonly repositoryRepository: RepositoryRepository,
    private readonly accessPolicy: NoteAccessPolicyService,
  ) {}

  async execute(command: DeleteNoteCommand) {
    const note = await this.noteRepository.findById(command.id);

    if (!note) {
      throw new NotFoundException(NOTE_MESSAGES.NOT_FOUND);
    }

    await this.accessPolicy.ensureCanDelete(
      note.repositoryId,
      command.userId,
      note.createdBy,
    );

    await this.noteRepository.softDelete(command.id, command.userId);
    await this.repositoryRepository.markAsUpdated(note.repositoryId);

    return {
      message: NOTE_MESSAGES.DELETED,
    };
  }
}
