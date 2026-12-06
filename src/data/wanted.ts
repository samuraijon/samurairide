import type { Vibe } from '../lib/vibes';

export type Wanted = {
  place: string;
  country: string;
  vibe: Vibe;
  why: string;
};

/**
 * "Red links" — places we want an article for and do not have one.
 * These are editorial wants, not claims about the riding. No invented facts.
 */
export const WANTED: Wanted[] = [
  {
    place: 'Shimanami Kaido',
    country: 'Japan',
    vibe: 'hype',
    why: 'The island-hopping bridge route every cyclist has heard of and almost nobody writes up properly in English.',
  },
  {
    place: 'Hokkaido',
    country: 'Japan',
    vibe: 'offbeat',
    why: 'Wide empty roads and a short, dry summer. The obvious counter-programme to the mainland.',
  },
  {
    place: 'Alto de Letras',
    country: 'Colombia',
    vibe: 'hype',
    why: 'One of the longest paved climbs in the world, and a country with a serious riding culture.',
  },
  {
    place: 'Passo dello Stelvio',
    country: 'Italy',
    vibe: 'hype',
    why: 'Forty-eight hairpins and a closure calendar. Deserves numbers, not another photo essay.',
  },
  {
    place: 'Mont Ventoux',
    country: 'France',
    vibe: 'hype',
    why: 'Three ways up, a wind that decides your day, and a very specific local etiquette.',
  },
  {
    place: 'Vršič Pass',
    country: 'Slovenia',
    vibe: 'offbeat',
    why: 'Twenty-four cobbled hairpins in a country with excellent roads and almost no English coverage.',
  },
  {
    place: 'Trollstigen',
    country: 'Norway',
    vibe: 'hype',
    why: 'The hairpin road in every feed — and a genuinely difficult place to plan a ride around.',
  },
  {
    place: 'Carretera Austral',
    country: 'Chile',
    vibe: 'offbeat',
    why: 'A thousand kilometres of gravel with ferries in the middle. Bikepacking’s big one.',
  },
  {
    place: 'Blue Ridge Parkway',
    country: 'USA',
    vibe: 'mainstream',
    why: 'A 750 km motorway-free ridge road. Easy to plan badly, superb when planned well.',
  },
  {
    place: 'Otago Rail Trail',
    country: 'New Zealand',
    vibe: 'mainstream',
    why: 'The family-and-hire-bike standard. Useful to compare everything else against.',
  },
  {
    place: 'Atlas Mountains',
    country: 'Morocco',
    vibe: 'offbeat',
    why: 'High passes, cheap beds and a season that runs when Europe is under snow.',
  },
  {
    place: 'Kazbegi',
    country: 'Georgia',
    vibe: 'offbeat',
    why: 'The Caucasus highway: big climbs, bad surfaces, extraordinary food. Nothing written in English.',
  },
  {
    place: 'Serra da Estrela',
    country: 'Portugal',
    vibe: 'offbeat',
    why: 'The highest road in mainland Portugal and a quiet alternative to the Algarve.',
  },
  {
    place: 'Flanders',
    country: 'Belgium',
    vibe: 'hipster',
    why: 'Cobbles, bergs and the café culture that built road cycling. The scene matters as much as the route.',
  },
  {
    place: 'Chianti',
    country: 'Italy',
    vibe: 'hipster',
    why: 'Gravel strade bianche between villages. The classic answer to “somewhere warm in May”.',
  },
];
