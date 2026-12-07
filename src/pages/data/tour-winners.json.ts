import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export const prerender = true;

export function GET() {
  const json = readFileSync(join(process.cwd(), 'data/derived/tour-winners.json'), 'utf8');
  return new Response(json, {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
}
