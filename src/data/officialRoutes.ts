/**
 * Official and open route libraries.
 *
 * These are not our routes. They are the public sources the route briefs are checked against,
 * listed so a reader can go to the publisher. Every entry was opened and checked on 2026-12-06;
 * if a link rots, it gets removed rather than silently kept.
 */
export type OfficialRoute = {
  publisher: string;
  name: string;
  url: string;
  note: string;
  licence: string;
  region: 'Taiwan' | 'Spain' | 'Europe' | 'Global';
};

export const OFFICIAL_ROUTES: OfficialRoute[] = [
  {
    publisher: 'Taiwan Bike · Tourism Administration',
    name: 'Cycling Route No. 1',
    url: 'https://taiwanbike.tw/en/travel/country/',
    note: 'The round-island route: 960.8 km, rest stations roughly every 20 km, usually ridden in nine days. Branch and circular routes hang off it.',
    licence: 'Official government portal — link and cite',
    region: 'Taiwan',
  },
  {
    publisher: 'Taiwan Tourism Administration',
    name: 'Cycling route open data',
    url: 'https://data.gov.tw/dataset/41652',
    note: 'Machine-readable route data (route ID, geometry, surface, length, facilities) under the Open Government Data License. The honest starting point for drawing Taiwan routes properly.',
    licence: 'Open Government Data License v1.0',
    region: 'Taiwan',
  },
  {
    publisher: 'Spain by Bike · Ministry of Transport',
    name: 'National cycling routes',
    url: 'https://www.spainbybike.es/en/',
    note: 'A national aggregator of routes promoted by Spain’s regional administrations, with distance, difficulty and stage breakdowns.',
    licence: 'Official portal — link and cite',
    region: 'Spain',
  },
  {
    publisher: 'Consorci de les Vies Verdes de Girona',
    name: 'Girona greenways and cycle routes',
    url: 'https://www.viesverdes.cat/en/routes',
    note: 'The official Girona greenway network: Pirinexus, the Costa Brava intermodal routes and the Ripollès greenways, with distances per stage.',
    licence: 'Official consortium — link and cite',
    region: 'Spain',
  },
  {
    publisher: 'Consell de Mallorca',
    name: 'Pla de Vies Ciclistes (16 routes)',
    url: 'https://fundaciomallorcaturisme.net/wp-content/uploads/2026/06/Plan-de-vias-ciclistas.pdf',
    note: 'The island’s signed cycle-route plan: sixteen touring routes on preferred roads, with the route letters used on Mallorca’s signage.',
    licence: 'Official plan (PDF, Catalan) — link and cite',
    region: 'Spain',
  },
];
