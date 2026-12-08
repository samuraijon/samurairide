/**
 * REG-01 — the source register.
 *
 * Every published figure must resolve to an entry here, through the page's `source` /
 * `sourceId` field. This file is the register of record (QMS PR-01): the release gate
 * reads it, and /sources/ renders it, so there is one list and no copies to drift.
 *
 * Rules:
 *  - `id` is permanent. Never renumber; retire an entry instead (`retired: true`).
 *  - `accessed` is the date the source was read, not the date it was published.
 *  - `licence` is the publisher's, never ours. If it says all rights reserved, we link
 *    and cite; we do not host the file or redraw the map as if it were ours.
 *  - `kind: official` means the publisher is the authority for the figure.
 *    `open` means openly licensed. `reference` means context, not evidence.
 */

export type SourceKind = 'official' | 'open' | 'reference';

/**
 * Data grade (REG-20): how often the entry must be re-read.
 *   A — a figure a reader acts on and the publisher revises: monthly.
 *   B — supporting or modelled data that moves slowly: quarterly.
 *   C — archival, licence or context: annually.
 */
export const GRADE_MONTHS = { A: 1, B: 3, C: 12 } as const;
export type SourceGrade = keyof typeof GRADE_MONTHS;

export type Source = {
  /** S-nnn, permanent. */
  id: string;
  publisher: string;
  title: string;
  url: string;
  licence: string;
  licenceUrl?: string;
  /** ISO date the source was read. */
  accessed: string;
  kind: SourceKind;
  /** Data grade and therefore the review cadence (REG-20). */
  grade: SourceGrade;
  /** What this source is used for, in one line. */
  usedFor: string;
  /** Publisher blocks bots (403/202) — the page must say it was not confirmed from here. */
  restricted?: boolean;
  /** Registered but not yet cited by any published page. Never rendered on /sources/. */
  pending?: boolean;
  retired?: boolean;
};

