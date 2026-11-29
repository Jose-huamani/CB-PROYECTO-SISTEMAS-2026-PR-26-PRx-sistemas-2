import { CommandHandler, ICommandHandler } from '@nestjs/cqrs';
import { CreateBinnacleCommand } from './create-binnacle.command';
import { BinnacleRepository } from '@modules/binnacles/domain/repositories/binnacle.repository';
import { BinnacleEntity } from '@modules/binnacles/domain/entities/binnacle.entity';
import { Inject } from '@nestjs/common';
import { BINNACLE_MESSAGES } from '@modules/binnacles/application/constants/binnacle-messages.constants';
import { BinnacleResponseMapper } from '@modules/binnacles/application/mappers/binnacle-response.mapper';
import { BinnacleContentNormalizerService } from '@modules/binnacles/application/services/binnacle-content-normalizer.service';
import { BinnacleTitlePolicyService } from '@modules/binnacles/application/services/binnacle-title-policy.service';

@CommandHandler(CreateBinnacleCommand)
export class CreateBinnacleHandler implements ICommandHandler<CreateBinnacleCommand> {
  constructor(
    @Inject(BinnacleRepository)
    private readonly binnacleRepository: BinnacleRepository,
    private readonly contentNormalizer: BinnacleContentNormalizerService,
    private readonly titlePolicy: BinnacleTitlePolicyService,
  ) {}
  async execute(command: CreateBinnacleCommand) {
    const { content, name, tasks = [], links = [] } = command.dto;
    const { userId } = command;
    const normalizedName = await this.titlePolicy.ensureUnique(userId, name);
    const normalizedTasks = this.contentNormalizer.tasks(tasks);
    const normalizedLinks = this.contentNormalizer.links(links);

    const binnacle = new BinnacleEntity(
      null,
      userId,
      content,
      normalizedName,
      userId,
      undefined,
      undefined,
      undefined,
      undefined,
      normalizedTasks,
      normalizedLinks,
    );

    const savedBinnacle = await this.binnacleRepository.create(binnacle);

    return {
      message: BINNACLE_MESSAGES.CREATE.SUCCESS,
      data: BinnacleResponseMapper.toBinnacleResponse(savedBinnacle),
    };
  }
}
