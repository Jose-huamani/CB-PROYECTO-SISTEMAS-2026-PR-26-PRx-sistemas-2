export interface NoteStorageUpload {
  path: string;
  body: Buffer;
  contentType: string;
}

export abstract class NoteStoragePort {
  abstract upload(file: NoteStorageUpload): Promise<void>;
  abstract delete(path: string): Promise<void>;
  abstract getReadUrl(path: string): Promise<string>;
}
