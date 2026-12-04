import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const rawOrigin = process.env.PRX_API_BASE_URL?.trim();

if (!rawOrigin) {
  throw new Error('Set PRX_API_BASE_URL to the public HTTPS origin of the PRX backend.');
}

const origin = new URL(rawOrigin);

if (origin.protocol !== 'https:' || origin.pathname !== '/' || origin.search || origin.hash) {
  throw new Error('PRX_API_BASE_URL must be an HTTPS origin without a path, query, or hash.');
}

const envFile = fileURLToPath(new URL('../src/environments/environment.production.ts', import.meta.url));
const source = await readFile(envFile, 'utf8');
const apiBaseUrl = `${origin.origin}/prx`;
const updated = source.replace(/baseUrl:\s*'[^']*'/, `baseUrl: ${JSON.stringify(apiBaseUrl)}`);

if (updated === source) {
  throw new Error('Could not find api.baseUrl in environment.production.ts.');
}

await writeFile(envFile, updated, 'utf8');
console.log('Configured the production API endpoint.');
