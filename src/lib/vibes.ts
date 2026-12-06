/**
 * Ride "vibes" — the way a ride feels, rather than what it measures.
 * Four categories, deliberately blunt: people search for a feeling, not a gradient.
 */
export const VIBES = {
  hype: {
    label: 'Bucket-list hype',
    short: 'Hype',
    blurb: 'The ones you have seen a thousand times. Worth it anyway — if you go in knowing what you are joining.',
    colour: '#B5651D',
  },
  hipster: {
    label: 'Coffee & gravel',
    short: 'Hipster',
    blurb: 'Flat whites, boutique bike shops, gravel detours and a good camera. The ride is half the point.',
    colour: '#4A7EBB',
  },
  offbeat: {
    label: 'Off the beaten track',
    short: 'Offbeat',
    blurb: 'Quiet roads, no queue at the top, and locals who are surprised to see you. The reason to own a map.',
    colour: '#2F7A72',
  },
  mainstream: {
    label: 'Mainstream & easy',
    short: 'Mainstream',
    blurb: 'Well-signposted, well-serviced, fine on a hire bike. Not a criticism — most good days start here.',
    colour: '#6B7A8C',
  },
} as const;

export type Vibe = keyof typeof VIBES;

export const VIBE_ORDER: Vibe[] = ['hype', 'hipster', 'offbeat', 'mainstream'];

export const vibeLabel = (v: string) => VIBES[v as Vibe]?.label ?? v;
export const vibeShort = (v: string) => VIBES[v as Vibe]?.short ?? v;
export const vibeColour = (v: string) => VIBES[v as Vibe]?.colour ?? '#2e5f94';
