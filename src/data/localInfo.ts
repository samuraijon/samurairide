/**
 * Per-destination local data.
 *
 * Three rules:
 * 1. Climate figures are copied from the Wikipedia climate table named in `source`, with the
 *    station and period, not re-derived.
 * 2. Traffic bands are the peak windows stated by the publisher in `basisSource`, applied as a
 *    planning model. They are not traffic counts for the roads in the brief.
 * 3. Transport and accommodation notes are quoted or closely paraphrased from Wikivoyage,
 *    which is CC BY-SA 4.0; the source page is linked next to them.
 *
 * Everything here was checked on the date in `checked`.
 */
export type Climate = {
  station: string;
  period: string;
  source: string;
  high: number[];
  low: number[];
  precip: number[];
  /** Derived from the table above, not a local's packing list. */
  packing: string;
};

export type TrafficWindow = { label: string; from: number; to: number };
export type TrafficSource = {
  label: string;
  url: string;
  note?: string;
  /** Publisher returned a bot-blocking response to the link audit; kept as an official link. */
  restricted?: boolean;
};

export type Traffic = {
  windows: TrafficWindow[];
  /** Where the windows themselves come from. */
  basis: string;
  basisSource: TrafficSource;
  /** Where to check counts or live conditions. */
  counts: TrafficSource;
  note: string;
};

export type Fact = { label: string; text: string; source: string };

export type BaseInfo = {
  name: string;
  /** Why this place is a base rather than its own destination brief. */
  role: string;
  climate: Climate;
  transport: Fact[];
  stay?: { text: string; source: string };
  source: string;
};

export type LocalInfo = {
  climate: Climate;
  traffic: Traffic;
  transport: Fact[];
  stay?: { text: string; source: string };
  /** Additional bases in the brief that have their own sourced figures. */
  bases?: BaseInfo[];
  checked: string;
};

