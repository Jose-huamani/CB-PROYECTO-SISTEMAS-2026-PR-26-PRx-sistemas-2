import { ForbiddenException, Inject, NotFoundException } from '@nestjs/common';
import { CommandHandler, ICommandHandler } from '@nestjs/cqrs';

import { UpdateBinnacleCommand } from './update-binnacle.command';
import { BINNACLE_MESSAGES } from '@modules/binnacles/application/constants/binnacle-messages.constants';
import { BinnacleResponseMapper } from '@modules/binnacles/application/mappers/binnacle-response.mapper';
import { BinnacleRepository } from '@modules/binnacles/domain/repositories/binnacle.repository';
import { BinnacleContentNormalizerService } from '@modules/binnacles/application/services/binnacle-content-normalizer.service';
import { BinnacleTitlePolicyService } from '@modules/binnacles/application/services/binnacle-title-policy.service';

@CommandHandler(UpdateBinnacleCommand)
export class UpdateBinnacleHandler implements ICommandHandler<UpdateBinnacleCommand> {
  constructor(
    @Inject(BinnacleRepository)
    private readonly binnacleRepository: BinnacleRepository,
    private readonly contentNormalizer: BinnacleContentNormalizerService,
    private readonly titlePolicy: BinnacleTitlePolicyService,
  ) {}

  async execute(command: UpdateBinnacleCommand) {
    const binnacle = await this.binnacleRepository.findById(command.id);

    if (!binnacle) {
      throw new NotFoundException(BINNACLE_MESSAGES.NOT_FOUND);
    }

    if (binnacle.userId !== command.userId) {
      throw new ForbiddenException(BINNACLE_MESSAGES.FORBIDDEN);
    }

    const normalizedName = await this.titlePolicy.ensureUnique(
      command.userId,
      command.dto.name,
      command.id,
    );

    const updated = await this.binnacleRepository.update(command.id, {
      name: normalizedName,
      content: command.dto.content.trim(),
      tasks: this.contentNormalizer.tasks(command.dto.tasks),
      links: this.contentNormalizer.links(command.dto.links),
      updatedBy: command.userId,
    });

    return {
      message: BINNACLE_MESSAGES.UPDATE.SUCCESS,
      data: BinnacleResponseMapper.toBinnacleResponse(updated),
    };
  }
}
