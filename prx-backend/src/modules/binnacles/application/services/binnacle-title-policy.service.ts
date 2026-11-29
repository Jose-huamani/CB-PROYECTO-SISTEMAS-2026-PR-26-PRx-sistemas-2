import { BadRequestException, Inject, Injectable } from '@nestjs/common';

import { BINNACLE_MESSAGES } from '@modules/binnacles/application/constants/binnacle-messages.constants';
import { BinnacleRepository } from '@modules/binnacles/domain/repositories/binnacle.repository';

@Injectable()
export class BinnacleTitlePolicyService {
  constructor(
    @Inject(BinnacleRepository) private readonly binnacles: BinnacleRepository,
  ) {}

  async ensureUnique(
    userId: number,
    name: string,
    excludeId?: number,
  ): Promise<string> {
    const normalizedName = name.trim();
    const duplicate = await this.binnacles.findActiveByUserIdAndName(
      userId,
      normalizedName,
      excludeId,
    );
    if (duplicate)
      throw new BadRequestException(BINNACLE_MESSAGES.DUPLICATE_NAME);
    return normalizedName;
  }
}
