import { BadRequestException, Injectable } from '@nestjs/common';

import { NoteLink, NoteTask } from '@modules/notes/domain/entities/note.entity';

@Injectable()
export class NotePayloadParserService {
  parseTasks(raw: string): NoteTask[] {
    try {
      const tasks = JSON.parse(raw) as unknown;
      if (!Array.isArray(tasks) || tasks.length > 100) throw new Error();

      return tasks.map((task) => {
        const value = task as Partial<NoteTask>;
        if (
          !value.id ||
          typeof value.title !== 'string' ||
          !value.title.trim() ||
          typeof value.completed !== 'boolean'
        ) {
          throw new Error();
        }
        const title = value.title.trim();
        if (title.length > 200) throw new Error();
        return { id: String(value.id), title, completed: value.completed };
      });
    } catch {
      throw new BadRequestException('La lista de tareas no es válida');
    }
  }

  parseLinks(raw?: string): NoteLink[] {
    if (!raw) return [];

    try {
      const links = JSON.parse(raw) as unknown;
      if (!Array.isArray(links) || links.length > 50) throw new Error();

      const parsed = links.map((link) => {
        const value = link as Partial<NoteLink>;
        if (!value.id || typeof value.url !== 'string') throw new Error();
        const url = value.url.trim();
        if (!url || url.length > 2048) throw new Error();
        const parsedUrl = new URL(url);
        if (!['http:', 'https:'].includes(parsedUrl.protocol))
          throw new Error();
        return { id: String(value.id), url };
      });

      if (
        new Set(parsed.map((link) => link.url.toLowerCase())).size !==
        parsed.length
      ) {
        throw new Error();
      }
      return parsed;
    } catch {
      throw new BadRequestException('La lista de enlaces no es válida');
    }
  }
}
