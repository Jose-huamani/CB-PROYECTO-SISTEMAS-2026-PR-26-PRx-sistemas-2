import { Injectable } from '@nestjs/common';

import { BinnacleEntity } from '@modules/binnacles/domain/entities/binnacle.entity';

@Injectable()
export class BinnacleContentNormalizerService {
  tasks(tasks: BinnacleEntity['tasks']): BinnacleEntity['tasks'] {
    return tasks.map((task) => ({ ...task, title: task.title.trim() }));
  }

  links(links: BinnacleEntity['links']): BinnacleEntity['links'] {
    return links.map((link) => ({ ...link, url: link.url.trim() }));
  }
}
