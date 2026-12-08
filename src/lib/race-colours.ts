/**
 * The map colours a route's dot by the race it belongs to. These are editorial
 * labels — a way to find the Tour among 8,092 dots — not a data claim about the
 * race, and they are drawn from the jersey the race is known by.
 *
 * Matching is on `raceTitle`, the same function the race pages use, so a stage
 * and its race land on the same colour.
 */

import { raceTitle } from './corpus';

export interface RaceFamily {
  key: string;
  label: string;
  hex: string;
  note: string;
}

export const FAMILIES: RaceFamily[] = [
  { key: 'tour', label: 'Tour de France', hex: '#ffd200', note: 'yellow' },
  { key: 'giro', label: "Giro d'Italia", hex: '#f06aa5', note: 'pink' },
  { key: 'vuelta', label: 'Vuelta a España', hex: '#e1251b', note: 'red' },
  { key: 'msr', label: 'Milano–Sanremo', hex: '#3ecf8e', note: 'monument' },
  { key: 'flanders', label: 'Ronde van Vlaanderen', hex: '#f5a623', note: 'monument' },
  { key: 'roubaix', label: 'Paris–Roubaix', hex: '#8fa8c8', note: 'monument' },
  { key: 'liege', label: 'Liège–Bastogne–Liège', hex: '#a855f7', note: 'monument' },
  { key: 'lombardia', label: 'Il Lombardia', hex: '#d98a4a', note: 'monument' },
  { key: 'other', label: 'Every other route', hex: '#7f8b99', note: 'muted' },
];

const TOUR = new Set(['tour de france', 'tour de france femmes', 'tour de france femmes avec zwift']);
const GIRO = new Set(["giro d'italia", 'giro ditalia', "giro d'italia internazionale femminile"]);
const VUELTA = new Set(['vuelta a espana']);
const MSR = new Set(['milano - sanremo']);
const FLANDERS = new Set(['ronde van vlaanderen', 'ronde van vlaanderen - tour des flandres']);
const ROUBAIX = new Set(['paris - roubaix']);
const LIEGE = new Set(['liege - bastogne - liege', 'liege - bastogne - liege femmes']);
const LOMBARDIA = new Set(['il lombardia']);

const fold = (text: string) =>
  text
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .trim();

export function raceFamily(routeId: string): string {
  const t = fold(raceTitle(routeId));
  if (TOUR.has(t)) return 'tour';
  if (GIRO.has(t)) return 'giro';
  if (VUELTA.has(t)) return 'vuelta';
  if (MSR.has(t)) return 'msr';
  if (FLANDERS.has(t)) return 'flanders';
  if (ROUBAIX.has(t)) return 'roubaix';
  if (LIEGE.has(t)) return 'liege';
  if (LOMBARDIA.has(t)) return 'lombardia';
  return 'other';
}

export const colourFor = (key: string): string =>
  (FAMILIES.find((f) => f.key === key) ?? FAMILIES[FAMILIES.length - 1]).hex;
