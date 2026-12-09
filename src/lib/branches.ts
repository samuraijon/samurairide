/**
 * The eight branches of the handbook.
 *
 * Every branch is one dataset family and one question (PLAN-V4.md §3). This file
 * carries only what the repository actually holds: chart ids from `data/charts.csv`,
 * derived-table ids from `data/register.csv`, and gaps named in
 * `docs/analysis/catalogue-status.md`. A branch with no chart says so; it does not
 * borrow a number from another branch to look finished.
 */

export interface HeldTable {
  id: string;
  name: string;
  note: string;
}

export interface BranchChart {
  id: string;
  title: string;
  href: string;
}

export interface BranchPageLink {
  label: string;
  href: string;
}

export interface Branch {
  number: number;
  slug: string;
  name: string;
  question: string;
  /** 'charts' = at least one published chart; 'datasets' = held tables, no chart yet; 'blocked' = nothing held. */
  status: 'charts' | 'datasets' | 'blocked';
  covers: string[];
  held: HeldTable[];
  charts: BranchChart[];
  pages: BranchPageLink[];
  gaps: string[];
  nextStep: string;
  absurd?: string;
}

export const branches: Branch[] = [
  {
    number: 1,
    slug: 'machine',
    name: 'Machine',
    question: 'What are we actually riding, and does the machine fit the rider?',
    status: 'blocked',
    covers: [
      'Bicycle types, frames and materials',
      'Components, wheels and tyres, gearing, brakes',
      'Geometry and fit',
      'Maintenance and e-bikes',
    ],
    held: [],
    charts: [],
    pages: [],
    gaps: [
      'No geometry dataset is held: stack–reach (study F2) needs a bounded harvest or an API licence.',
      'Bike Book (CC BY-SA, ~67,360 bikes) has been identified but not ingested, so price and mass cannot be plotted.',
      'Price vs mass (F1) is blocked by the same missing table — the Kit Index holds prices, nothing holds mass.',
    ],
    nextStep:
      'Acquire one geometry source under a stated cap (2,000 models, numeric facts only, one source URL per row), then draw stack–reach by category before attempting any market claim (§7.4).',
  },
  {
    number: 2,
    slug: 'kit',
    name: 'Kit',
    question: 'What do the pros wear, who makes it, and how long does a deal last?',
    status: 'charts',
    covers: [
      'Apparel, helmets, shoes and eyewear',
      'Visibility and protective standards',
      'Clothing suppliers, contracts and colours',
    ],
    held: [
      {
        id: 'DT-004',
        name: 'Kit Index tables',
        note: '543 rows across 9 tables: brands, 2026 suppliers, colour spans, deals, shop censuses, ownership.',
      },
      {
        id: 'DT-006',
        name: 'Kit Index tables, second pass',
        note: '317 rows across 13 tables: teams, women’s timelines, verification records, tag legends.',
      },
      {
        id: 'DT-022',
        name: 'Brand profiles',
        note: '298 brands with country, founding year, owner group and team-seasons supplied. 297 have a country, 40 a founding year, 24 an owner group.',
      },
      {
        id: 'DT-002',
        name: 'Measured jersey palettes',
        note: '103 Wikimedia jersey graphics, one dominant hex and area share each, every file free-licensed.',
      },
      {
        id: 'DT-005',
        name: 'Kit image archive',
        note: '6 archived images with 48 palette measurements — the archive stores the file before measuring it.',
      },
      {
        id: 'DT-028',
        name: 'Team sponsors by season',
        note: '122 dated sponsor statements across 54 Wikidata team items, 2000–2026. 76 are open-ended; 91 statements had no start date and are excluded.',
      },
      {
        id: 'DT-032',
        name: 'Team kit atlas',
        note: '206 team-seasons across 168 teams from free-licensed Commons jersey graphics, joined to six Wikipedias for the manufacturer. 136 dated, 38 with a maker.',
      },
    ],
    charts: [
      { id: 'CH-004', title: 'How long does a kit deal last?', href: '/charts/kit-deals/' },
      { id: 'CH-005', title: 'Colour of the peloton, 2010–2026', href: '/charts/kit-colours/' },
      { id: 'CH-012', title: 'Where kit brands come from', href: '/charts/brand-origins/' },
      { id: 'CH-013', title: 'How old kit brands are', href: '/charts/brand-age/' },
      { id: 'CH-014', title: 'Who owns kit brands', href: '/charts/brand-ownership/' },
      { id: 'CH-019', title: 'Do teams carry more sponsors than before?', href: '/charts/team-sponsors/' },
      { id: 'CH-020', title: 'How often do sponsors join and leave?', href: '/charts/sponsor-churn/' },
      { id: 'CH-025', title: 'The kit atlas: 168 teams, 206 kits', href: '/charts/kit-atlas/' },
    ],
    pages: [],
    gaps: [
      'The Kit Index markdown export carried prose and empty tables; K1–K7 rows had to be extracted from the artefact separately, and a structured export is still the clean route (CA-006).',
      'Kit sponsors (F4) needs a dated supplier mapping per season; the held supplier tables are a single-season snapshot.',
      'The Wikimedia kit atlas (DT-032) is wider in teams but short in seasons: 168 teams, 206 team-seasons, one women\'s team, and a bicycle maker in 38 rows. It cannot stand in for a dated supplier contract.',
      'The image archive holds 6 measured images against 298 brands (GR-002) — Commons rate-limits the crawl.',
    ],
    nextStep:
      'Obtain the Kit Index’s structured export, then date the supplier mapping by season so sponsorship and supplier churn become chartable alongside deal survival.',
  },
  {
    number: 3,
    slug: 'rider',
    name: 'Rider',
    question: 'What does a rider’s body and career actually do?',
    status: 'datasets',
    covers: [
      'Physiology, training and nutrition',
      'Psychology and ageing',
      'Women’s physiology and para-athletes',
    ],
    held: [
      {
        id: 'DT-011',
        name: 'Rider careers',
        note: '51,861 riders identified by (name, country), 3,335,367 road results 2010–2020. A career table, not a physiology one.',
      },
    ],
    charts: [],
    pages: [],
    gaps: [
      'No physiology dataset is held: GoldenCheetah OpenData (CC0, 6,613 athletes, 2.6 M activities, no GPS) has been identified, not acquired — it blocks H1 power–duration, H2 durability and H3 TT pacing.',
      'SPort DB 2.0 (respiratory rate, H4) needs its schema and licence verified before ingest.',
      'MMASH is small-n and daily-scale; it cannot carry a population claim.',
    ],
    nextStep:
      'Acquire GoldenCheetah OpenData and draw the power–duration curve with a stated CP/W′ fit and percentile bands. Until that file is held, this branch has a career table and no physiology chart.',
  },
  {
    number: 4,
    slug: 'racing-events',
    name: 'Racing & events',
    question: 'Who wins, how fast, and what does the route do to the result?',
    status: 'charts',
    covers: [
      'Disciplines and UCI racing',
      'Mass participation: gran fondos, cyclosportives, audax and randonnée',
      'Results, careers and parcours',
    ],
    held: [
      {
        id: 'DT-001',
        name: 'Tour de France winners',
        note: '98 editions, 1903–2026, with as-ran distance, time, age and nationality.',
      },
      {
        id: 'DT-003',
        name: 'Pro race corpus',
        note: '8,094 editions 2017–2023, 6,378 with a winner time, joined to course rows.',
      },
      {
        id: 'DT-007',
        name: 'UCI race-years',
        note: '9,749 race-years 2010–2020 with ranked rows and the winning rider.',
      },
      {
        id: 'DT-010',
        name: 'Home wins by class',
        note: '28 UCI classes across 6,925 race-years, with Wilson intervals.',
      },
      {
        id: 'DT-016',
        name: 'Route census',
        note: '8,092 routes with distance, ascent, bounding box and centroid.',
      },
      {
        id: 'DT-017',
        name: 'Route geometry census',
        note: '8,092 simplified lines, each measured against its own trace; 0 tolerance failures.',
      },
      {
        id: 'DT-018',
        name: 'Edition dates',
        note: '6,394 editions placed in the calendar, 2017-04-01 to 2022-10-31.',
      },
      {
        id: 'DT-020',
        name: 'Pre-2010 top tens',
        note: '4,868 placings across 513 editions, 1900–2009: the five monuments plus 22 women’s editions. Top-ten ceiling, not a full field.',
      },
      {
        id: 'DT-024',
        name: 'Giro and Vuelta winners',
        note: '188 editions, 1909–2025, with as-ran distance and winning time from Wikipedia: 108 Giro (one decided by team classification) and 80 Vuelta; 187 usable for the speed chart.',
      },
      {
        id: 'DT-025',
        name: 'Grand-tour speed by decade',
        note: '36 race-decades from 285 editions, 1900s–2020s: p10, p25, median, p75 and p90 of winning speed per race and decade.',
      },
      {
        id: 'DT-026',
        name: 'Route gradient census',
        note: '8,080 of 8,092 GPX routes measured from their own trace: climbed per km, share of distance at 4/6/8/10%, steepest 1 km and 5 km. A census, not a sample.',
      },
      {
        id: 'DT-027',
        name: 'Gradient and winning speed',
        note: '5,791 editions joined to their own route gradient: every edition name matched its GPX file exactly, none imputed.',
      },
      {
        id: 'DT-030',
        name: 'Mass-participation field sizes',
        note: '13 sportives and gran fondos checked by hand; 9 publish a citable number, from 1,200 to 35,000. Six figures are official, three secondary; the measure differs by event.',
      },
    ],
    charts: [
      { id: 'CH-001', title: 'Winning speed and route length, 1903–2026', href: '/charts/speed/' },
      { id: 'CH-002', title: 'How old Tour winners are', href: '/charts/age/' },
      { id: 'CH-003', title: 'How long Tour winners keep winning', href: '/charts/winners/' },
      { id: 'CH-006', title: 'The published speed plateau, and the Tour since 2008', href: '/charts/speed-era/' },
      { id: 'CH-007', title: 'Do locals win local races?', href: '/charts/home-wins/' },
      { id: 'CH-008', title: 'How long does a road career last?', href: '/charts/rider-survival/' },
      { id: 'CH-010', title: 'Does a longer race mean a slower winner?', href: '/charts/course-speed/' },
      { id: 'CH-015', title: 'Three grand tours, three winning speeds', href: '/charts/grand-tours/' },
      { id: 'CH-016', title: 'Three grand tours, three decades of speed', href: '/charts/decade-speed/' },
      { id: 'CH-017', title: 'What does gradient do to winning speed?', href: '/charts/gradient-speed/' },
      { id: 'CH-018', title: 'One race, one gradient, one speed', href: '/charts/race-gradient/' },
      { id: 'CH-022', title: 'How big is a gran fondo field?', href: '/charts/sportive-fields/' },
    ],
    pages: [
      { label: 'The corpus table (appendix)', href: '/appendix/corpus/' },
      { label: 'Pre-2010 coverage', href: '/appendix/pre-2010/' },
      { label: 'Every race title and edition', href: '/races/' },
      { label: 'Where the routes are', href: '/map/' },
    ],
    gaps: [
      'Pre-2010 placements are held at top-ten depth only (DT-020): 4,868 placings from 513 editions, with the field beyond tenth simply absent from the source. The women’s record is 22 editions — enough for a winners list, not a decade trend.',
      'The UCI deposit has no stage or date field and no starters — only finishers are ranked, so a DNF hazard cannot be estimated (B4).',
      'Mass participation is held as 13 hand-checked events with field sizes, not as a route layer: 6 offer an official GPX, but every one is a free download with no stated redistribution licence, so no sportive geometry is published. Participation by age, sex or home town is not published by any organiser checked.',
    ],
    nextStep:
      'Ask each organiser for written permission to publish its route file, starting with the six that offer one, and measure the 2% test between the file and the stated distance before any route page is built.',
    absurd:
      'The slowest Tour (1924) averaged 23.97 km/h. The fastest (2026) averaged 43.89 — the 1924 winner covered 55% of the distance per hour that the 2026 winner did.',
  },
  {
    number: 5,
    slug: 'places-routes-touring',
    name: 'Places, routes & touring',
    question: 'Where does cycling happen, and what is the ground doing underneath it?',
    status: 'charts',
    covers: [
      'Infrastructure, transport and terrain',
      'Weather, climate and air quality',
      'Cyclotourism, bike-share and long-distance routes',
    ],
    held: [
      {
        id: 'DT-012',
        name: 'Sampled route geometry',
        note: '203 routes (every 40th member), distance and ascent, geometry_source marked community.',
      },
      {
        id: 'DT-013',
        name: 'Route elevation profiles',
        note: '203 routes resampled to 101 points, median 1,036 m of climbing per 100 km.',
      },
      {
        id: 'DT-015',
        name: 'Steepest kilometre',
        note: '201 routes, steepest 1 km window: median 7.14%, p90 11.14%, max 17.6%.',
      },
      {
        id: 'DT-016',
        name: 'Route census',
        note: '8,092 routes, 2017–2023, the same table the map and the race pages rest on.',
      },
      {
        id: 'DT-029',
        name: 'EuroVelo route geometry',
        note: '17 routes (EV1–EV15, EV17, EV19) from OpenStreetMap relations: 76,599 km measured on the full geometry, drawn on a map of Europe in five levels of detail. ODbL, kept as its own share-alike artefact.',
      },
      {
        id: 'DT-033',
        name: 'EuroVelo terrain profile',
        note: 'Climbing, descent and highest point per route, sampled every 400 m from a free DEM; a stated lower bound.',
      },
    ],
    charts: [
      { id: 'CH-009', title: 'How much does a race route climb?', href: '/charts/route-profiles/' },
      { id: 'CH-011', title: 'What is the steepest kilometre on a race route?', href: '/charts/route-steepest/' },
      { id: 'CH-021', title: 'Where the EuroVelo routes run', href: '/charts/eurovelo/' },
      { id: 'CH-024', title: 'How much does each EuroVelo route climb?', href: '/charts/eurovelo/' },
    ],
    pages: [{ label: 'The route map', href: '/map/' }],
    gaps: [
      'EuroVelo geometry is held, but development status is not: the mapped network is 76,599 km across 17 routes, and no line yet says how much of a route is built, on-road or still planned (I1). Cycleway km (I2) is unbuilt.',
      'The 24 destination route brochures were lost with the previous build; month-suitability (I3) has no rows.',
      'A DEM is now joined to the EuroVelo lines only (DT-033); the 8,092 race routes have their own ascent from GPX, and no climate overlay exists.',
    ],
    nextStep:
      'Fetch the ECF development status per section and join it to the OSM geometry by route and country, then plot mapped km against developed km — the comparison the network map cannot make yet.',
  },
  {
    number: 6,
    slug: 'safety-law-harm',
    name: 'Safety, law & harm',
    question: 'How dangerous is cycling, and who bears the harm?',
    status: 'blocked',
    covers: ['Crashes and injuries', 'Helmet law, access and liability', 'Race safety, sanctions and governance'],
    held: [],
    charts: [],
    pages: [],
    gaps: [
      'No casualty dataset is held: STATS19 (OGL), FARS, CARE, IRTAD and NEISS are registered as targets, not acquisitions.',
      'Casualties per billion km (G3) needs both a casualty count and distance travelled by the population — neither is held.',
      'Crash typology and DNF cause (G2) need cause coding that neither the results deposit nor the UCI tables carry.',
    ],
    nextStep:
      'Acquire one national casualty dataset with an exposure denominator (STATS19 is the cleanest) and publish the denominator beside the count before drawing any comparison.',
  },
  {
    number: 7,
    slug: 'culture-history',
    name: 'Culture & history',
    question: 'How did cycling become this?',
    status: 'charts',
    covers: ['History of the bicycle and of racing', 'Icons, media and fandom', 'Language and art'],
    held: [
      {
        id: 'DT-031',
        name: 'Wikipedia cycling corpus shape',
        note: '7,304 English Wikipedia articles in 1,200 categories to depth 3: 76.7 MB of wikitext, median 5,067 bytes, top 10% of pages holding 48.1% of the text. A census of the record, not of the sport.',
      },
    ],
    charts: [
      { id: 'CH-023', title: 'What the Wikipedia cycling corpus is made of', href: '/charts/wiki-corpus/' },
    ],
    pages: [],
    gaps: [
      'The only culture data held is a census of Wikipedia: it measures how much is written about cycling, not what happened. No history dataset, no media index and no language corpus is held.',
      'Wikipedia pageviews and Google Ngrams are open and identified; neither has been fetched, so no attention or word-adoption series exists.',
      'Smithsonian CC0 and Library of Congress collections are named as sources, not ingested.',
    ],
    nextStep:
      'Freeze a term list first (PLAN-GRAPHS §5 requires it before a trend is read), then fetch pageviews and Ngrams and plot adoption with the corpus bias stated.',
  },
  {
    number: 8,
    slug: 'economy-industry',
    name: 'Economy & industry',
    question: 'Where does the money in cycling actually go?',
    status: 'datasets',
    covers: ['Market size, trade and manufacturing', 'Team budgets and sponsorship', 'Tourism value'],
    held: [
      {
        id: 'SRC-005',
        name: 'Tour Racing Ltd (Ineos Grenadiers) FY2025 accounts',
        note: 'Companies House filing: £47.47 M turnover, 35 staff, unqualified audit. One team-year, not a market.',
      },
    ],
    charts: [],
    pages: [],
    gaps: [
      'One team-year is held; E4 team budgets needs an NBB XBRL parser and a per-season legal-entity map before any cross-team comparison.',
      'Prize schedules (E1–E3) are published as PDFs per race and are not held for either field.',
      'UN Comtrade, Eurostat and OEC trade data are named in the register by branch but not fetched, and team filings for UAE-, Bahrain- and China-registered teams are invisible — any average would be biased toward European structures.',
    ],
    nextStep:
      'Parse the Belgian NBB filings for the teams registered there and join them to a season-level entity map; report coverage per team rather than averaging over it.',
  },
];

export const branchBySlug = new Map(branches.map((b) => [b.slug, b]));
