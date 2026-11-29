import { CreateBinnacleHandler } from '@modules/binnacles/application/commands/create-binnacle/create-binnacle.handler';
import { DeleteBinnacleHandler } from '@modules/binnacles/application/commands/delete-binacle/delete-binnacle.handler';
import { GetMeBinnaclesHandler } from '@modules/binnacles/application/queries/get-me-binnacles/get-me-binnacles.handler';
import { GetBinnacleByIdHandler } from '@modules/binnacles/application/queries/get-binnacle-by-id/get-binnacle-by-id.handler';
import { UpdateBinnacleHandler } from '@modules/binnacles/application/commands/update-binnacle/update-binnacle.handler';
import { BinnacleRepository } from '@modules/binnacles/domain/repositories/binnacle.repository';
import { PrismaBinnacleRepository } from '@modules/binnacles/infrastructure/persistence/prisma-binnacle.repository';
import { BinnaclesController } from '@modules/binnacles/presentation/controllers/binnacles.controllers';
import { Module } from '@nestjs/common';
import { CqrsModule } from '@nestjs/cqrs';
import { BinnacleContentNormalizerService } from '@modules/binnacles/application/services/binnacle-content-normalizer.service';
import { BinnacleTitlePolicyService } from '@modules/binnacles/application/services/binnacle-title-policy.service';

@Module({
  imports: [CqrsModule],
  controllers: [BinnaclesController],
  providers: [
    CreateBinnacleHandler,
    DeleteBinnacleHandler,
    GetMeBinnaclesHandler,
    GetBinnacleByIdHandler,
    UpdateBinnacleHandler,
    BinnacleContentNormalizerService,
    BinnacleTitlePolicyService,
    {
      provide: BinnacleRepository,
      useClass: PrismaBinnacleRepository,
    },
  ],
  exports: [BinnacleRepository],
})
export class BinnaclesModule {}
