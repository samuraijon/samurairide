/**
 * Events tied to the briefed destinations.
 *
 * Rules:
 * 1. Only events in a place that already has a destination brief.
 * 2. Every entry links the organiser's own page, checked on `CHECKED`.
 * 3. A date is either `confirmed` (the organiser states it) or `typical` (the month the
 *    event has used, with the next edition not yet published). Never invent a date.
 * 4. No entry fees: they change by distance, tier and date. Link the organiser instead.
 */
export type EventDateStatus = 'confirmed' | 'typical';

export type BikeEvent = {
  name: string;
  /** Destination id used by the brief, e.g. "mallorca". */
  destination: string;
  destinationLabel: string;
  /** Ordering key only; for a typical month this is the first day of that window. */
  sortKey: string;
  dateLabel: string;
  dateStatus: EventDateStatus;
  /** How the date was established, shown to the reader. */
  dateNote: string;
  discipline: string;
  distances: string;
  note: string;
  url: string;
  /** Publisher blocked the link audit; the card says so. */
  restricted?: boolean;
};

export const EVENTS_CHECKED = '2026-12-06';

export const EVENTS: BikeEvent[] = [
  {
    name: 'Mallorca 312 OK Mobility',
    destination: 'mallorca',
    destinationLabel: 'Mallorca',
    sortKey: '2027-04-24',
    dateLabel: '24 April 2027',
    dateStatus: 'confirmed',
    dateNote: 'The 2027 date is published on the organiser’s homepage.',
    discipline: 'Road gran fondo',
    distances: '312 km / 226 km / 167 km',
    note: 'Closed roads, three distances and the Tramuntana in one day. The 312 is the full circuit; the shorter routes still use closed roads and the same start.',
    url: 'https://www.mallorca312.com/',
  },
  {
    name: 'The Traka',
    destination: 'girona',
    destinationLabel: 'Girona',
    sortKey: '2027-04-30',
    dateLabel: '30 April – 2 May 2027',
    dateStatus: 'confirmed',
    dateNote: 'The 2027 weekend and distances are published by the organiser.',
    discipline: 'Gravel',
    distances: '100 km / 200 km / 300 km',
    note: 'Girona’s gravel week: the 200 starts on the Friday, the 300 on the Saturday and the 100 on the Sunday. The city fills up, so book beds before entries.',
    url: 'https://www.thetraka.com/girona/',
  },
  {
    name: 'Sea Otter Europe',
    destination: 'girona',
    destinationLabel: 'Girona',
    sortKey: '2027-09-17',
    dateLabel: '17–19 September 2027',
    dateStatus: 'confirmed',
    dateNote: 'The 2027 festival dates are published on the organiser’s homepage.',
    discipline: 'Festival and races',
    distances: 'Free expo · UCI Gravel World Series 18 Sep · La Ciclobrava road ride 19 Sep',
    note: 'A bike show with a race programme attached, at the Fontajau pavilion. Walking the expo is free; the sports events need their own entries.',
    url: 'https://www.seaottereurope.com/',
  },
  {
    name: 'Taiwan KOM Challenge',
    destination: 'taiwan',
    destinationLabel: 'Taiwan',
    sortKey: '2027-11-01',
    dateLabel: 'Late October – early November 2027 (TBC)',
    dateStatus: 'typical',
    dateNote: 'The 2027 date is not on the organiser’s site yet. This is the window the event has used.',
    discipline: 'Road race',
    distances: '105 km · Hualien to Wuling (3,275 m)',
    note: 'The 2026 edition used a backup route because Taroko Gorge was still affected by landslide damage. Check the current course before you book anything around it.',
    url: 'http://www.taiwankom.org/',
    restricted: true,
  },
];
