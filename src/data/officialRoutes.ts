/**
 * Official and open route libraries.
 *
 * These are not our routes. They are public sources a reader can go to, listed so the brief
 * can be checked against the publisher. Some are openly licensed; some are all rights reserved.
 * In every case the file, its accuracy, its availability and its licence stay the publisher's —
 * we link and cite, we do not copy or redraw.
 *
 * Checked 2026-12-06. A link that rots gets removed rather than silently kept.
 */
export type RouteFormat = 'PDF map' | 'GPX' | 'Interactive map' | 'Open data';

export type OfficialRoute = {
  publisher: string;
  name: string;
  url: string;
  note: string;
  licence: string;
  region: 'Taiwan' | 'Spain' | 'Australia' | 'Europe' | 'Global';
  /** Destination ids this source is relevant to. Empty = site-wide reference. */
  destinations: string[];
  format: RouteFormat;
  checked: string;
  /** Publisher returns a bot-blocking status (403/202) to the link audit. */
  restricted?: boolean;
};

export const OFFICIAL_ROUTES: OfficialRoute[] = [
  // Taiwan
  {
    publisher: 'Taiwan Bike · Tourism Administration',
    name: 'Cycling Route No. 1 travel maps (PDF)',
    url: 'https://taiwanbike.tw/data/download/The%20Travel%20Maps%20of%20the%20Cycling%20Route%20No.1_en.pdf',
    note: 'The official map booklet for the 960.8 km round-island route and its branch routes, with supply stations marked.',
    licence: 'Open government data; reuse permitted with attribution (taiwanbike.tw open-data declaration)',
    region: 'Taiwan',
    destinations: ['taiwan'],
    format: 'PDF map',
    checked: '2026-12-06',
  },
  {
    publisher: 'Taiwan Bike · Tourism Administration',
    name: 'Cycling Route No. 1 (interactive)',
    url: 'https://taiwanbike.tw/en/bikeRoute/search/110000001001',
    note: 'Route record with the interactive map, rental stations and certified supply stations. No working official GPX is published at present; the portal’s FAQ points at a retired 2021 site.',
    licence: 'Open government data; reuse permitted with attribution',
    region: 'Taiwan',
    destinations: ['taiwan'],
    format: 'Interactive map',
    checked: '2026-12-06',
  },
  {
    publisher: 'Tourism Administration · data.gov.tw',
    name: 'Cycling route open data',
    url: 'https://data.gov.tw/dataset/41652',
    note: 'Machine-readable route data (route ID, geometry, class, length, branches) in XML/JSON. Covers national scenic-area bikeways, not every county road.',
    licence: 'Open Government Data License v1.0',
    region: 'Taiwan',
    destinations: ['taiwan'],
    format: 'Open data',
    checked: '2026-12-06',
  },
  {
    publisher: 'National Land Management Agency · data.gov.tw',
    name: 'National bikeway dataset',
    url: 'https://data.gov.tw/dataset/90135',
    note: 'Nationwide bikeway inventory (CSV/JSON/ZIP) with name, start/end description, county, length and coordinates. The honest base layer for drawing Taiwanese routes.',
    licence: 'Open Government Data License v1.0',
    region: 'Taiwan',
    destinations: ['taiwan'],
    format: 'Open data',
    checked: '2026-12-06',
  },

  // Spain — national
  {
    publisher: 'Spain by Bike · Ministry of Transport',
    name: 'National cycling routes and GPX',
    url: 'https://www.spainbybike.es/en/',
    note: 'State aggregator of routes promoted by public bodies (Vías Verdes, Caminos Naturales, EuroVelo, Pirinexus and others), with a per-route GPX download and a disclaimer that the ministry does not maintain the routes or guarantee their condition.',
    licence: 'No reuse licence published; linked only. Treat as all rights reserved and ask the publisher before reusing files.',
    region: 'Spain',
    destinations: ['mallorca', 'girona'],
    format: 'GPX',
    checked: '2026-12-06',
  },
  {
    publisher: 'Turespaña · spain.info',
    name: 'Cicloturismo en España (PDF)',
    url: 'https://www.spain.info/export/sites/segtur/.content/Folletos/folletos/Cicloturismo_ES.pdf',
    note: 'National cycle-tourism brochure: Vías Verdes, cycle-friendly cities including Palma, and long-distance routes.',
    licence: '© Turespaña. All rights reserved; reproduction requires written permission.',
    region: 'Spain',
    destinations: ['mallorca', 'girona'],
    format: 'PDF map',
    checked: '2026-12-06',
  },

  // Mallorca
  {
    publisher: 'Consell de Mallorca',
    name: 'Pla de Vies Ciclistes (16 signed routes)',
    url: 'https://pterritorial.conselldemallorca.es/es/plan-vias-ciclistas',
    note: 'The island’s signed cycle-route plan, with numbered 1:150,000 cartography sheets (for example route A1, 84.2 km). PDF only; no GPX or interactive viewer found.',
    licence: '© Consell de Mallorca. All rights reserved.',
    region: 'Spain',
    destinations: ['mallorca'],
    format: 'PDF map',
    checked: '2026-12-06',
  },
  {
    publisher: 'Ajuntament de Palma',
    name: 'Cycle lanes and bike parking map (PDF)',
    url: 'https://www.mobipalma.mobi/wp-content/uploads/2023/06/2023-06-05-Carriles-Bici-Plano-para-WEB.pdf',
    note: 'City cycle network and bike parking. Useful for getting out of Palma; no route GPX.',
    licence: 'No reuse licence published; linked only.',
    region: 'Spain',
    destinations: ['mallorca'],
    format: 'PDF map',
    checked: '2026-12-06',
  },

  // Girona
  {
    publisher: 'Ecovies de Girona · Consorci de les Vies Verdes',
    name: 'Greenways maps and GPX downloads',
    url: 'https://www.ecoviesdegirona.cat/en/downloads',
    note: 'The consortium’s official downloads: PDF maps and guides for the Girona greenways (Carrilet I and II, Ferro i Carbó, Pirinexus), plus a GPX download on each route sheet. No form or login.',
    licence: 'CC BY-NC-SA 4.0 — attribution, non-commercial, share-alike. The consortium’s terms note that commercial use and derivative works need permission.',
    region: 'Spain',
    destinations: ['girona'],
    format: 'GPX',
    checked: '2026-12-08',
  },
  {
    publisher: 'Ajuntament de Girona',
    name: 'City cycle routes',
    url: 'https://web.girona.cat/mobilitat/bicicletes/rutes',
    note: 'Council route table with distance and start/end for day rides from the city, plus one council-hosted PDF. Other routes link out to third-party apps.',
    licence: 'Reuse within the site’s Creative Commons terms; the exact version is not stated.',
    region: 'Spain',
    destinations: ['girona'],
    format: 'PDF map',
    checked: '2026-12-06',
  },

  // Calpe
  {
    publisher: 'Ajuntament de Calpe · Tourist Info',
    name: 'Calpe Destino Cycling Friendly — R01–R10',
    url: 'https://www.calpe.es/sites/default/files/descubre_calpe_docs/2023-02/calpe_destino_cycling_friendly.pdf',
    note: 'Ten signed routes from Calpe, each with the publisher’s distance, ascent and difficulty: bike lanes to the Peñón, Coll de Rates, Vall de Laguar, Tudons, Bèrnia, Oltà, Dénia–Cumbre del Sol, Rates–Bèrnia, La Rosina and Corralets. One route page links a Wikiloc trace; the leaflet is all rights reserved.',
    licence: '© Ajuntament de Calpe. All rights reserved; linked, not hosted.',
    region: 'Spain',
    destinations: ['calpe'],
    format: 'PDF map',
    checked: '2026-12-07',
  },

  // South East Queensland
  {
    publisher: 'Transport and Main Roads Queensland',
    name: 'Principal Cycle Network — SEQ maps (PDF)',
    url: 'https://www.tmr.qld.gov.au/travel-and-transport/cycling/principal-cycle-network/view-the-network',
    note: 'Per-council principal cycle network maps for Brisbane, Gold Coast and Sunshine Coast (large PDFs), plus SEQ priority route maps. No GPX.',
    licence: 'State of Queensland. The open-data record says CC BY 3.0; the live ArcGIS service says CC BY 4.0 — verify before reuse.',
    region: 'Australia',
    destinations: ['south-east-queensland'],
    format: 'PDF map',
    checked: '2026-12-06',
    restricted: true,
  },
  {
    publisher: 'Queensland Open Data · TMR',
    name: 'Principal cycle network (SHP/KML/GPKG)',
    url: 'https://www.data.qld.gov.au/dataset/principal-cycle-network-queensland',
    note: 'Statewide principal cycle network as spatial data, last updated March 2024. The dataset a planner would use, not a rideable GPX.',
    licence: 'CC BY 3.0 [Open Data] per the dataset record; the ArcGIS service states CC BY 4.0.',
    region: 'Australia',
    destinations: ['south-east-queensland'],
    format: 'Open data',
    checked: '2026-12-06',
    restricted: true,
  },
  {
    publisher: 'Brisbane City Council · Queensland Open Data',
    name: 'Bikeway sections',
    url: 'https://www.data.qld.gov.au/dataset/bikeway-sections',
    note: 'Brisbane’s bikeway network as an open spatial layer (about 8,000 records, updated quarterly).',
    licence: 'CC BY 4.0 per the Queensland Open Data record; the council’s own portal labels it a custom licence.',
    region: 'Australia',
    destinations: ['south-east-queensland'],
    format: 'Open data',
    checked: '2026-12-06',
    restricted: true,
  },
  {
    publisher: 'City of Gold Coast',
    name: 'Gold Coast Cycling Guide (PDF)',
    url: 'https://www.goldcoast.qld.gov.au/files/sharedassets/public/v/4/pdfs/brochures-amp-factsheets/gc-cycle-guide-full-version.pdf',
    note: 'Council cycling guide with area maps for the coast and hinterland.',
    licence: '© Council of the City of Gold Coast; no reuse licence stated.',
    region: 'Australia',
    destinations: ['south-east-queensland'],
    format: 'PDF map',
    checked: '2026-12-06',
  },
  {
    publisher: 'Sunshine Coast Council',
    name: 'Active travel maps (PDF)',
    url: 'https://www.sunshinecoast.qld.gov.au/routes',
    note: 'Section-by-section active travel maps from Peregian Springs to Pelican Waters, plus a hinterland map app. The council notes the routes are suggestions and accepts no responsibility for out-of-date data.',
    licence: '© Sunshine Coast Regional Council; no reuse licence stated.',
    region: 'Australia',
    destinations: ['south-east-queensland'],
    format: 'PDF map',
    checked: '2026-12-06',
  },
];

/** Sources relevant to one destination, for the brief's "official routes" block. */
export const routesFor = (destination: string) =>
  OFFICIAL_ROUTES.filter((route) => route.destinations.includes(destination));
