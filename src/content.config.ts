import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const DISCIPLINES = ['road', 'gravel', 'mtb', 'family'] as const;
const LEVELS = ['beginner', 'intermediate', 'advanced'] as const;

/** 12 numbers, 1-5, January to December. 0 = do not go. */
const monthScores = z
  .array(z.number().min(0).max(5))
  .length(12, 'monthScores needs exactly 12 values, January to December');

const destinations = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/destinations' }),
  schema: z.object({
    title: z.string(),
    // URL path under /destinations/, e.g. "taiwan" or "spain/mallorca"
    path: z.string(),
    country: z.string(),
    region: z.string().optional(),
    summary: z.string(),
    headline: z.string(),
    bestFor: z.array(z.string()).default([]),
    avoidIf: z.array(z.string()).default([]),
    disciplines: z.array(z.enum(DISCIPLINES)).min(1),
    levels: z.array(z.enum(LEVELS)).min(1),
    monthScores,
    monthNotes: z.record(z.string(), z.string()).default({}),
    bases: z
      .array(
        z.object({
          name: z.string(),
          why: z.string(),
          priceBand: z.string(),
          bikeStorage: z.string().optional(),
        })
      )
      .default([]),
    airports: z
      .array(z.object({ name: z.string(), code: z.string(), transfer: z.string() }))
      .default([]),
    dailyCost: z.object({
      low: z.number(),
      high: z.number(),
      currency: z.string().default('EUR'),
      basis: z.string(),
    }),
    flightRegion: z.enum(['europe', 'asia', 'oceania', 'americas']).default('europe'),
    title_i18n: z.string().optional(),
    heroImage: z.string().optional(),
    status: z.enum(['draft', 'writing', 'live']).default('draft'),
    noindex: z.boolean().default(true),
    verifiedAt: z.string().nullable().default(null),
  }),
});

const routes = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/routes' }),
  schema: z.object({
    title: z.string(),
    destination: z.string(),
    summary: z.string(),
    distanceKm: z.number(),
    ascentM: z.number(),
    surface: z.enum(['road', 'gravel', 'mixed']).default('road'),
    difficulty: z.number().min(1).max(5),
    startPoint: z.string(),
    approx: z.boolean().default(true),
    // Elevation samples in metres, start to finish. Rendered as an inline SVG.
    profile: z.array(z.number()).default([]),
    gpx: z.string().optional(),
    highlights: z.array(z.string()).default([]),
    verifiedAt: z.string().nullable().default(null),
  }),
});

const climbs = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/climbs' }),
  schema: z.object({
    title: z.string(),
    destination: z.string(),
    summary: z.string(),
    lengthKm: z.number(),
    avgGrade: z.number(),
    maxGrade: z.number().optional(),
    summitM: z.number(),
    approx: z.boolean().default(true),
    verifiedAt: z.string().nullable().default(null),
  }),
});

const stays = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/stays' }),
  schema: z.object({
    name: z.string(),
    destination: z.string(),
    type: z.enum(['hotel', 'apartment', 'guesthouse', 'hostel', 'campsite']),
    priceBand: z.string(),
    bikeStorage: z.boolean().default(false),
    workshop: z.boolean().default(false),
    affiliateUrl: z.string().url().optional(),
    note: z.string(),
    verifiedAt: z.string().nullable().default(null),
  }),
});

const guides = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/guides' }),
  schema: z.object({
    title: z.string(),
    summary: z.string(),
    category: z.enum(['planning', 'logistics', 'cost', 'packing', 'gear']),
    destination: z.string().optional(),
    updatedAt: z.string(),
  }),
});

export const collections = { destinations, routes, climbs, stays, guides };
