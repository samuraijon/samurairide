import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export const prerender = true;

export function GET() {
  const csv = readFileSync(join(process.cwd(), 'data/derived/tour-winners.csv'), 'utf8');
  return new Response(csv, {
    headers: {
      'Content-Type': 'text/csv; charset=utf-8',
      'Content-Disposition': 'inline; filename="tour-winners.csv"',
    },
  });
}