export const ALL_SOURCES: Source[] = [
  {
    id: 'S-001',
    publisher: 'OpenStreetMap contributors',
    title: 'OpenStreetMap',
    url: 'https://www.openstreetmap.org/copyright',
    licence: 'ODbL 1.0',
    licenceUrl: 'https://opendatacommons.org/licenses/odbl/1-0/',
    accessed: '2026-12-07',
    grade: 'B',
    kind: 'open',
    usedFor: 'Road and path geometry for every route line we draw',
  },
  {
    id: 'S-002',
    pending: true,
    publisher: 'NASA / USGS',
    title: 'SRTM elevation data',
    url: 'https://www.usgs.gov/centers/eros/science/usgs-eros-archive-digital-elevation-shuttle-radar-topography-mission-srtm-1',
    licence: 'Public domain (US Government work)',
    accessed: '2026-12-07',
    grade: 'B',
    kind: 'open',
    usedFor: 'Elevation profiles and climb gradients',
  },
  {
    id: 'S-003',
    publisher: 'Consell de Mallorca',
    title: 'Pla de Vies Ciclistes — 16 signed routes',
    url: 'https://pterritorial.conselldemallorca.es/es/plan-vias-ciclistas',
    licence: 'All rights reserved',
    accessed: '2026-12-07',
    grade: 'A',
    kind: 'official',
    usedFor: 'Mallorca route identity, distance, ascent and the island grade',
  },
  {
    id: 'S-004',
    publisher: 'Fundació Mallorca Turisme',
    title: 'Cycle touring route pages (Consell routes A1–C4)',
    url: 'https://fundaciomallorcaturisme.net/en/what-to-do/sport/cycle-touring',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-07',
    grade: 'A',
    kind: 'official',
    usedFor: 'Per-route pages and publisher-hosted route files for Mallorca',
  },
  {
    id: 'S-005',
    publisher: 'Open-Meteo',
    title: 'Historical weather and climate API',
    url: 'https://open-meteo.com/',
    licence: 'CC BY 4.0 (free tier is non-commercial)',
    licenceUrl: 'https://creativecommons.org/licenses/by/4.0/',
    accessed: '2026-12-07',
    grade: 'B',
    kind: 'open',
    usedFor: 'Monthly riding-weather summaries; must move to a paid plan or MET Norway before advertising',
  },
  {
    id: 'S-006',
    publisher: 'NASA POWER',
    title: 'Climatology data (monthly averages)',
    url: 'https://power.larc.nasa.gov/',
    licence: 'Public domain (US Government work)',
    accessed: '2026-12-07',
    grade: 'B',
    kind: 'open',
    usedFor: 'Modelled monthly temperature, rain and wind where no station record is published',
  },
  {
    id: 'S-007',
    pending: true,
    publisher: 'MET Norway',
    title: 'Locationforecast API',
    url: 'https://api.met.no/',
    licence: 'CC BY 4.0',
    licenceUrl: 'https://creativecommons.org/licenses/by/4.0/',
    accessed: '2026-12-07',
    grade: 'B',
    kind: 'open',
    usedFor: 'Forecast fallback that stays usable if the site becomes commercial',
  },
  {
    id: 'S-008',
    publisher: 'Wikimedia Commons contributors',
    title: 'Photographs, per-file licence',
    url: 'https://commons.wikimedia.org/',
    licence: 'Per file: CC0, CC BY or CC BY-SA only',
    accessed: '2026-12-07',
    grade: 'C',
    kind: 'open',
    usedFor: 'Place photography until the owner’s own library replaces it',
  },
  {
    id: 'S-009',
    publisher: 'Taiwan Bike · Tourism Administration',
    title: 'Cycling Route No. 1 maps and route records',
    url: 'https://taiwanbike.tw/',
    licence: 'Open government data; reuse with attribution',
    accessed: '2026-12-07',
    grade: 'A',
    kind: 'official',
    usedFor: 'Taiwan route identity, distance and supply stations',
  },
  {
    id: 'S-010',
    publisher: 'data.gov.tw',
    title: 'National bikeway and cycling route open data',
    url: 'https://data.gov.tw/dataset/90135',
    licence: 'Open Government Data License v1.0',
    accessed: '2026-12-07',
    grade: 'B',
    kind: 'open',
    usedFor: 'Bikeway geometry and route inventories in Taiwan',
  },
  {
    id: 'S-011',
    publisher: 'Ecovies de Girona · Consorci de les Vies Verdes',
    title: 'Greenways maps and GPX downloads',
    url: 'https://www.ecoviesdegirona.cat/en/downloads',
    licence: 'CC BY-NC-SA 4.0 — non-commercial; link only',
    licenceUrl: 'https://creativecommons.org/licenses/by-nc-sa/4.0/',
    accessed: '2026-12-08',
    grade: 'A',
    kind: 'official',
    usedFor: 'Girona greenway maps, guides and per-route GPX; files stay with the publisher',
  },
  {
    id: 'S-012',
    publisher: 'Transport and Main Roads Queensland',
    title: 'Principal Cycle Network',
    url: 'https://www.tmr.qld.gov.au/travel-and-transport/cycling/principal-cycle-network/view-the-network',
    licence: 'CC BY 3.0 / 4.0 (the record and the service disagree — verify before reuse)',
    accessed: '2026-12-07',
    grade: 'A',
    kind: 'official',
    restricted: true,
    usedFor: 'South East Queensland cycle network context',
  },
  {
    id: 'S-013',
    publisher: 'Catalan Tourist Board',
    title: 'Cycling route brochures (Girona)',
    url: 'https://act.gencat.cat/',
    licence: 'All rights reserved — figures cited, files not hosted',
    accessed: '2026-12-07',
    grade: 'A',
    kind: 'official',
    usedFor: 'Girona route distances and ascents',
  },
  {
    id: 'S-014',
    publisher: 'Ajuntament de Calpe',
    title: 'Calpe Destino Cycling Friendly — route leaflet (R01–R10)',
    url: 'https://www.calpe.es/sites/default/files/descubre_calpe_docs/2023-02/calpe_destino_cycling_friendly.pdf',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-07',
    grade: 'A',
    kind: 'official',
    usedFor: 'Calpe route distances and ascents',
  },
  {
    id: 'S-015',
    pending: true,
    publisher: 'Échappée beta · samuraijon.com',
    title: 'Échappée destination, climb and calendar pages',
    url: 'https://samuraijon.com/echappee/',
    licence: 'Own work',
    accessed: '2026-12-07',
    grade: 'C',
    kind: 'reference',
    usedFor: 'Leads for new places and climbs — never evidence; every fact is re-sourced (REG-08)',
  },
  {
    id: 'S-017',
    publisher: 'AEMET (table compiled on Wikipedia)',
    title: 'Alicante climate normals 1991–2020',
    url: 'https://en.wikipedia.org/wiki/Alicante',
    licence: 'AEMET OpenData, reuse with attribution; table under CC BY-SA 4.0',
    licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0/',
    accessed: '2026-12-07',
    grade: 'B',
    kind: 'official',
    usedFor: 'Monthly station figures for the Calpe brief (Alicante is the nearest published AEMET station)',
  },
  {
    id: 'S-016',
    publisher: 'Wikivoyage contributors',
    title: 'Destination transport and orientation notes',
    url: 'https://en.wikivoyage.org/',
    licence: 'CC BY-SA 4.0',
    licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0/',
    accessed: '2026-12-07',
    grade: 'B',
    kind: 'open',
    usedFor: 'Transfer and orientation notes, flagged as a wiki snapshot',
  },
  {
    id: 'S-018',
    publisher: "Owner's record (StatsHunters share)",
    title: 'Recorded rides — distance, ascent and start point',
    url: 'https://www.statshunters.com/share/de6fff5c82fds',
    licence: 'Own work',
    accessed: '2026-12-08',
    grade: 'B',
    kind: 'official',
    usedFor: "Ride distance, ascent and start point for route cards derived from the owner's own recorded rides",
  },
  {
    id: 'S-019',
    publisher: 'TITSA (Transportes Interurbanos de Tenerife)',
    title: 'Line 343 — Puerto de la Cruz to Tenerife South airport',
    url: 'https://titsa.com/index.php/en/tenerife-by-bus/getting-to-the-airport/tenerife-south-airport/linea-343',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-08',
    grade: 'A',
    kind: 'official',
    usedFor: 'Tenerife airport transfer: line 343 endpoints and 100-minute journey',
  },
  {
    id: 'S-020',
    publisher: 'Guaguas Global (Gran Canaria)',
    title: 'Airport lines — information for tourists',
    url: 'https://guaguasglobal.com/lineas-horarios/informacion-turistica/aeropuerto',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-08',
    grade: 'A',
    kind: 'official',
    usedFor: 'Gran Canaria airport transfer: lines 60/91 to Las Palmas, 66/90 to Maspalomas, fares and times',
  },
  {
    id: 'S-021',
    publisher: 'Intercity Bus Lanzarote (Arrecife Bus)',
    title: 'Line 162 — Arrecife, airport, Puerto del Carmen, Playa Blanca',
    url: 'https://arrecifebus.com/lineas/162-estacion-arrecife-aeropuerto-pto-del-carmen-playa-blanca',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-08',
    grade: 'A',
    kind: 'official',
    usedFor: 'Lanzarote airport transfer: line 162 stop list through the airport and Puerto del Carmen',
  },
  {
    id: 'S-022',
    publisher: 'Aena (Fuerteventura airport)',
    title: 'Getting there by bus',
    url: 'https://www.aena.es/en/fuerteventura/getting-there/bus.html',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-08',
    grade: 'A',
    kind: 'official',
    usedFor: 'Fuerteventura airport transfer: line 10 airport–Puerto del Rosario–Morro Jable',
  },
  {
    id: 'S-023',
    publisher: 'Transportes Insulares La Palma (TILP)',
    title: 'Take the bus — route list',
    url: 'https://www.tilp.es/cogerlaguagua',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-08',
    grade: 'A',
    kind: 'official',
    usedFor: 'La Palma airport transfer: line 500 airport–Santa Cruz, line 200 south to Breña Baja and Fuencaliente',
  },
  {
    id: 'S-024',
    publisher: 'SJ (Swedish state railways)',
    title: 'Stockholm–Linköping services',
    url: 'https://www.sj.se/inspiration-och-kampanjer/strackor/stockholm-linkoping',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-08',
    grade: 'A',
    kind: 'official',
    usedFor: 'Linköping arrival: about 22 daily SJ departures each way Stockholm C–Linköping C',
  },
  {
    id: 'S-025',
    publisher: 'Promotur Turismo de Islas Canarias / ISTAC',
    title: 'Perfil del turista — Canarias e islas 2025 (daily spend without the flight)',
    url: 'https://turismodeislascanarias.com/sites/default/files/2026-03/Promotur_canarias%20e%20islas_2025.pdf',
    licence: 'All rights reserved — figures cited, file not hosted',
    accessed: '2026-12-08',
    grade: 'A',
    kind: 'official',
    usedFor: 'Per-island median and mean daily tourist spend for the five Canary cost bands',
  },
  {
    id: 'S-026',
    publisher: 'HotelsCombined',
    title: 'Linköping hotel prices by month',
    url: 'https://www.hotelscombined.se/Place/Linkoping.htm',
    licence: 'All rights reserved — figures cited',
    accessed: '2026-12-08',
    grade: 'B',
    kind: 'reference',
    usedFor: 'Linköping nightly room rate, June low to August high',
  },
  {
    id: 'S-027',
    publisher: 'Numbeo',
    title: 'Cost of living in Linköping',
    url: 'https://www.numbeo.com/cost-of-living/in/Linkoping',
    licence: 'All rights reserved — figures cited',
    accessed: '2026-12-08',
    grade: 'B',
    kind: 'reference',
    usedFor: 'Linköping meal and coffee prices in the daily cost band',
  },
  {
    id: 'S-028',
    publisher: 'Frankfurter API (ECB reference rates)',
    title: 'ECB euro reference rate, 7 December 2026',
    url: 'https://api.frankfurter.dev/v1/2026-12-07?base=EUR&symbols=SEK',
    licence: 'Open data — ECB reference rates',
    accessed: '2026-12-08',
    grade: 'C',
    kind: 'open',
    usedFor: 'SEK to EUR conversion in the Linköping cost band (11.214 SEK/EUR)',
  },
  {
    id: 'S-029',
    publisher: 'Consell Insular de Menorca',
    title: 'Rutes cicloturistes de Menorca — RC01 route sheet',
    url: 'https://www.menorca.es/documents/documents/10908doc4.pdf',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-08',
    grade: 'A',
    kind: 'official',
    usedFor: "Menorca RC01 Ciutadella–Ferreries published distance (18.74 km)",
  },
  {
    id: 'S-030',
    publisher: 'Menorca tourism',
    title: 'Las mejores rutas en bicicleta de Menorca',
    url: 'https://www.menorca.es/es/Las_mejores_rutas_en_bicicleta_de_Menorca/13405',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-08',
    grade: 'B',
    kind: 'official',
    usedFor: "Menorca stage list, including Es Castell–Sant Lluís (6 km) and the conflicting 16.5 km for RC01",
  },
  {
    id: 'S-031',
    publisher: 'Visit Santa Eulària des Riu',
    title: 'Cycle tourism — the twelve routes',
    url: 'https://visitsantaeulalia.com/en/what-to-do/cycle-tourism',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-08',
    grade: 'B',
    kind: 'official',
    usedFor: "Ibiza R1 Sant Carles (17 km) and R9 Jesús–Ses Feixes (9 km) published distances",
  },
  {
    id: 'S-032',
    publisher: 'Formentera (Consell Insular)',
    title: 'Rutes verdes de Formentera',
    url: 'https://www.formentera.es/ca/explorar/rutes-verdes',
    licence: 'All rights reserved — linked, not hosted',
    accessed: '2026-12-08',
    grade: 'A',
    kind: 'official',
    usedFor: "Formentera route 8 (9.6 km) and route 1 (3.3 km) published distances",
  },

];

export const SOURCES: Source[] = ALL_SOURCES.filter((source) => !source.pending && !source.retired);
export const PENDING_SOURCES: Source[] = ALL_SOURCES.filter((source) => source.pending);

export const sourceById = (id: string): Source | undefined =>
  SOURCES.find((source) => source.id === id);

export const sourceByUrl = (url: string): Source | undefined => {
  const clean = (value: string) => value.replace(/\/$/, '').toLowerCase();
  return SOURCES.find((source) => clean(source.url) === clean(url));
};

/** Licences that may be published on a site that will carry advertising. */
export const LICENCE_ALLOWLIST = [
  /^CC0/i,
  /^CC BY(?!-NC|-ND)/i,
  /^CC BY-SA/i,
  /^public domain/i,
  /^own work/i,
  /^ODbL/i,
  /^permission/i,
];

/** Substrings that disqualify a licence once the site is commercial. */
export const LICENCE_BLOCKLIST = [/NC/i, /ND/i, /non-?commercial/i, /no-?deriv/i, /editorial use/i];
