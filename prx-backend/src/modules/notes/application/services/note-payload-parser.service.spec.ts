import { BadRequestException } from '@nestjs/common';

import { NotePayloadParserService } from './note-payload-parser.service';

describe('NotePayloadParserService', () => {
  const service = new NotePayloadParserService();

  it('normalizes valid links', () => {
    expect(
      service.parseLinks('[{"id":"1","url":" https://example.com "}]'),
    ).toEqual([{ id: '1', url: 'https://example.com' }]);
  });

  it('rejects duplicated links', () => {
    expect(() =>
      service.parseLinks(
        JSON.stringify([
          { id: '1', url: 'https://example.com' },
          { id: '2', url: 'HTTPS://EXAMPLE.COM' },
        ]),
      ),
    ).toThrow(BadRequestException);
  });

  it('requires a real boolean for task completion', () => {
    expect(() =>
      service.parseTasks(
        JSON.stringify([{ id: '1', title: 'Tarea', completed: 'false' }]),
      ),
    ).toThrow(BadRequestException);
  });
});
