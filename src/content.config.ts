import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const DISCIPLINES = ['road', 'gravel', 'mtb', 'family'] as const;
const LEVELS = ['beginner', 'intermediate', 'advanced'] as const;
const VIBES = ['hype', 'hipster', 'offbeat', 'mainstream'] as const;

/** A point on a destination or route map. */
const mapPlace = z.object({
  type: z.enum(['base', 'airport', 'cafe', 'bikeshop', 'climb', 'start', 'stay']),
  name: z.string(),
  lat: z.number().min(-90).max(90),
  lng: z.number().min(-180).max(180),
  note: z.string().optional(),
});

const mapData = z.object({
  center: z.tuple([z.number(), z.number()]),
  zoom: z.number().min(2).max(18).default(9),
  places: z.array(mapPlace).default([]),
  /** Indicative polyline, [lat, lng] pairs. Never a substitute for a GPX. */
  line: z.array(z.tuple([z.number(), z.number()])).default([]),
});

/** A photograph with the attribution needed to publish it legally. */
const photo = z.object({
  src: z.string(),
  alt: z.string(),
  /** Shown in the location pill on the image, e.g. "Taroko Gorge, Taiwan". */
  location: z.string().optional(),
  author: z.string(),
  licence: z.string(),
  licenceUrl: z.string().url(),
  source: z.string().url(),
  /** official = publisher's media library; open = a free licence; own = the owner's camera. */
  kind: z.enum(['official', 'open', 'own']).optional(),
});

/** REG-01 source ids this document cites. Rendered by References.astro; checked by the gate. */
const references = z.array(z.string().regex(/^S-\d{3}$/, 'reference must look like S-004')).default([]);

/** YAML parses unquoted dates into Date objects; normalise both to YYYY-MM-DD. */
const isoDate = z
  .union([z.string(), z.date()])
  .transform((v) => (typeof v === 'string' ? v : v.toISOString().slice(0, 10)));

/** 12 numbers, 1-5, January to December. 0 = do not go. */
const monthScores = z
  .array(z.number().min(0).max(5))
  .length(12, 'monthScores needs exactly 12 values, January to December');