export const LOCAL_INFO: Record<string, LocalInfo> = {
  taiwan: {
    checked: '2026-12-06',
    climate: {
      station: 'Taipei',
      period: '1991–2020 normals',
      source: 'https://en.wikipedia.org/wiki/Taipei',
      high: [19.4, 20.3, 22.7, 26.4, 29.7, 32.7, 34.8, 34.2, 31.5, 27.6, 24.8, 21.0],
      low: [14.2, 14.4, 16.0, 19.3, 22.6, 25.1, 26.6, 26.4, 25.0, 22.4, 19.7, 16.0],
      precip: [93.8, 102.4, 107.8, 101.4, 225.2, 234.6, 214.2, 236.5, 236.8, 162.6, 89.3, 96.9],
      packing:
        'Taipei runs from 14 °C lows in January to 35 °C highs in July, with the wettest months May–September. Light summer kit, a rain shell and a windproof for the passes; the high mountains are much colder than this table.',
    },
    traffic: {
      windows: [
        { label: 'Morning peak', from: 7, to: 9 },
        { label: 'Evening peak', from: 17, to: 19 },
      ],
      basis:
        'The Freeway Bureau states weekday peaks at roughly 07:00–09:00 and 17:00–19:00. Applied here as a planning model for the island’s roads.',
      basisSource: {
        label: 'Freeway Bureau — weekday peak note',
        url: 'https://www.freeway.gov.tw/Print.aspx?cnid=193&p=16555',
      },
      counts: {
        label: 'Freeway Bureau — traffic information portal',
        url: 'https://www.freeway.gov.tw/',
        note: 'Freeway only. The Bureau’s 5-minute open-data host (tisvcloud.freeway.gov.tw) did not resolve from our audit location, so it is not linked; provincial counts and weekday/holiday bicycle volumes are published annually, not hourly.',
      },
      note:
        'The windows are the publisher’s, applied as a model — not measured traffic on these roads. No hourly open series for these roads was reachable from outside Taiwan; provincial counts and bicycle volumes are annual.',
    },
    transport: [
      {
        label: 'Bikes on the Taipei MRT',
        text: 'Allowed at weekends and on national holidays only, not at major interchanges, and only in the first and last carriages.',
        source: 'https://en.wikivoyage.org/wiki/Taipei',
      },
      {
        label: 'YouBike',
        text: 'Share bikes cost NT$5 for the first 30 minutes and need an EasyCard or iPass; registering needs a local mobile number.',
        source: 'https://en.wikivoyage.org/wiki/Taipei',
      },
      {
        label: 'Hualien',
        text: 'A small city with limited public transport; taxis and a handful of scooter rentals are the alternative to riding.',
        source: 'https://en.wikivoyage.org/wiki/Hualien',
      },
    ],
    stay: {
      text: 'Wikivoyage describes a wide range of accommodation in Taipei, with budget rooms around Main Station and hostels in the old city.',
      source: 'https://en.wikivoyage.org/wiki/Taipei',
    },
    bases: [
      {
        name: 'Hualien City',
        role: 'East-coast base for Taroko and the East Rift Valley. A small city, not a separate destination brief.',
        source: 'https://en.wikivoyage.org/wiki/Hualien',
        climate: {
          station: 'Hualien (Central Weather Bureau)',
          period: '1991–2020 normals',
          source: 'https://en.wikipedia.org/wiki/Hualien_City',
          high: [21.4, 21.9, 23.6, 26.2, 28.7, 30.9, 32.4, 32.2, 30.7, 28.3, 25.8, 22.8],
          low: [15.8, 16.2, 17.6, 20.1, 22.5, 24.7, 25.6, 25.4, 24.2, 22.2, 19.9, 17.2],
          precip: [54.6, 74.7, 76.7, 76.6, 186.9, 165.5, 198.5, 258.8, 329.9, 350.6, 175.1, 83.6],
          packing:
            'Warm all year (21–32 °C highs), with September and October the wettest months at around 330–350 mm. A rain shell and dry bag matter more than cold-weather kit.',
        },
        transport: [
          {
            label: 'Local transport',
            text: 'Limited public transport; taxis and a handful of scooter rentals are the alternative to riding.',
            source: 'https://en.wikivoyage.org/wiki/Hualien',
          },
        ],
      },
      {
        name: 'Puli',
        role: 'Central-mountain base at 440 m, at the foot of the Wuling climb and the gateway to Sun Moon Lake.',
        source: 'https://en.wikivoyage.org/wiki/Puli',
        climate: {
          station: 'Puli, elevation 440 m',
          period: '2016–2023 normals',
          source: 'https://en.wikipedia.org/wiki/Puli,_Nantou',
          high: [22.9, 23.4, 25.5, 27.8, 30.1, 31.2, 32.5, 31.6, 31.6, 29.8, 27.7, 24.3],
          low: [12.8, 13.1, 15.6, 18.5, 21.3, 22.3, 22.8, 22.9, 22.5, 20.8, 18.0, 14.4],
          precip: [63.3, 44.8, 99.8, 133.4, 348.8, 495.3, 328.4, 385.2, 151.1, 46.3, 27.3, 36.1],
          packing:
            'Mild at 440 m, but May–August is very wet (350–495 mm a month). A proper rain shell, dry bags and spare brake pads for the descents; mornings are 13 °C in winter.',
        },
        transport: [
          {
            label: 'Buses from Taichung',
            text: 'Nantou Bus and Chuan Hang run about every 15–20 minutes, take around an hour and cost about NT$125; the Kuo-Kuang coach from Taipei takes about 3½ hours.',
            source: 'https://en.wikivoyage.org/wiki/Puli',
          },
          {
            label: 'Scooters and taxis',
            text: 'Rentals cluster by the south-eastern bus station but need an international driving licence; few taxis use meters, so agree the fare first.',
            source: 'https://en.wikivoyage.org/wiki/Puli',
          },
        ],
      },
      {
        name: 'Taitung City',
        role: 'Southern east-coast base for the coastal highway and the East Rift Valley. A small city, not a separate destination brief.',
        source: 'https://en.wikivoyage.org/wiki/Taitung',
        climate: {
          station: 'Taitung City (Central Weather Bureau)',
          period: '1991–2020 normals',
          source: 'https://en.wikipedia.org/wiki/Taitung_City',
          high: [23.2, 23.8, 25.4, 27.8, 30.0, 31.8, 32.6, 32.2, 31.3, 29.4, 27.1, 24.3],
          low: [17.1, 17.5, 19.0, 21.3, 23.7, 25.5, 26.2, 26.1, 25.0, 23.2, 21.1, 18.3],
          precip: [33.1, 40.7, 36.5, 64.8, 138.3, 201.9, 250.2, 316.4, 295.6, 215.0, 99.3, 45.8],
          packing:
            'Hot and dry from November to April, wet from July to September (250–316 mm). Light kit and a rain shell; the sun is stronger here than the temperatures suggest.',
        },
        transport: [
          {
            label: 'Train station to town',
            text: 'The station is a walk from the centre; a mini-bus meets trains and runs to the Taitung Bus Station. Public transport is limited and timetables are in Chinese.',
            source: 'https://en.wikivoyage.org/wiki/Taitung',
          },
          {
            label: 'Bikes in town',
            text: 'Bikes can be rented near the beach and at the Forest Park entrance; the 32 km Taitung City Bikeway loops the city on the old rail line, river and seafront parks.',
            source: 'https://en.wikivoyage.org/wiki/Taitung',
          },
        ],
      },
    ],
  },

  'south-east-queensland': {
    checked: '2026-12-06',
    climate: {
      station: 'Brisbane',
      period: '1999–2024 normals',
      source: 'https://en.wikipedia.org/wiki/Brisbane',
      high: [30.4, 30.2, 29.2, 27.2, 24.5, 22.1, 22.0, 23.5, 25.7, 27.1, 28.3, 29.6],
      low: [21.7, 21.5, 20.3, 17.4, 13.9, 11.8, 10.5, 11.1, 13.9, 16.5, 18.8, 20.6],
      precip: [141.1, 181.9, 129.3, 60.5, 69.8, 56.9, 30.4, 34.6, 29.7, 85.8, 100.1, 140.0],
      packing:
        'Brisbane is 30 °C and humid in summer with the rain in December–March, and 22 °C/10.5 °C in midwinter. Light kit plus arm warmers and a gilet for winter mornings; a rain shell for the storm season.',
    },
    traffic: {
      windows: [
        { label: 'Morning peak', from: 7, to: 9 },
        { label: 'Evening peak', from: 16, to: 19 },
      ],
      basis:
        'Brisbane City Council’s corridor reporting defines a 07:00–09:00 morning peak and a 16:00–19:00 evening peak. Applied here as a planning model.',
      basisSource: {
        label: 'Brisbane key corridors performance report (PDF)',
        url: 'https://forms.brisbane.qld.gov.au/sites/default/files/20160226_key_corridors_performance_report-july_to_december_2015.pdf',
        restricted: true,
        note: 'The publisher returns 403 to automated requests; we keep the official link and cannot confirm it from here.',
      },
      counts: {
        label: 'TMR traffic data averaged by hour and day',
        url: 'https://www.data.qld.gov.au/dataset/queensland-traffic-data-averaged-by-hour-of-day-and-day-of-week',
        note: 'State-controlled roads only. Bicycle counts are published separately by TMR and Brisbane City Council. The dataset portal answers automated requests with 202, so it is marked restricted.',
        restricted: true,
      },
      note:
        'The windows are the publisher’s, applied as a model — not measured traffic on these roads. Hour-averaged counts exist for state-controlled roads; council intersection volumes are request-only.',
    },
    transport: [
      {
        label: 'Translink fares',
        text: 'One 50-cent flat fare covers trains, buses, ferries and trams with up to three transfers; the Airtrain to the airport is excluded.',
        source: 'https://en.wikivoyage.org/wiki/Brisbane',
      },
      {
        label: 'Gold Coast light rail',
        text: 'G:Link runs every 15 minutes or better from about 05:00 to midnight on weekdays and around the clock at weekends.',
        source: 'https://en.wikivoyage.org/wiki/Gold_Coast',
      },
      {
        label: 'Oceanway',
        text: 'The 36 km Gold Coast Oceanway runs from Point Danger to the Seaway and is busy with pedestrians in parts.',
        source: 'https://en.wikivoyage.org/wiki/Gold_Coast',
      },
    ],
    stay: {
      text: 'Wikivoyage notes that Gold Coast hotels concentrate in Surfers Paradise and Broadbeach, with apartment hotels along the coast.',
      source: 'https://en.wikivoyage.org/wiki/Gold_Coast',
    },
    bases: [
      {
        name: 'Gold Coast',
        role: 'Coastal base south of Brisbane, treated inside this brief rather than as a separate destination page.',
        source: 'https://en.wikivoyage.org/wiki/Gold_Coast',
        climate: {
          station: 'Gold Coast Seaway',
          period: '1992–2020 normals',
          source: 'https://en.wikipedia.org/wiki/Gold_Coast,_Queensland',
          high: [28.9, 28.7, 28.0, 26.1, 23.6, 21.4, 21.3, 22.1, 24.0, 25.4, 26.9, 28.0],
          low: [21.9, 21.8, 20.9, 18.3, 15.4, 13.3, 12.0, 12.5, 14.8, 16.9, 19.0, 20.5],
          precip: [136.7, 183.4, 134.0, 118.7, 97.6, 113.9, 49.5, 54.8, 41.2, 87.4, 106.7, 135.4],
          packing:
            'Hot and humid in summer (29 °C/22 °C) with rain from December to March; mild, drier winters (21 °C/12 °C). Light kit, arm warmers for winter mornings and a shell for summer storms.',
        },
        transport: [
          {
            label: 'G:Link',
            text: 'The light rail runs every 15 minutes or better from about 05:00 to midnight on weekdays and around the clock at weekends.',
            source: 'https://en.wikivoyage.org/wiki/Gold_Coast',
          },
          {
            label: 'Oceanway',
            text: 'The 36 km Gold Coast Oceanway runs from Point Danger to the Seaway and is busy with pedestrians in parts.',
            source: 'https://en.wikivoyage.org/wiki/Gold_Coast',
          },
        ],
      },
    ],
  },

  mallorca: {
    checked: '2026-12-06',
    climate: {
      station: 'Palma de Mallorca (Puerto de Palma, 3 m)',
      period: '1991–2020 provisional normals',
      source: 'https://en.wikipedia.org/wiki/Palma_de_Mallorca',
      high: [15.7, 15.7, 17.6, 19.7, 23.0, 27.0, 29.7, 30.2, 27.4, 24.0, 19.5, 16.8],
      low: [8.5, 8.4, 9.9, 12.2, 15.5, 19.4, 22.4, 23.0, 20.1, 16.8, 12.4, 9.9],
      precip: [44.4, 36.7, 29.2, 37.5, 31.6, 13.9, 5.1, 21.7, 60.5, 72.6, 67.8, 49.3],
      packing:
        'Mild winters (16 °C/8 °C) and hot, dry summers (30 °C/23 °C, almost no rain in July). Layers for February and November, light kit for May, and a shell for the autumn rain in October.',
    },
    traffic: {
      windows: [
        { label: 'Morning peak', from: 8, to: 9 },
        { label: 'Evening peak', from: 17, to: 20 },
      ],
      basis:
        'The Balearic mobility plan puts the first weekday peak at 08:00–09:00 and the heaviest concentration of trips at 17:00–20:00. Applied here as a planning model.',
      basisSource: {
        label: 'Balearic Islands mobility plan (PDF, Catalan)',
        url: 'https://www.caib.es/conselleries/opubliques/dgmobil/PDSMIB/06_Estudi_Ambiental_PDSMIB.pdf',
      },
      counts: {
        label: 'Consell de Mallorca — average daily traffic',
        url: 'https://www.conselldemallorca.es/el-transit',
        note: 'Annual average daily traffic PDFs from 188 stations in 2023; no hourly open dataset and no bicycle counts found.',
      },
      note:
        'The windows are the publisher’s, applied as a model — not measured traffic on these roads. Mallorca publishes annual average daily traffic, so use it to compare roads, not to time a ride.',
    },
    transport: [
      {
        label: 'Palma buses',
        text: 'EMT city buses are frequent and the CC route orbits the centre on weekdays, free. Single fares are paid on board, with no transfers.',
        source: 'https://en.wikivoyage.org/wiki/Palma_de_Mallorca',
      },
      {
        label: 'Riding out of Palma',
        text: 'Wikivoyage calls the inner streets too narrow and crowded for comfortable cycling, with bike rental shops in the centre and along the eastern strip.',
        source: 'https://en.wikivoyage.org/wiki/Palma_de_Mallorca',
      },
    ],
  },

  girona: {
    checked: '2026-12-06',
    climate: {
      station: 'Girona Airport',
      period: '1991–2020 normals',
      source: 'https://en.wikipedia.org/wiki/Girona',
      high: [13.7, 14.7, 17.4, 19.6, 23.3, 27.8, 30.6, 30.7, 26.6, 22.4, 17.1, 14.1],
      low: [1.3, 1.6, 4.1, 6.5, 10.2, 14.4, 17.1, 17.2, 14.0, 10.6, 5.3, 2.0],
      precip: [58, 42, 51, 66, 65, 58, 40, 49, 75, 86, 63, 51],
      packing:
        'Cold winter mornings (1 °C in January) and hot summers (31 °C). Winter kit for December–February, light kit for May and June, and a storm jacket for the wet autumn.',
    },
    traffic: {
      windows: [
        { label: 'Morning peak', from: 7, to: 9 },
        { label: 'Evening peak', from: 18, to: 19 },
      ],
      basis:
        'Catalan mobility reports put weekday congestion at roughly 07:00–09:00 and 18:00–19:00. This is an indicative window, not an operational definition from the traffic service.',
      basisSource: {
        label: 'CCTESC mobility report (PDF, Catalan)',
        url: 'https://ctesc.gencat.cat/doc/doc_18441572_1.pdf',
      },
      counts: {
        label: 'Ajuntament de Girona — average daily traffic',
        url: 'https://web.girona.cat/mobilitat/imd',
        note: 'Quarterly city reports and an IMD spreadsheet from detectors; Catalonia publishes annual station data, not raw hourly series.',
      },
      note:
        'The windows are the publisher’s, applied as a model — not measured traffic on these roads. Catalonia publishes annual average daily traffic; the city publishes detector-based IMD reports.',
    },
    transport: [
      {
        label: 'Girocleta',
        text: 'The city bike-share scheme is based at the bus station.',
        source: 'https://en.wikivoyage.org/wiki/Girona',
      },
      {
        label: 'The old town',
        text: 'Cobbles, gradients and stairs: do not ride through the old streets, and do not drive into them.',
        source: 'https://en.wikivoyage.org/wiki/Girona',
      },
    ],
  },
  calpe: {
    checked: '2026-12-07',
    climate: {
      station: 'Alicante (El Altet), 81 m — nearest published AEMET station',
      period: '1991–2020 normals',
      source: 'https://en.wikipedia.org/wiki/Alicante',
      high: [17.2, 17.7, 19.6, 21.6, 24.5, 28.3, 30.7, 31.1, 28.5, 25.0, 20.5, 17.9],
      low: [6.7, 7.2, 9.1, 11.4, 14.6, 18.5, 21.3, 21.8, 18.8, 14.8, 10.3, 7.5],
      precip: [23.9, 17.3, 28.7, 28.6, 18.9, 8.4, 3.2, 13.4, 51.1, 33.1, 32.8, 25.1],
      packing:
        'Mild winters (17 °C/7 °C) and hot, humid summers (31 °C/22 °C), with the rain concentrated in September and October. Layers for January and February, light kit from May, and a shell for the autumn cold drop.',
    },
    traffic: {
      windows: [],
      basis:
        'No hourly traffic-count window is published for Calpe, so this brief does not model one. The coast road and the AP-7 are the roads to check locally.',
      basisSource: {
        label: 'Ajuntament de Calpe',
        url: 'https://www.calpe.es/',
      },
      counts: {
        label: 'Ajuntament de Calpe',
        url: 'https://www.calpe.es/',
        note: 'No open hourly traffic series was found for the town; nothing is modelled in its place.',
      },
      note:
        'The traffic block is empty because the source does not exist, not because the roads are quiet.',
    },
    transport: [
      {
        label: 'TRAM from Alicante',
        text: 'Tram Alicante (el Trenet) links Alicante and Dénia along the coast; the trip from Alicante takes about 90 minutes with a change at Benidorm, and a single costs €1.35–7.15 depending on distance.',
        source: 'https://en.wikivoyage.org/wiki/Calpe',
      },
      {
        label: 'Buses',
        text: 'Alsa runs the regional coach route along the coast between Valencia and Alicante, calling at Calpe, Altea, Benidorm and Dénia; Autobuses Ifach runs three local lines.',
        source: 'https://en.wikivoyage.org/wiki/Calpe',
      },
      {
        label: 'By car',
        text: 'From the AP-7 motorway between Valencia and Alicante, take exit 63 onto the N-332 toward Calpe.',
        source: 'https://en.wikivoyage.org/wiki/Calpe',
      },
    ],
    stay: {
      text: 'Wikivoyage lists mid-range and splurge hotels within walking distance of the beach, and a campsite with bungalows. No hotel has been visited for this brief.',
      source: 'https://en.wikivoyage.org/wiki/Calpe',
    },
  },
};

export const localInfoFor = (destination: string): LocalInfo | undefined => LOCAL_INFO[destination];
