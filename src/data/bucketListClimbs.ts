export type BucketListClimb = {
  name: string;
  country: string;
  range: string;
  start: string;
  lengthKm: number;
  avgGrade: number;
  summitM: number;
  maxGrade?: number;
  why: string;
  note?: string;
  source: { label: string; url: string };
  /** Link to a full climb page when this site has one. */
  href?: string;
};

/**
 * An editorial must-do list, not a difficulty ranking.
 *
 * Every figure is a published approximation tied to the named start. These are
 * facts gathered from the linked source, not copied descriptions or ratings.
 * Where a pass has several sides, the classic ascent is the one listed.
 */
export const BUCKET_LIST: BucketListClimb[] = [
  {
    name: "Alpe d'Huez",
    country: 'France',
    range: 'French Alps',
    start: "Bourg d'Oisans",
    lengthKm: 13.8,
    avgGrade: 7.9,
    summitM: 1860,
    maxGrade: 14,
    why: "The Tour's first summit finish and the sport's most famous 21 hairpins. The first three kilometres are the hardest; the rest is a rhythm test.",
    source: {
      label: "Alpe d'Huez tourism",
      url: 'https://www.alpedhuez.com/en/activities/summer-activities/bike/the-21-bends',
    },
  },
  {
    name: 'Mont Ventoux',
    country: 'France',
    range: 'Provence',
    start: 'Bédoin',
    lengthKm: 21.8,
    avgGrade: 7.5,
    summitM: 1909,
    maxGrade: 15,
    why: 'The bald mountain, the Simpson memorial and a final six kilometres in wind and white rock. Bédoin is the classic of the three roads to the top.',
    source: {
      label: 'Ventoux Provence',
      url: 'https://www.ventouxprovence.fr/en/news/access-to-the-top-of-mont-ventoux.html',
    },
  },
  {
    name: 'Col du Tourmalet',
    country: 'France',
    range: 'Pyrenees',
    start: 'Sainte-Marie-de-Campan',
    lengthKm: 17.1,
    avgGrade: 7.4,
    summitM: 2115,
    maxGrade: 12,
    why: 'The most-used climb in Tour history. The east side is steeper than the Luz-Saint-Sauveur road and passes La Mongie before the summit.',
    source: {
      label: 'Wikipedia',
      url: 'https://en.wikipedia.org/wiki/Col_du_Tourmalet',
    },
  },
  {
    name: 'Col du Galibier',
    country: 'France',
    range: 'French Alps',
    start: 'Valloire',
    lengthKm: 18.1,
    avgGrade: 6.9,
    summitM: 2642,
    maxGrade: 10.1,
    why: 'A high, exposed pass usually climbed after the Télégraphe. The summit tunnel is closed to bikes; the road goes over the top instead.',
    source: {
      label: 'Wikipedia',
      url: 'https://en.wikipedia.org/wiki/Col_du_Galibier',
    },
  },
  {
    name: 'Passo dello Stelvio',
    country: 'Italy',
    range: 'Central Alps',
    start: 'Prato allo Stelvio',
    lengthKm: 24.8,
    avgGrade: 7.4,
    summitM: 2758,
    why: "Forty-eight numbered hairpins and the Giro's most famous high pass. Go on a car-free day if the calendar allows it.",
    source: {
      label: 'Stelvio.net',
      url: 'https://www.stelvio.net/bici/',
    },
  },
  {
    name: 'Passo Mortirolo',
    country: 'Italy',
    range: 'Central Alps',
    start: 'Mazzo di Valtellina',
    lengthKm: 12.4,
    avgGrade: 10.5,
    summitM: 1852,
    maxGrade: 18,
    why: "The Giro's brutality test. The middle seven kilometres rarely drop below 11%, and the narrow road stays in the trees almost all the way.",
    source: {
      label: 'Wikipedia',
      url: 'https://en.wikipedia.org/wiki/Mortirolo_Pass',
    },
  },
  {
    name: 'Passo Gavia',
    country: 'Italy',
    range: 'Central Alps',
    start: 'Ponte di Legno',
    lengthKm: 16.5,
    avgGrade: 8,
    summitM: 2621,
    maxGrade: 16,
    why: 'The 1988 Giro snow stage made it a legend. Narrow, high and often cold, with a dark tunnel and a steep pitch near the top.',
    source: {
      label: 'PJAMM',
      url: 'https://pjammcycling.com/climb/60.Passo%20Di%20Gavia%20Ponte%20di%20Legno',
    },
  },
  {
    name: 'Monte Zoncolan',
    country: 'Italy',
    range: 'Carnic Alps',
    start: 'Ovaro',
    lengthKm: 10.1,
    avgGrade: 11.9,
    summitM: 1730,
    maxGrade: 22,
    why: "Ten kilometres at nearly 12%, with ramps at 22%. It is one of the Giro's hardest regular summit finishes, and it feels steeper than the average says.",
    source: {
      label: 'Wikipedia',
      url: 'https://en.wikipedia.org/wiki/Monte_Zoncolan',
    },
  },
  {
    name: "Alto de l'Angliru",
    country: 'Spain',
    range: 'Asturias',
    start: 'La Vega, Riosa',
    lengthKm: 12.5,
    avgGrade: 10.1,
    summitM: 1573,
    maxGrade: 24,
    why: "Spain's hardest road climb. The Cueña les Cabres pitch reaches 24%, and the second half gives almost no respite.",
    source: {
      label: 'Wikipedia',
      url: "https://en.wikipedia.org/wiki/Alto_de_l%27Angliru",
    },
  },
  {
    name: 'Lagos de Covadonga',
    country: 'Spain',
    range: 'Picos de Europa',
    start: 'Covadonga sanctuary',
    lengthKm: 12.6,
    avgGrade: 7.3,
    summitM: 1134,
    maxGrade: 15,
    why: "The Vuelta's lakeside finish, with La Huesera and the Mirador de la Reina both touching 15%. Expect livestock, walkers and a narrow final road.",
    source: {
      label: 'Wikipedia',
      url: 'https://en.wikipedia.org/wiki/Lakes_of_Covadonga',
    },
  },
  {
    name: 'Sa Calobra',
    country: 'Spain',
    range: 'Serra de Tramuntana, Mallorca',
    start: 'Port de Sa Calobra',
    lengthKm: 9.5,
    avgGrade: 7,
    summitM: 721,
    maxGrade: 12,
    why: 'Twenty-six hairpins and the Nus de sa Corbata. You descend it first, then climb back to Coll dels Reis; coaches are the real hazard.',
    href: '/climbs/sa-calobra/',
    source: {
      label: 'Climb page',
      url: '/climbs/sa-calobra/',
    },
  },
  {
    name: 'Gotthard Pass',
    country: 'Switzerland',
    range: 'Lepontine Alps',
    start: 'Airolo',
    lengthKm: 13.1,
    avgGrade: 7,
    summitM: 2107,
    why: 'The cobbled Tremola side: 36 hairpins, granite setts and a tunnel at the top. The old road is the reason to climb it, not the modern pass road.',
    source: {
      label: 'PJAMM',
      url: 'https://pjammcycling.com/climb/133.Gotthard%20Pass',
    },
  },
  {
    name: 'Grossglockner High Alpine Road',
    country: 'Austria',
    range: 'Hohe Tauern',
    start: 'Fusch an der Großglocknerstraße',
    lengthKm: 22.4,
    avgGrade: 8.3,
    summitM: 2504,
    why: "Austria's high-alpine showpiece: 36 bends, a toll road and the Hochtor at 2,504 m. Start early; cars and motorbikes build through the day.",
    source: {
      label: 'Grossglockner',
      url: 'https://www.grossglockner.at/en',
    },
  },
  {
    name: 'Vršič Pass',
    country: 'Slovenia',
    range: 'Julian Alps',
    start: 'Kranjska Gora',
    lengthKm: 11.8,
    avgGrade: 6.9,
    summitM: 1611,
    maxGrade: 12.7,
    why: 'Twenty-four hairpins on the Kranjska Gora side, cobbled sections and the Russian Chapel. The pass is the easy part; the surface is not.',
    source: {
      label: 'Kranjska Gora',
      url: 'https://kranjska-gora.si/en/attractions/vrsic-pass-and-the-russian-road',
    },
  },
  {
    name: 'Transfăgărășan',
    country: 'Romania',
    range: 'Făgăraș Mountains',
    start: 'Lake Vidraru',
    lengthKm: 22.8,
    avgGrade: 4.9,
    summitM: 1999,
    maxGrade: 9.9,
    why: 'The Carpathian road everyone photographs: viaducts, tunnels and the Bâlea ridge. The gradient is gentle; the weather and traffic are not.',
    note: 'This ascent finishes at the south portal of the Bâlea Tunnel. The tunnel itself tops out at 2,042 m.',
    source: {
      label: 'PJAMM',
      url: 'https://pjammcycling.com/climb/1226.Transfagarasan-South',
    },
  },
  {
    name: 'Alto de Letras',
    country: 'Colombia',
    range: 'Central Cordillera',
    start: 'Mariquita',
    lengthKm: 80,
    avgGrade: 3.9,
    summitM: 3674,
    why: 'Probably the longest paved climb in the world: 80 km from the Magdalena valley to the high páramo, through coffee country and cloud forest.',
    note: 'The average understates it. Long descents through Fresno break the climb into repeated efforts, and the altitude does the rest.',
    source: {
      label: 'PJAMM',
      url: 'https://pjammcycling.com/climb/29.Alto%20de%20Letras',
    },
  },
  {
    name: 'Mauna Kea',
    country: 'USA',
    range: 'Hawaii',
    start: 'Hilo',
    lengthKm: 68,
    avgGrade: 6.1,
    summitM: 4207,
    maxGrade: 16,
    why: 'Sea level to 4,207 m in one climb, through five climate zones. The last seven kilometres are unpaved, and the altitude is a different opponent.',
    note: 'A gravel bike or wide road tyres are sensible. Summit access and weather can close the road; check before you travel.',
    source: {
      label: 'PJAMM',
      url: 'https://pjammcycling.com/climb/1.Mauna-Kea',
    },
  },
  {
    name: 'Mount Washington',
    country: 'USA',
    range: 'White Mountains',
    start: 'Glen House',
    lengthKm: 12.2,
    avgGrade: 11.8,
    summitM: 1917,
    maxGrade: 22,
    why: 'The original American hillclimb: 12 km at nearly 12%, with weather that can turn alpine in minutes. It is short, brutal and unlike anything else in the east.',
    note: 'Bikes are allowed only for the hillclimb race and authorised events. Check access before planning a ride.',
    source: {
      label: 'PJAMM',
      url: 'https://pjammcycling.com/climb/8.Mt-Washington-Auto-Rd',
    },
  },
  {
    name: 'Mount Hotham',
    country: 'Australia',
    range: 'Victorian Alps',
    start: 'Harrietville',
    lengthKm: 30,
    avgGrade: 4.2,
    summitM: 1832,
    maxGrade: 10,
    why: "Australia's highest sealed road and a climb in three parts: The Meg, a long false flat, then CRB Hill and Diamantina above the treeline.",
    source: {
      label: 'The Climbing Cyclist',
      url: 'https://theclimbingcyclist.com/climbs/alpine-national-park/mt-hotham',
    },
  },
  {
    name: 'Wuling Pass',
    country: 'Taiwan',
    range: 'Central Range',
    start: 'Puli',
    lengthKm: 53,
    avgGrade: 5.5,
    summitM: 3275,
    why: "The roof of Taiwan: 53 km from Puli to 3,275 m, with the last section above the treeline. The full climb page has the detail.",
    href: '/climbs/wuling-pass/',
    source: {
      label: 'Climb page',
      url: '/climbs/wuling-pass/',
    },
  },
];