const destinations = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/destinations' }),
  schema: z.object({
    title: z.string(),
    path: z.string(),
    country: z.string(),
    region: z.string().optional(),
    summary: z.string(),
    /** The sentence above the hero: what this page is and what it is for. 25 words or fewer. */
    standfirst: z.string().max(200).optional(),
    headline: z.string(),
    /** Section 04: the opening argument, in the page's own voice. */
    hook: z.string().optional(),
    /** Section 10: limits, who it is not for, what surprised us. */
    honest: z.string().optional(),
    /** Section 11: a decision, not a summary. */
    verdict: z.string().optional(),
    /** Three dates, never merged. */
    publishedAt: isoDate.optional(),
    checkedAt: isoDate.optional(),
    riddenAt: isoDate.nullable().optional(),
    references,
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
      .array(
        z.object({
          name: z.string(),
          code: z.string(),
          /** The claim, in one sentence. */
          transfer: z.string(),
          /** Operator page the claim was read from. Absent means the claim is unverified and says so. */
          transferSource: z.string().url().optional(),
          /** The date the operator page was read. */
          transferChecked: isoDate.optional(),
          /** A second operator page, for a journey that needs two operators (rail to a hub, then onward rail). */
          transferSource2: z.string().url().optional(),
        })
      )
      .default([]),
    /** Sourced bike-hire shops, nearest first. Absent means no shop was verified. */
    bikeHire: z
      .array(
        z.object({
          name: z.string(),
          town: z.string().optional(),
          url: z.string().url(),
          note: z.string().optional(),
          checked: isoDate.optional(),
        })
      )
      .default([]),
    dailyCost: z.object({
      low: z.number(),
      high: z.number(),
      currency: z.string().default('EUR'),
      basis: z.string(),
    }),
    flightRegion: z.enum(['europe', 'asia', 'oceania', 'americas']).default('europe'),
    vibes: z.array(z.enum(VIBES)).default([]),
    map: mapData.optional(),
    photo: photo.optional(),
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
    /** Climb-page slugs this ride includes. The data gate reconciles each one against the climb's own figures. */
    climbs: z.array(z.string()).default([]),
    /** Base slug the ride starts from; when absent the page derives the nearest base. */
    startBase: z.string().optional(),
    surface: z.enum(['road', 'gravel', 'mixed']).default('road'),
    difficulty: z.number().min(1).max(5),
    startPoint: z.string(),
    finishPoint: z.string().optional(),
    approx: z.boolean().default(true),
    profile: z.array(z.number()).default([]),
    gpx: z.string().optional(),
    /** Where the distance and ascent came from. Required on any card built from a publisher's numbers. */
    source: z
      .object({
        publisher: z.string(),
        url: z.string().url(),
        checked: z.string(),
      })
      .optional(),
    /** REG-01 id (S-nnn). The release gate requires it to resolve and to match `source.url`. */
    sourceId: z
      .string()
      .regex(/^S-\d{3}$/, 'sourceId must look like S-004')
      .optional(),
    /** hosted = we serve a licensed file; linked = the publisher hosts it; none = no file. */
    gpxStatus: z.enum(['none', 'linked', 'hosted']).default('none'),
    gpxUrl: z.string().url().optional(),
    /** One line on who the ride suits, in rider language. */
    suits: z.string().optional(),
    /** A sourced caveat — traffic, closures, tunnel rules. Omitted when nothing is known. */
    caveat: z.string().optional(),
    /** What this card cannot tell you. */
    notTold: z.string().optional(),
    highlights: z.array(z.string()).default([]),
    vibes: z.array(z.enum(VIBES)).default([]),
    map: mapData.optional(),
    photo: photo.optional(),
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
    photo: photo.optional(),
    verifiedAt: z.string().nullable().default(null),
  }),
});

const bases = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/bases' }),
  schema: z.object({
    title: z.string(),
    /** URL segment, unique inside the destination: /bases/<destination>/<slug>/ */
    slug: z.string(),
    /** Destination id, e.g. "taiwan". */
    destination: z.string(),
    country: z.string(),
    region: z.string().optional(),
    summary: z.string(),
    why: z.string(),
    priceBand: z.string().optional(),
    bikeStorage: z.string().optional(),
    /** One sentence: what this base is for. */
    standfirst: z.string().max(220).optional(),
    checkedAt: isoDate.optional(),
    references,
    lat: z.number().min(-90).max(90),
    lng: z.number().min(-180).max(180),
    /** Rides exist in this country on the owner's StatsHunters record. */
    ridden: z.boolean().default(false),
    status: z.enum(['draft', 'writing', 'live']).default('draft'),
    noindex: z.boolean().default(true),
    updatedAt: z.string(),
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

const reviews = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/reviews' }),
  schema: z.object({
    title: z.string(),
    /** Destination id this belongs to, e.g. "taiwan". */
    destination: z.string(),
    /** A whole trip, or a review of one base town. */
    kind: z.enum(['trip', 'base']).default('trip'),
    /** Base name, required in practice for kind: base. */
    base: z.string().optional(),
    summary: z.string(),
    riddenAt: isoDate.optional(),
    days: z.number().optional(),
    distanceKm: z.number().optional(),
    rating: z.number().min(1).max(5).optional(),
    author: z.string().default('Samurai Jon'),
    photo: photo.optional(),
    draft: z.boolean().default(false),
  }),
});

const guides = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/guides' }),
  schema: z.object({
    title: z.string(),
    summary: z.string(),
    category: z.enum(['planning', 'logistics', 'cost', 'packing', 'gear']),
    destination: z.string().optional(),
    photo: photo.optional(),
    updatedAt: z.string(),
  }),
});

export const collections = { destinations, routes, climbs, stays, bases, guides, reviews };
