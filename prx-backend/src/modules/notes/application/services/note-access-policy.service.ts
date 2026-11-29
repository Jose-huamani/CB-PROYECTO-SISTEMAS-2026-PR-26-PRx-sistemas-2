import {
  ForbiddenException,
  Inject,
  Injectable,
  NotFoundException,
} from '@nestjs/common';
import { RepositoryVisibility } from '@generated-prisma/enums';

import { NOTE_MESSAGES } from '@modules/notes/application/constants/note-messages.constants';
import { RepositoryEntity } from '@modules/repositories/domain/entities/repository.entity';
import { RepositoryRepository } from '@modules/repositories/domain/repositories/repository.repository';
import { RepositoryUserRepository } from '@modules/repositories/domain/repositories/repository-user.repository';
import { REPOSITORY_MESSAGES } from '@modules/repositories/application/constants/repository-messages.constants';

@Injectable()
export class NoteAccessPolicyService {
  constructor(
    @Inject(RepositoryRepository)
    private readonly repositories: RepositoryRepository,
    @Inject(RepositoryUserRepository)
    private readonly members: RepositoryUserRepository,
  ) {}

  async ensureCanRead(
    repositoryId: number,
    userId: number,
  ): Promise<RepositoryEntity> {
    const repository = await this.getRepository(repositoryId);
    const isOwner = repository.ownerUserId === userId;
    if (repository.visibility === RepositoryVisibility.publico || isOwner)
      return repository;

    if (repository.visibility === RepositoryVisibility.privado) {
      const member = await this.members.findByRepositoryIdAndUserId(
        repositoryId,
        userId,
      );
      if (member) return repository;
    }
    throw new ForbiddenException(NOTE_MESSAGES.FORBIDDEN);
  }

  async ensureCanWrite(
    repositoryId: number,
    userId: number,
  ): Promise<RepositoryEntity> {
    const repository = await this.getRepository(repositoryId);
    if (repository.ownerUserId === userId) return repository;
    if (repository.visibility !== RepositoryVisibility.intimo) {
      const member = await this.members.findByRepositoryIdAndUserId(
        repositoryId,
        userId,
      );
      if (member) return repository;
    }
    throw new ForbiddenException(NOTE_MESSAGES.FORBIDDEN);
  }

  async ensureCanDelete(
    repositoryId: number,
    userId: number,
    noteCreatorId: number,
  ): Promise<RepositoryEntity> {
    const repository = await this.getRepository(repositoryId);
    if (repository.ownerUserId === userId || noteCreatorId === userId)
      return repository;
    if (repository.visibility !== RepositoryVisibility.intimo) {
      const member = await this.members.findByRepositoryIdAndUserId(
        repositoryId,
        userId,
      );
      if (member?.repositoryRole?.name === 'copropietario') return repository;
    }
    throw new ForbiddenException(NOTE_MESSAGES.FORBIDDEN);
  }

  private async getRepository(repositoryId: number): Promise<RepositoryEntity> {
    const repository = await this.repositories.findById(repositoryId);
    if (!repository) throw new NotFoundException(REPOSITORY_MESSAGES.NOT_FOUND);
    return repository;
  }
}
