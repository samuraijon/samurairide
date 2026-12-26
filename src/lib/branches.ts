/**
 * The eight branches of the handbook.
 *
 * Every branch is one dataset family and one question (PLAN-V4.md §3). This file
 * carries only what the repository actually holds: chart ids from `data/charts.csv`,
 * derived-table ids from `data/register.csv`, and gaps named in
 * `docs/analysis/catalogue-status.md`. A branch with no chart says so; it does not
 * borrow a number from another branch to look finished.
 */

import h4Results from '../../analysis/respiratory-rate/results.json';
import durabilityResults from '../../analysis/durability/results.json';
import ttResults from '../../analysis/tt-pacing/results.json';
import kitDealResults from '../../analysis/kit-deals/results.json';
import steepResults from '../../analysis/route-steepest/results.json';
import prizeResults from '../../analysis/tour-prizes/results.json';
import bikeChangeResults from '../../analysis/bike-change/results.json';
import ngramCycling from '../../data/derived/ngram-cycling.json';

const h4F = h4Results.figures;
const durabilityF = durabilityResults.figures;
const ttF = ttResults.figures;
const kitDealF = kitDealResults.figures;
const steepF = steepResults.figures;
const prizeF = prizeResults.figures;
const bikeChangeF = bikeChangeResults.figures;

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
    status: 'charts',
    covers: [
      'Bicycle types, frames and materials',
      'Components, wheels and tyres, gearing, brakes',
      'Geometry and fit',
      'Maintenance and e-bikes',
    ],
    held: [
      {
        id: 'DT-034',
        name: 'Bike fit density by category',
        note: '139 cells of 20 mm stack and reach; 59,919 published road and gravel sizes from 55,618 models. Bike Book, CC BY-SA 4.0.',
      },
      {
        id: 'DT-035',
        name: 'Widest factory tyre by model year',
        note: '144 year-category rows, 1993–2026, from 41,410 models. Median, p25 and p75 of the widest tyre on each model. Bike Book, CC BY-SA 4.0.',
      },
      {
        id: 'DT-038',
        name: 'Median US list price by model year',
        note: '92 year-category rows, 2010–2026, from 26,096 priced model-years in USD. Median, p25 and p75. Bike Book, CC BY-SA 4.0.',
      },
      {
        id: 'DT-050',
        name: 'All-bike geometry bins',
        note: '338 bins of 20 mm stack and reach across six categories: 127,979 pedal-bike sizes carry both, 117,176 fall inside the grid. Bike Book, CC BY-SA 4.0.',
      },
      {
        id: 'DT-051',
        name: 'Groupset price ladder',
        note: '32 groupset series, 12,794 priced model-years, 2015–2026. Median, p25 and p75 USD list price for complete pedal bikes. Bike Book, CC BY-SA 4.0.',
      },
      {
        id: 'DT-052',
        name: 'Bike weight against price',
        note: '86 rows; 7,224 model-years carry both a total weight in kg and a USD list price, 38.1% of the priced catalogue. Bike Book, CC BY-SA 4.0.',
      },
      {
        id: 'DT-053',
        name: 'How the modern bike changed, 2012–2026',
        note: '15 year rows, 69,456 pedal-bike model-years: brake, material, gear and wheel shares, each on its own recorded denominator. Bike Book, CC BY-SA 4.0.',
      },
      {
        id: 'DT-054',
        name: 'Same-model bike price index',
        note: '761 model groups with a price in four or more years; 4,828 group-years. Chained so only groups priced in both years of a link enter it. 2010 = 100, 127.2 in 2025. Bike Book, CC BY-SA 4.0.',
      },
      {
        id: 'DT-055',
        name: 'E-bike share of model-years',
        note: '105 rows over 88,777 model-years, 2012–2026: 62,075 pedal and 13,896 e-bike models. The all-bike share rose from 1.2% to 33.0% by 2025. Bike Book, CC BY-SA 4.0.',
      },
      {
        id: 'DT-056',
        name: 'Like-for-like price gap by feature',
        note: 'Five features compared inside 220 category-year cells with at least 5 models a side: carbon 345%, 12-speed 329%, hydraulic disc 289%, electronic 284%, 700c 110%. A catalogue contrast, not a causal effect. Bike Book, CC BY-SA 4.0.',
      },
    ],
    charts: [
      { id: 'CH-026', title: 'Stack and reach by category', href: '/charts/bike-fit/' },
      { id: 'CH-027', title: 'Widest factory tyre by model year', href: '/charts/tyre-width/' },
      { id: 'CH-030', title: 'What does a bike cost?', href: '/charts/bike-prices/' },
      { id: 'CH-042', title: 'Every bike in the catalogue, drawn by its shape', href: '/charts/bike-geometry/' },
      { id: 'CH-043', title: 'What a groupset costs', href: '/charts/groupset-price/' },
      { id: 'CH-044', title: 'What a bike weighs against its price', href: '/charts/bike-weight/' },
      { id: 'CH-045', title: 'How the modern bike changed', href: '/charts/bike-change/' },
      { id: 'CH-046', title: 'What one model costs over time', href: '/charts/price-index/' },
      { id: 'CH-047', title: 'The rise of the e-bike', href: '/charts/ebike-share/' },
      { id: 'CH-048', title: 'What a feature adds to a bike price', href: '/charts/price-gap/' },
      { id: 'CH-079', title: 'How many gears does each bike category carry?', href: '/charts/bike-gears/' },
      { id: 'CH-080', title: 'Do e-bikes cost more per kilogram?', href: '/charts/ebike-value/' },
    ],
    pages: [],
    gaps: [
      'Price vs mass (F1) is now partly answerable: 7,224 USD-priced model-years carry a published total weight, but that is 38% of the priced catalogue, so the chart covers a subset and the weight is a maker figure, not a measured build.',
      'E-bikes are charted separately (CH-047, CH-080) because the pedal-bike series exclude them by propulsion; framesets are not charted at all.',
      'No rider or sales data: the catalogue says what was published, not what was bought.',
    ],
    nextStep:
      'Add framesets and e-bike models to the weight table, and join geometry to frame material and price so a fit question can be tested against the machine.',
    absurd:
      `Carbon is not the catalogue default: across the Bike Book years, carbon frames sit on a median ${bikeChangeF.carbon_pct_median.formatted}% of new models against ${bikeChangeF.aluminum_pct_median.formatted}% aluminium.`,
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
        id: 'DT-045',
        name: 'Founding years matched to Wikidata',
        note: '17 of the 258 undated brands dated from an exact-name Wikidata inception statement; 337 candidates reviewed and 2 rejected by hand.',
      },
      {
        id: 'DT-002',
        name: 'Measured jersey palettes',
        note: '103 Wikimedia jersey graphics, one dominant hex and area share each, every file free-licensed.',
      },
      {
        id: 'DT-005',
        name: 'Kit image archive',
        note: '6971 archived images with 55,706 palette measurements — the archive stores the file before measuring it.',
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
      {
        id: 'DT-065',
        name: 'Kit suppliers by country',
        note: '24 clothing suppliers dressing 35 teams in the 2026 peloton, from 12 countries: Italy 8 suppliers and 13 teams. Each supplier takes its brand’s recorded country.',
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
      { id: 'CH-057', title: 'Where the peloton gets its kit', href: '/charts/kit-supplier-country/' },
      { id: 'CH-085', title: 'Do women’s teams get fewer kit suppliers?', href: '/charts/women-suppliers/' },
    ],
    pages: [],
    gaps: [
      'The Kit Index markdown export carried prose and empty tables; K1–K7 rows had to be extracted from the artefact separately, and a structured export is still the clean route (CA-006).',
      'Kit sponsors (F4) needs a dated supplier mapping per season; the held supplier tables are a single-season snapshot.',
      'The Wikimedia kit atlas (DT-032) is wider in teams but short in seasons: 168 teams, 206 team-seasons, one women\'s team, and a bicycle maker in 38 rows. It cannot stand in for a dated supplier contract.',
      'The image archive holds 6971 measured images against 298 brands (GR-002); the crawl is automated, but coverage is still not a full team-season record.',
    ],
    nextStep:
      'Obtain the Kit Index’s structured export, then date the supplier mapping by season so sponsorship and supplier churn become chartable alongside deal survival.',
    absurd:
      `A cycling clothing contract is a short thing: half of the ${kitDealF.headline.formatted} traced kit deals are over within three years.`,
  },
  {
    number: 3,
    slug: 'rider',
    name: 'Rider',
    question: 'What does a rider’s body and career actually do?',
    status: 'charts',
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
      {
        id: 'DT-040',
        name: 'Rider power profile by duration',
        note: '5 durations, 612–626 riders per point, from a 300,448-activity shard of GoldenCheetah OpenData. Median and p10–p90 of each rider’s best W/kg. CC0.',
      },
      {
        id: 'DT-060',
        name: 'Ranked riders and winners by season',
        note: '11 seasons, 2010–2020: 51,861 ranked riders by (name, country), 7,534 of whom won at least once. A rank-1 row is a win in the races the deposit carries.',
      },
      {
        id: 'DT-061',
        name: 'Peloton age by season',
        note: '3,332,678 ranked finishes with a usable age, 2010–2020. Median age 25 in 2010–16 and 24 in 2017–19. The deposit’s age is age at extraction, so it is corrected to the season.',
      },
      {
        id: 'DT-062',
        name: 'Career length by age at first win',
        note: '51,861 riders in the 2010–2020 window: first win at 23 or younger (4,757), at 24 or older (2,759), never (44,327). Median career 5, 7 and 1 seasons.',
      },
      {
        id: 'DT-066',
        name: 'Road riders per million people',
        note: '108 countries from 388,773 ranked 2019 road rows, over World Bank population: Luxembourg 143.6 per million, Belgium 71.5, Estonia 66.3, Eritrea 47.2.',
      },
      {
        id: 'DT-112',
        name: 'Breathing rate across a cycling session',
        note: `${h4F.coverage_sessions.formatted} cycling sessions from Sport DB 2.0, one row per participant: median breathing rate at rest, during exercise and in recovery from the BioHarness 3.0 series at 1 Hz, plus age (${h4F.coverage_age_min.formatted}–${h4F.coverage_age_max.formatted}) and binary sex code (${h4F.coverage_sex_code_0.formatted} coded 0, ${h4F.coverage_sex_code_1.formatted} coded 1) from Dem.txt. CC BY 4.0.`,
      },
      {
        id: 'DT-120',
        name: 'Durability after 3,000 kJ',
        note: `${durabilityF.coverage_eligible_rides.formatted} complete rides from ${durabilityF.coverage_athletes.formatted} athletes: early (<1,000 kJ) against late (>=3,000 kJ) time-weighted mean power. Median change ${durabilityF.headline.formatted}% (95% athlete-cluster bootstrap CI ${durabilityF.coverage_ci_low_power_change_pct.formatted}% to ${durabilityF.coverage_ci_high_power_change_pct.formatted}%). PR-002; CC0.`,
      },
      {
        id: 'DT-121',
        name: '20 km time-trial pacing (title-labelled rides)',
        note: `${ttF.coverage_eligible_rides.formatted} title-labelled 18–22 km time-trial rides from ${ttF.coverage_athletes.formatted} athletes: opening-half power ${ttF.headline.formatted}% of recorded CP (95% athlete-cluster bootstrap CI ${ttF.coverage_ci_low_first_half_cp_pct.formatted}% to ${ttF.coverage_ci_high_first_half_cp_pct.formatted}%); ${ttF.coverage_share_above_cp_pct.formatted}% above CP. PR-003; CC0.`,
      },
    ],
    charts: [
      { id: 'CH-090', title: 'Title-labelled 20 km time trials do not start above threshold', href: '/charts/tt-pacing/' },
      { id: 'CH-089', title: 'How much power does a rider lose after 3,000 kJ?', href: '/charts/durability/' },
      { id: 'CH-088', title: 'How does breathing rate change during a cycling session?', href: '/charts/respiratory-rate/' },
      { id: 'CH-032', title: 'How much power can a rider hold?', href: '/charts/rider-power/' },
      { id: 'CH-052', title: 'How many ranked riders win a race', href: '/charts/race-wins/' },
      { id: 'CH-053', title: 'Is the peloton getting older?', href: '/charts/peloton-age/' },
      { id: 'CH-054', title: 'Does an early win predict a long career?', href: '/charts/early-win/' },
      { id: 'CH-058', title: 'How many road riders each country has', href: '/charts/riders-per-million/' },
      { id: 'CH-083', title: 'Which Tour winner is read most?', href: '/charts/rider-pageviews/' },
      { id: 'CH-084', title: 'What share of new ranked riders are women?', href: '/charts/women-peloton/' },
    ],
    pages: [],
    gaps: [
      'The power curve is self-selected riders from one activity shard, not a population; no laboratory test, body mass or training history is held.',
      'Durability (H2) is charted from DT-119 and DT-120, which hold one early/late contrast per ride and no sport, terrain, temperature or body-mass fields. TT pacing (H3) is charted from DT-121 under PR-003, using free-text activity titles and the recorded threshold setting: the sample is small (title-labelled rides from a few athletes), the above-threshold claim failed, and the raw timeseries shards are not held (LIM-016 accepted: the 46.95 GB table does not fit the 32 GB workspace, and no release step depends on it).',
      `Sport DB 2.0 adds ${h4F.coverage_sessions.formatted} cycling sessions with breathing rate; Dem.txt gives age ${h4F.coverage_age_min.formatted}–${h4F.coverage_age_max.formatted} and a binary sex code (${h4F.coverage_sex_code_0.formatted} coded 0, ${h4F.coverage_sex_code_1.formatted} coded 1), but the sample is small, one ride per participant, no subgroup is compared and no power or speed is joined.`,
    ],
    nextStep:
      'H2 and H3 are charted from streamed GoldenCheetah timeseries shards; a cleaner time-trial effort label would need a new preregistered study. More held activity shards could test whether the power curve moves, and W′ balance is not held.',
    absurd:
      `Breathing roughly doubles on the bike: the median participant went from ${h4F.rest_bpm_median.formatted} breaths a minute at rest to ${h4F.exercise_bpm_median.formatted} in exercise, a median ratio of ${h4F.exercise_ratio_median.formatted}, and was still at ${h4F.recovery_bpm_median.formatted} in early recovery.`,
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
        id: 'DT-079',
        name: 'Monument top-ten placings by nationality and decade',
        note: 'The five men’s monuments cleaned to 478 editions and 4,043 placings with a nationality: Belgium 44.2%, Italy 21.9%, France 13.7% overall. Belgium falls from 80.4% in the 1930s to 14.0% in the 2000s as the placings spread across 28 nations.',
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
        id: 'DT-023',
        name: 'Route reuse between editions',
        note: '3,945 consecutive edition pairs across 3,712 races, 2017–2023: the share of a route that comes back the next year, measured on a 1.1 km grid. One-day races keep a median 54%; stage races keep 0%.',
      },
      {
        id: 'DT-063',
        name: 'Road race-years won by country',
        note: '9,745 race-years 2010–2020 grouped by the winner’s country, 119 countries: Italy 829, the Netherlands 800, France 614. A calendar, not a medal table.',
      },
      {
        id: 'DT-064',
        name: 'Race editions per season',
        note: '8,094 editions 2017–2023 split one-day and stage race: 5,594 stage races (69.1%), 2,500 one-day. Counts editions, not race days.',
      },
      {
        id: 'DT-030',
        name: 'Mass-participation field sizes',
        note: '13 sportives and gran fondos checked by hand; 9 publish a citable number, from 1,200 to 35,000. Six figures are official, three secondary; the measure differs by event.',
      },
      {
        id: 'DT-108',
        name: 'cyclingdata stage characteristics, 1903–2024',
        note: '11,125 stages across 11 races: race, year, stage, date, distance, parcours type, winner speed and more. Stage facts only; no rider-level results. MIT, published stage facts.',
      },
      {
        id: 'DT-109',
        name: 'UCI road results 2024–2026',
        note: '26,805 events from the official UCI Competition API: 2,419 competitions, 1,367,575 result rows (1,277,471 ranked), 35,382 riders. Official facts.',
      },
      {
        id: 'DT-110',
        name: 'UCI road race non-finishers, 2024–2026',
        note: '4,941 individual road-race result lists: 521,122 starters, 444,782 finishers and 76,340 non-finishers, with the DNS and failure marks shown separately. Official facts.',
      },
      {
        id: 'DT-111',
        name: 'Grand-tour road-stage length by decade',
        note: '5,417 road stages from the Tour, Giro and Vuelta, 1903–2024: median, 10th and 90th percentile distance for each of 13 decades.',
      },
      {
        id: 'DT-080',
        name: 'Careers read forwards and backwards',
        note: '11 steps on the same 51,861 careers, 2010–2020: forward and reverse Kaplan–Meier. Both medians are 2 years; the reverse curve sits 1.9 points above the forward one at year one.',
      },
      {
        id: 'DT-081',
        name: 'Every route elevation profile',
        note: '8,092 routes resampled at 40 points by distance, 0 skipped and 0 modelled: the census C2 needed, not the 203-route sample.',
      },
      {
        id: 'DT-082',
        name: 'The Soup pair screen',
        note: '73 pre-registered pairs over 5,791 editions, 2017–2023: 55 pass BH q=0.05, every passing pair survives 10,000 shuffles, and 10 nulls are zero because finishers equals starters on every corpus row.',
      },
      {
        id: 'DT-083',
        name: 'Route shape components and families',
        note: '8,092 routes x 4 components and one of five k-means families; PC1–PC5 hold 19.6/16.8/11.3/5.9/5.2% of the variation.',
      },
      {
        id: 'DT-084',
        name: 'Race embedding by route shape',
        note: '621 races with at least four editions and two per odd/even half; the embedding reproduces odd-to-even distances at 0.324, published as a partial failure.',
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
      { id: 'CH-036', title: 'Does a race reuse its route?', href: '/charts/route-reuse/' },
      { id: 'CH-055', title: 'Which country wins the most road races', href: '/charts/wins-by-nation/' },
      { id: 'CH-056', title: 'How many race editions a season holds', href: '/charts/race-days/' },
      { id: 'CH-069', title: 'Who takes the monument top-ten places', href: '/charts/monument-nations/' },
      { id: 'CH-070', title: 'The window barely bends the career curve', href: '/charts/reverse-survival/' },
      { id: 'CH-071', title: 'The Soup: what moves with what', href: '/charts/soup/' },
      { id: 'CH-072', title: 'Race routes fall into five shape families', href: '/charts/profile-taxonomy/' },
      { id: 'CH-073', title: 'A race’s shape is only half a fingerprint', href: '/charts/race-embedding/' },
      { id: 'CH-086', title: 'How often do riders fail to finish a road race?', href: '/charts/dnf-hazard/' },
      { id: 'CH-087', title: 'How long is a grand-tour stage?', href: '/charts/grand-tour-stage-length/' },
    ],
    pages: [
      { label: 'Every race title and edition', href: '/races/' },
      { label: 'Sportives and gran fondos', href: '/sportives/' },
      { label: 'The gran fondo route file', href: '/gran-fondo/' },
      { label: 'The corpus table (appendix)', href: '/appendix/corpus/' },
      { label: 'Pre-2010 coverage', href: '/appendix/pre-2010/' },
      { label: 'Where the routes are', href: '/map/' },
    ],
    gaps: [
      'Pre-2010 placements are held at top-ten depth only (DT-020): 4,868 placings from 513 editions, with the field beyond tenth simply absent from the source. Full-field road placements run 2010–2026 from three sources (UCI deposit 2010–2020, UGent corpus 2017–2023, UCI Competition API 2024–2026). The name-level joins are DT-117 (race units to the corpus) and DT-118 (team strings to the team registry); unmatched and ambiguous rows stay blank, and team matches are name-level because the registry has no season attribute. The women’s record is 22 editions — enough for a winners list, not a decade trend.',
      'The DNF hazard (B4) is charted for 2024–2026 only (CH-086, DT-110): the API publishes finish marks from the 2024 season, the 2010–2020 deposit ranks finishers only and the 2017–2023 corpus counts starters only. No DNF series before 2024 is held.',
      'The cyclingdata stage table (DT-108) carries stage characteristics only, with no rider results, and vertical metres are missing for two-thirds of its stages; the stage-length chart uses the three grand tours only.',
      'Mass participation is held as 13 hand-checked events with field sizes, not as a route layer: 6 offer an official GPX, but every one is a free download with no stated redistribution licence, so no sportive geometry is published. Participation by age, sex or home town is not published by any organiser checked.',
      'Route reuse is measured on the drawn line at 1.1 km cells, so a reversed or slightly shifted course reads as shared and a new road beside the old one does not. Direction, surface and exact road are not compared, and the deposit covers 2017–2023 only.',
    ],
    nextStep:
      'Apply the DT-117 race and DT-118 team crosswalks where a by-rider join is needed, extend the DNF series before 2024 only from a source that publishes starters and non-finishers, and ask each organiser for written permission to publish its sportive route file.',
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
      {
        id: 'DT-036',
        name: 'EuroVelo development status',
        note: 'All 17 routes from the ECF 2026 report: length and the developed, signed and certified shares, 92,560 km in the table.',
      },
      {
        id: 'DT-069',
        name: 'Bicycle-sharing systems launched per year',
        note: '572 rows of the Wikipedia list with a launch year, 2001–2025, 57 countries: 63 starts in 2013, 18 in 2024, 2 in 2025. 109 rows are marked discontinued. CC BY-SA 4.0.',
      },
      {
        id: 'DT-046',
        name: 'Race-day weather',
        note: '1,655 one-day editions, 2017–2023, joined to the Open-Meteo archive at the route centroid: temperature, rain and maximum wind for the day of the result. 377 of them belong to 67 races with five or more editions.',
      },
    ],
    charts: [
      { id: 'CH-009', title: 'How much does a race route climb?', href: '/charts/route-profiles/' },
      { id: 'CH-011', title: 'What is the steepest kilometre on a race route?', href: '/charts/route-steepest/' },
      { id: 'CH-075', title: 'What share of a race route is uphill?', href: '/charts/route-uphill/' },
      { id: 'CH-021', title: 'Where the EuroVelo routes run', href: '/charts/eurovelo/' },
      { id: 'CH-024', title: 'How much does each EuroVelo route climb?', href: '/charts/eurovelo/' },
      { id: 'CH-028', title: 'How much of each EuroVelo route is built?', href: '/charts/eurovelo-status/' },
      { id: 'CH-038', title: 'Rain, wind and the winning speed', href: '/charts/race-weather/' },
      { id: 'CH-061', title: 'When did bike-share boom?', href: '/charts/bike-share/' },
    ],
    pages: [{ label: 'The route map', href: '/map/' }],
    gaps: [
      'EuroVelo development status is now held per route (DT-036), but not per section or country: the report does not give a km figure for each national section, so mapped km cannot yet be joined to developed km. Cycleway km (I2) is unbuilt.',
      'The 24 destination route brochures were lost with the previous build; month-suitability (I3) has no rows.',
      'Race-day weather (DT-046) is held for 1,655 one-day editions only, at one grid point and for the calendar day. Stage races, race-hour wind, wind direction along the course and air quality are not held.',
    ],
    nextStep:
      'Ask ECF for the section-level GIS table, then join the developed km to the OSM geometry by route and country — the comparison neither the map nor the route table can make alone. Weather should move to hourly values along the route before it is read as a wind effect.',
    absurd:
      `Of ${steepF.headline.formatted} race routes, the median route’s steepest kilometre climbs at ${steepF.steepest_km_grade_pct_median.formatted}% — and the steepest single kilometre in the set reaches ${steepF.steepest_km_grade_pct_max.formatted}%.`,
  },
  {
    number: 6,
    slug: 'safety-law-harm',
    name: 'Safety, law & harm',
    question: 'How dangerous is cycling, and who bears the harm?',
    status: 'charts',
    covers: ['Crashes and injuries', 'Helmet law, access and liability', 'Race safety, sanctions and governance'],
    held: [
      {
        id: 'DT-037',
        name: 'Pedal cycle casualties and traffic',
        note: '22 years, 2004–2025: killed, serious and slight casualties in Great Britain, with pedal cycle traffic in billion vehicle miles. DfT, OGL v3.',
      },
      {
        id: 'DT-042',
        name: 'Pedal-cycle casualties by age band, 2023',
        note: '14,999 recorded casualties in eight age bands, split fatal, serious and slight. DfT STATS19, OGL v3. 460 casualties with no stated age are excluded.',
      },
      {
        id: 'DT-043',
        name: 'Other vehicle in pedal-cycle casualties, 2023',
        note: '14,999 casualties in seven groups: 78% with a car or taxi, 10% with a van or lorry, 5% with no motor vehicle. DfT STATS19 casualty, collision and vehicle tables, OGL v3.',
      },
      {
        id: 'DT-044',
        name: 'Pedal-cycle casualties by posted speed limit, 2023',
        note: '14,999 casualties across six limits: 59% on 30 mph roads, 29% on 20 mph. The killed-or-seriously-injured share rises from 20% at 20 mph to 44% at 60 mph. DfT STATS19, OGL v3.',
      },
      {
        id: 'DT-047',
        name: 'Pedal-cycle casualties by junction detail, 2023',
        note: '14,999 casualties across the ten DfT junction types: 36.5% at a T or staggered junction and 26.4% away from a junction. The killed-or-seriously-injured share runs from 19.6% at a private drive to 34.7% on a slip road.',
      },
      {
        id: 'DT-049',
        name: 'Junction type by other vehicle, 2023',
        note: '70 cells over 14,999 casualties: each junction type split by what it collided with. A car or taxi is 87% at roundabouts and 71% away from junctions; van or lorry peaks at 12.6% at junctions of more than four arms.',
      },
      {
        id: 'DT-057',
        name: 'Pedal-cycle casualties by hour, 2023',
        note: '14,999 casualties across 24 hours: 17:00 is busiest at 1,421, and 22:00–05:59 carries 31.8% KSI against 24.9% all day.',
      },
      {
        id: 'DT-058',
        name: 'Pedal-cycle casualties by month, 2023',
        note: '14,999 casualties across 12 months: June is busiest at 57.0 a day, December quietest at 28.9; August has the highest KSI share at 29.1%.',
      },
      {
        id: 'DT-059',
        name: 'Pedal-cycle casualties by area, 2023',
        note: '14,999 casualties: rural is 16.6% of casualties, 25.2% of KSI and 57.5% of deaths; KSI share 37.7% rural against 22.3% urban.',
      },
    ],
    charts: [
      { id: 'CH-029', title: 'Reported pedal cycle casualties per billion miles', href: '/charts/cycling-harm/' },
      { id: 'CH-034', title: 'Who gets hurt on a bicycle?', href: '/charts/cycle-casualties/' },
      { id: 'CH-035', title: 'What hits a cyclist?', href: '/charts/cycle-collisions/' },
      { id: 'CH-037', title: 'Does the speed limit change the injury?', href: '/charts/cycle-speed/' },
      { id: 'CH-039', title: 'Where cyclists are hurt: junction detail', href: '/charts/cycle-junction/' },
      { id: 'CH-041', title: 'What hits a cyclist at each junction', href: '/charts/cycle-junction-vehicle/' },
      { id: 'CH-049', title: 'The hour a cyclist is hurt', href: '/charts/casualty-hour/' },
      { id: 'CH-050', title: 'The month a cyclist is hurt', href: '/charts/casualty-month/' },
      { id: 'CH-051', title: 'Rural roads hold most of the deaths', href: '/charts/casualty-rural/' },
    ],
    pages: [],
    gaps: [
      'The rate covers reported road casualties only: cycling on traffic-free paths sits outside both the count and the DfT denominator, and non-injury crashes are absent.',
      'The age table has no exposure denominator, so it shows who is counted, not who is at risk. Cycling distance by age is not held.',
      'No cause coding, helmet or law variable is used yet (G1, G2): the other-vehicle chart names what was in the collision, not who was at fault, and the speed-limit chart uses the posted limit, not a measured speed. Junction detail is now counted (DT-047), but the count has no exposure: there is no traffic count or junction inventory, so a common junction type cannot be called a dangerous one. Severity reporting changed over the period, so the serious-injury line is not a clean risk series.',
    ],
    nextStep:
      'Read the age and posted-limit patterns inside the junction types, and find an exposure table — pedestrian and cycle counts at junctions — before any junction is called dangerous rather than common.',
    absurd:
      'Four in five cyclists hurt in Britain were in a crash with a car — but the crashes without one were the most serious.',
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
      {
        id: 'DT-039',
        name: 'Monthly pageviews, three grand-tour pages',
        note: '213 rows: 71 months each for the Tour, Giro and Vuelta pages, 2021-01 to 2026-11. Wikimedia API, CC0.',
      },
      {
        id: 'DT-048',
        name: 'Seven cycling words in printed English',
        note: '840 values: seven terms across 1900–2019 in the Google Books English 2019 corpus, as a share of all words. Bike passes bicycle in 2003; cyclist passes bicyclist in 1978.',
      },
    ],
    charts: [
      { id: 'CH-023', title: 'What the Wikipedia cycling corpus is made of', href: '/charts/wiki-corpus/' },
      { id: 'CH-031', title: 'What cycling pages people read, and when', href: '/charts/pageviews/' },
      { id: 'CH-040', title: 'When English switched to bike', href: '/charts/word-history/' },
      { id: 'CH-076', title: 'How long is a cycling article?', href: '/charts/article-length/' },
      { id: 'CH-081', title: 'When did gravel and the Tour enter printed English?', href: '/charts/gravel-tour/' },
      { id: 'CH-082', title: 'Which language writes most about cyclists?', href: '/charts/cycling-languages/' },
    ],
    pages: [],
    gaps: [
      'The only culture data held is a census of Wikipedia: it measures how much is written about cycling, not what happened. No history dataset, no media index and no language corpus is held.',
      'Pageviews are held for three race pages only (DT-039). Google Ngrams are now held for seven cycling words (DT-048), but they measure printed books, not speech, magazines or the web, and the corpus composition shifts across 120 years.',
      'Smithsonian CC0 and Library of Congress collections are named as sources, not ingested.',
    ],
    nextStep:
      'Extend the frozen Ngram list to phrases ("cycling lane", "bike lane", "cycle path") and to other languages, so adoption can be compared across countries; keep the term list fixed before each fetch.',
    absurd:
      `In printed English, bike overtook bicycle in ${ngramCycling.crossovers.bike_above_bicycle.first_year_above}, but cyclist had already overtaken bicyclist in ${ngramCycling.crossovers.cyclist_above_bicyclist.first_year_above} — the people changed word before the machine did.`,
  },
  {
    number: 8,
    slug: 'economy-industry',
    name: 'Economy & industry',
    question: 'Where does the money in cycling actually go?',
    status: 'charts',
    covers: ['Market size, trade and manufacturing', 'Team budgets and sponsorship', 'Tourism value'],
    held: [
      {
        id: 'SRC-005',
        name: 'Tour Racing Ltd (Ineos Grenadiers) FY2025 accounts',
        note: 'Companies House filing: £47.47 M turnover, 35 staff, unqualified audit. One team-year, not a market.',
      },
      {
        id: 'DT-041',
        name: 'Bicycle manufacturing by country',
        note: '33 country-year rows, 2021–2023: turnover, value added, employment and enterprises for NACE 30.92. Eurostat, free reuse with attribution.',
      },
      {
        id: 'DT-067',
        name: 'Bicycle trade balance by country',
        note: '37 reporters, HS 8712, 2023: China +$2.37 bn, Taiwan +$1.36 bn, Portugal +$314 m; the United States −$1.11 bn. UN Comtrade, derived figures only.',
      },
      {
        id: 'DT-068',
        name: 'Bicycle import weight per person',
        note: '36 countries, HS 8712 net weight 2023 over World Bank population: Belgium 1,838 kg per 1,000 people, Luxembourg 1,834, the Netherlands 1,436.',
      },
      {
        id: 'DT-070',
        name: 'Tour de France prize money by category',
        note: 'Eight prize lines from the 2025 ASO regulation, summing to €2,305,250: general classification 49.4%, stage placings 26.1%, teams 7.8%. The 11.82% tax (€272,481) is separate.',
      },
      {
        id: 'DT-071',
        name: '2025 grand tour prize funds, core and special',
        note: 'Three regulations, three pots: Tour 2,305,250, Giro 1,636,460 (867,510 regular + 768,950 special) and Vuelta 1,115,775 with no special layer. Each split is checked against the printed total.',
      },
      {
        id: 'DT-072',
        name: 'Grand tour prize funds, 2019–2025',
        note: 'Six official regulations: Tour 2019/2021/2025, Vuelta 2019/2025, Giro 2025. The Tour rose 0.6% in six years, the Vuelta fell 0.4%. The Giro has one year only, because no official 2019 or 2021 PDF was found.',
      },
      {
        id: 'DT-078',
        name: 'Grand tour prize money per kilometre of route',
        note: 'Seven official regulations joined to the published route length of the same edition: Tour 680.8 / 670.2 / 698.2 per km, Giro 400.0 / 475.3, Vuelta 340.4 / 352.3. In 2025 a Tour kilometre paid 1.98 times a Vuelta kilometre.',
      },
      {
        id: 'DT-073',
        name: 'Tour de France Femmes 2025 prize money',
        note: 'Seven prize lines from the ASO regulation, €259,430 plus €4,722 union tax: general classification 45.6%, stages 34.7%. The fund is 11.3% of the men’s, and the winner takes €50,000 against €500,000.',
      },
      {
        id: 'DT-075',
        name: 'Giro d’Italia Women 2025 prize money',
        note: 'Fourteen lines from article 30 of the RCS roadbook, summing to the printed €250,000: final general classification 40%, stage arrivals 32%. No separate union tax line is printed.',
      },
      {
        id: 'DT-077',
        name: 'Giro d’Italia Women 2024 prize money by category',
        note: 'Fourteen lines from article 28 of the 2024 RCS roadbook, summing to the printed €250,000: final general classification 40%, stage arrivals 32%. The same fourteen amounts as 2025, to the euro.',
      },
      {
        id: 'DT-076',
        name: 'Women’s prize share, 2024–2025',
        note: 'Four ASO regulations for 2024 and DT-074 for 2025: the Tour Femmes share rose from 10.73% to 11.25% and the Vuelta Femenina fell from 12.27% to 11.74%. The funds moved with the stage count; the share moved by half a point.',
      },
      {
        id: 'SRC-042',
        name: 'NBB Consult: filed annual accounts',
        note: 'The Central Balance Sheet Office’s public consultation, read through its CSV export. Its API answers 403 to scripts, but the page renders in a browser and exports each deposit. Entity 0478242662, Captains of Cycling CV.',
      },
      {
        id: 'DT-085',
        name: 'Captains of Cycling filed accounts, 2022–2025',
        note: 'Four deposits, read by rubric: staff costs €8.76m / €8.73m / €8.51m / €7.82m on 36.3 / 39.6 / 45.8 / 40.4 FTE. Cost per FTE fell 19.9%. Turnover is filed only in the full model, 2024–2025.',
      },
    ],
    charts: [
      { id: 'CH-033', title: 'Where Europe’s bicycles are made', href: '/charts/bike-industry/' },
      { id: 'CH-062', title: 'Where the Tour’s prize money goes', href: '/charts/tour-prizes/' },
      { id: 'CH-063', title: 'What each grand tour pays', href: '/charts/grand-tour-prizes/' },
      { id: 'CH-064', title: 'Have grand tour prizes grown?', href: '/charts/prize-series/' },
      { id: 'CH-065', title: 'Where the women’s Tour prize money goes', href: '/charts/femmes-prizes/' },
      { id: 'CH-066', title: 'What the women’s races pay', href: '/charts/women-share/' },
      { id: 'CH-067', title: 'Did the women’s prize share change?', href: '/charts/women-series/' },
      { id: 'CH-068', title: 'What a kilometre of grand tour pays', href: '/charts/prize-per-km/' },
      { id: 'CH-074', title: 'A team’s filed accounts: staff pay per head', href: '/charts/team-budgets/' },
      { id: 'CH-059', title: 'Does Europe make its own bikes?', href: '/charts/bike-trade/' },
      { id: 'CH-077', title: 'What is a kilogram of bicycle worth?', href: '/charts/bike-value/' },
      { id: 'CH-078', title: 'How many firms and employees does the European bike industry have?', href: '/charts/bike-firms/' },
      { id: 'CH-060', title: 'How much bicycle arrives per person', href: '/charts/bike-imports/' },
    ],
    pages: [],
    gaps: [
      'Manufacturing and trade are now both held (DT-041, DT-067, DT-068), but retail prices and sales volumes are not: a trade balance is not a market, and NACE 30.92 includes invalid carriages.',
      'The trade figures are a small UN Comtrade extract, cited as official facts; the raw records are not published, so a reader cannot re-tally them without a Comtrade account.',
      'Two team-years are held from two registers: Tour Racing Ltd FY2025 (SRC-005) and Captains of Cycling 2022–2025 (DT-085, SRC-042). A cross-team comparison still needs a legal-entity map per season, because teams change companies as well as names; CH-074 charts one company and says so. All three 2025 prize regulations are held as PDFs and all three are charted, each split into its core fund and its separately published special pot, so the pots are comparable. The series runs 2014–2025, with the Giro at 2014 and 2025 only. All three women’s funds are held for 2025 and charted against the men’s: Tour 11.3%, Giro 15.3%, Vuelta 11.7%. The Tour and Vuelta are also held for 2024, and their share moved by half a point. The Giro Women is held for 2024 as well, and it prints the same fourteen lines and the same €250,000 as 2025, so its fund did not move. Its share still has one year, because no 2024 men’s Giro regulation was found.',
    ],
    nextStep:
      'Find the men’s Giro regulations for 2019, 2021 and 2024 on an RCS host or its CDN, so the men’s series fills three missing years and the women’s Giro can enter the share series. The archive queries and the live host have now been checked and are recorded row by row in the catalogue, so the next attempt should start from an RCS contact rather than another crawl. Second: add a second team’s filed accounts (a different company number) to turn DT-085 into a comparison.',
    absurd:
      `The Tour de France pays out €${prizeF.headline.formatted} in prize money. Half of it waits for Paris.`,
  },
];

export const branchBySlug = new Map(branches.map((b) => [b.slug, b]));
