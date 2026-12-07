/**
 * The kit model.
 *
 * Pure functions only: the page feeds them forecast points and a ride plan, and gets back the
 * clothing decisions. Thresholds are deliberately coarse — five-degree bands are about as much
 * precision as a forecast supports — and every item carries the reason it was chosen so the UI
 * can show its working instead of an unexplained checklist.
 */

export type Effort = 'easy' | 'steady' | 'hard';
export type Comfort = 'cold' | 'neutral' | 'hot';
export type KitGroup = 'torso' | 'legs' | 'hands' | 'head' | 'feet' | 'eyes' | 'extras';

export type KitItem = { label: string; why: string; group: KitGroup };

export type RideContext = {
  /** Air temperature at the point, °C. */
  temp: number;
  /** Forecast apparent temperature (standing still), °C. */
  apparent: number;
  /** Wind speed and direction the wind comes FROM, km/h and degrees. */
  wind: number;
  gust: number;
  windFrom: number;
  /** Direction the rider is travelling, degrees. Null for a loop with no net heading. */
  heading: number | null;
  /** Height above the base at this checkpoint, metres. Defaults to half the route's ascent. */
  elevationM?: number;
  /** Rider's own speed on flat ground, km/h. */
  riderSpeed: number;
  rainProb: number;
  precipMm: number;
  uv: number;
  dark: boolean;
  ascentM: number;
  effort: Effort;
  comfort: Comfort;
  outAndBack: boolean;
};

export type Feels = {
  /** Temperature the rider's body actually experiences, °C. */
  feels: number;
  /** Adjusted again for how the rider runs and how hard the ride is. */
  effective: number;
  headwind: number;
  crosswind: number;
  airspeed: number;
};

export const COMPASS = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW'] as const;

export const EFFORT_SPEED: Record<Effort, number> = { easy: 18, steady: 24, hard: 30 };
const COMFORT_OFFSET: Record<Comfort, number> = { cold: -3, neutral: 0, hot: 3 };
const EFFORT_OFFSET: Record<Effort, number> = { easy: -1.5, steady: 0, hard: 2 };

export const KIT_GROUP_LABEL: Record<KitGroup, string> = {
  torso: 'Torso',
  legs: 'Legs',
  hands: 'Hands',
  head: 'Head',
  feet: 'Feet',
  eyes: 'Eyes',
  extras: 'Extras',
};

const rad = (degrees: number) => (degrees * Math.PI) / 180;
const norm360 = (degrees: number) => ((degrees % 360) + 360) % 360;

/** Initial bearing from one [lat, lng] to another, degrees clockwise from north. */
export function bearingBetween(from: [number, number], to: [number, number]): number {
  const [lat1, lon1] = from.map(rad);
  const [lat2, lon2] = to.map(rad);
  const dLon = lon2 - lon1;
  const y = Math.sin(dLon) * Math.cos(lat2);
  const x = Math.cos(lat1) * Math.sin(lat2) - Math.sin(lat1) * Math.cos(lat2) * Math.cos(dLon);
  return norm360((Math.atan2(y, x) * 180) / Math.PI);
}

/** WMO weather code to the phrase a rider would use. */
export function weatherLabel(code: number): string {
  if (code === 0) return 'clear';
  if (code === 1) return 'mainly clear';
  if (code === 2) return 'partly cloudy';
  if (code === 3) return 'overcast';
  if (code === 45 || code === 48) return 'fog';
  if (code >= 51 && code <= 57) return 'drizzle';
  if (code === 61 || code === 63 || code === 65) return 'rain';
  if (code === 66 || code === 67) return 'freezing rain';
  if (code >= 71 && code <= 77) return 'snow';
  if (code >= 80 && code <= 82) return 'showers';
  if (code === 85 || code === 86) return 'snow showers';
  if (code >= 95) return 'thunderstorms';
  return 'mixed';
}

export function compass(degrees: number | null): string {
  if (degrees === null) return 'loop';
  return COMPASS[Math.round(norm360(degrees) / 22.5) % 16];
}

/** Point on a polyline, used to estimate a route's net direction. */
export function polylineBearing(line: [number, number][]): number | null {
  if (line.length < 2) return null;
  const first = line[0];
  const last = line[line.length - 1];
  const straight = bearingBetween(first, last);
  // A closed loop has essentially no net heading; treat it as a loop rather than a bearing.
  const span = Math.abs(first[0] - last[0]) + Math.abs(first[1] - last[1]);
  return span < 0.01 ? null : straight;
}

/**
 * Wind components relative to the direction of travel.
 * Positive headwind means the wind is coming from ahead; negative is a tailwind.
 */
export function windComponents(windFrom: number, heading: number | null, wind: number) {
  if (heading === null || wind <= 0) {
    return { headwind: 0, crosswind: 0, tailwind: 0, relative: null as number | null };
  }
  const relative = norm360(windFrom - heading);
  const signed = relative > 180 ? relative - 360 : relative;
  const headwind = wind * Math.cos(rad(signed));
  return {
    headwind,
    crosswind: Math.abs(wind * Math.sin(rad(signed))),
    tailwind: Math.max(0, -headwind),
    relative,
  };
}

/** JAG/TI wind-chill formula. Below ~10 °C and 5 km/h, wind is what the skin notices. */
export function windChill(temp: number, windKmh: number): number {
  if (temp > 10 || windKmh < 5) return temp;
  const v = Math.pow(windKmh, 0.16);
  return 13.12 + 0.6215 * temp - 11.37 * v + 0.3965 * temp * v;
}

/**
 * What the ride actually feels like. Cold air gets the wind-chill formula at the rider's real
 * airspeed (their speed plus any headwind); warm air uses the forecast apparent temperature,
 * which already carries humidity. Each checkpoint is adjusted for its height above the base at
 * roughly 6.5 °C/km.
 */
export function feelsFor(ctx: RideContext): Feels {
  const components = windComponents(ctx.windFrom, ctx.heading, ctx.wind);
  const airspeed = Math.max(0, ctx.riderSpeed + components.headwind);
  const base = ctx.temp <= 10 ? windChill(ctx.temp, airspeed) : ctx.apparent;
  // Standard lapse rate: 6.5 °C cooler for every 1000 m above the base.
  const elevation = ctx.elevationM ?? ctx.ascentM / 2;
  const feels = base - (elevation / 1000) * 6.5;
  const effective = feels + COMFORT_OFFSET[ctx.comfort] + EFFORT_OFFSET[ctx.effort];
  return {
    feels: Math.round(feels * 10) / 10,
    effective: Math.round(effective * 10) / 10,
    headwind: Math.round(components.headwind),
    crosswind: Math.round(components.crosswind),
    airspeed: Math.round(airspeed),
  };
}

export function describeWind(ctx: RideContext): string {
  if (ctx.heading === null) {
    return ctx.wind < 5
      ? 'Almost no wind.'
      : `Wind from ${compass(ctx.windFrom)} at ${Math.round(ctx.wind)} km/h, gusting ${Math.round(ctx.gust)}. A loop has no net heading, so it is a crosswind somewhere.`;
  }
  const { headwind, crosswind } = windComponents(ctx.windFrom, ctx.heading, ctx.wind);
  const windward = `Wind from ${compass(ctx.windFrom)} at ${Math.round(ctx.wind)} km/h, gusting ${Math.round(ctx.gust)}`;
  if (ctx.wind < 5) return `${windward}. Light enough to ignore on a ${compass(ctx.heading)} heading.`;
  if (Math.abs(headwind) < ctx.wind * 0.35) {
    return `${windward}. On a ${compass(ctx.heading)} heading that is a crosswind of about ${Math.round(crosswind)} km/h — expect it to push you across the road in the open.`;
  }
  if (headwind > 0) {
    return `${windward}. On a ${compass(ctx.heading)} heading that is a headwind of about ${Math.round(headwind)} km/h${crosswind > 4 ? ` with ${Math.round(crosswind)} km/h across it` : ''}.`;
  }
  return `${windward}. On a ${compass(ctx.heading)} heading that is a tailwind of about ${Math.round(-headwind)} km/h${crosswind > 4 ? ` with ${Math.round(crosswind)} km/h across it` : ''}.`;
}

/** Coarse bands are honest; a forecast does not support one-degree kit decisions. */
export function kitFor(ctx: RideContext): KitItem[] {
  const t = feelsFor(ctx).effective;
  const { rainProb, precipMm, wind, gust, uv, dark, ascentM } = ctx;
  const wet = rainProb >= 40 || precipMm >= 0.5;
  const veryWet = rainProb >= 60 || precipMm >= 2;
  const windy = wind >= 25 || gust >= 40;
  const items: KitItem[] = [];
  const seen = new Set<string>();
  const add = (label: string, why: string, group: KitGroup) => {
    if (seen.has(label)) return;
    seen.add(label);
    items.push({ label, why, group });
  };

  // Torso
  if (t <= 0) {
    add('Thermal base layer', 'Below freezing the first layer is about trapping heat, not wicking.', 'torso');
    add('Winter jacket', 'Insulated and windproof; you will not warm up if the wind gets through.', 'torso');
  } else if (t <= 5) {
    add('Thermal base layer', 'Close-fitting and warm under everything else.', 'torso');
    add('Long-sleeve thermal jersey', 'The workhorse layer for near-freezing starts.', 'torso');
    add('Insulated gilet or jacket', 'Keeps the chest warm without cooking the arms.', 'torso');
  } else if (t <= 10) {
    add('Long-sleeve thermal jersey', 'One warm layer is enough at this temperature.', 'torso');
    add('Windproof gilet', 'The chest is what feels the wind on a descent.', 'torso');
  } else if (t <= 15) {
    add('Short-sleeve jersey', 'Warm enough once you are moving.', 'torso');
    add('Arm warmers', 'Start with them on, push them down when the ride warms up.', 'torso');
    add('Windproof gilet', 'Cheap warmth for the descents and the early start.', 'torso');
  } else if (t <= 21) {
    add('Short-sleeve jersey', 'The default summer layer.', 'torso');
    if (windy) add('Packable gilet', 'Not for warmth — for the wind on a long descent.', 'torso');
  } else {
    add('Light short-sleeve jersey', 'Choose the lightest fabric you own; the ride will be warm.', 'torso');
  }
  if (veryWet) {
    add('Waterproof shell', 'Rain at this probability is worth carrying, not hoping around.', 'torso');
  } else if (wet) {
    add('Packable rain shell', 'A shower is plausible; a shell weighs less than being cold and wet.', 'torso');
  }

  // Legs
  if (t <= 2) add('Winter tights', 'Windproof front panels matter more than thickness.', 'legs');
  else if (t <= 8) add('Thermal bib tights', 'Full length, no gaps at the knee.', 'legs');
  else if (t <= 13) add('Leg warmers', 'Knees stay covered until it is properly warm.', 'legs');
  else if (t <= 17) add('Knee warmers', 'The knee is the joint that complains first in cool air.', 'legs');
  else add('Bib shorts', 'Warm enough for bare legs.', 'legs');
  if (veryWet) add('Waterproof tights or leg warmers', 'Wet legs drain heat fast, even in mild air.', 'legs');

  // Hands
  if (t <= 0) add('Lobster mitts or winter gloves', 'Fingers stop working before you notice; go warmer than you think.', 'hands');
  else if (t <= 6) add('Winter gloves', 'Windproof and insulated, not just long-fingered.', 'hands');
  else if (t <= 12) add('Long-finger gloves', 'Enough for a cold start and a shaded descent.', 'hands');
  else if (t <= 18) add('Short-finger gloves', 'Grip and crash protection more than warmth.', 'hands');
  else add('No gloves, or thin mitts', 'Bare hands are fine; sunscreen the backs.', 'hands');
  if (veryWet && t <= 18) add('Spare gloves', 'Dry hands halfway through beat any fabric upgrade.', 'hands');

  // Head
  if (t <= 0) {
    add('Thermal skull cap', 'Most heat loss is through an uncovered head.', 'head');
    add('Neck buff', 'Seals the gap between collar and helmet.', 'head');
  } else if (t <= 6) add('Skull cap or headband', 'Thin enough to fit under the helmet, warm enough for the descents.', 'head');
  else if (t <= 12) add('Cap or headband', 'Covers the ears on the cold half of the ride.', 'head');
  else add('Cycling cap', 'Sun and sweat management.', 'head');
  if (veryWet) add('Helmet cover', 'Keeps the rain out of the vents and the head warm.', 'head');

  // Feet
  if (t <= 0) {
    add('Winter cycling boots', 'Overshoes over summer shoes stop being enough near freezing.', 'feet');
    add('Merino socks', 'Wool keeps insulating when damp.', 'feet');
  } else if (t <= 5) {
    add('Overshoes', 'The wind over the toes is the whole problem.', 'feet');
    add('Wool socks', 'Warmer than cotton and still fine if they get wet.', 'feet');
  } else if (t <= 12) add('Wool socks', 'A small change that makes a cold start tolerable.', 'feet');
  else add('Lightweight socks', 'Thin socks and well-ventilated shoes.', 'feet');
  if (wet) add('Waterproof overshoes', 'Rain running down the legs ends up in the shoes.', 'feet');

  // Eyes and visibility
  if (dark) {
    add('Clear or yellow lenses', 'Sunglasses hide potholes after dark.', 'eyes');
  } else if (uv >= 3) {
    add('Sunglasses, UV category 2+', 'UV is high enough to matter even under thin cloud.', 'eyes');
  } else if (wet) {
    add('Clear lenses', 'Keeps spray and grit out of your eyes.', 'eyes');
  }
  if (dark) {
    add('Front and rear lights', 'The ride crosses sunrise or sunset; be seen, not just see.', 'eyes');
  } else if (veryWet) {
    add('Front and rear lights', 'Heavy rain cuts visibility for drivers long before it gets dark.', 'eyes');
  }

  // Extras
  if (uv >= 3) add('Sunscreen', 'The backs of the hands, the neck and the nose burn first.', 'extras');
  if (t >= 27) add('Electrolyte mix', 'At this temperature water alone stops being enough.', 'extras');
  if (ascentM >= 300) add('Packable layer for the summit', `About ${Math.round((ascentM / 1000) * 6.5)} °C colder at the top, and the descent is the coldest part of the day.`, 'extras');
  if (veryWet) add('Mudguards', 'A wet road behind you is a wet back and a wet drivetrain.', 'extras');
  if (windy) add('Deeper-section wheels or a firm grip', 'Gusts this strong move a light front wheel; know it before the descent.', 'extras');

  return items;
}

/** The short chip label used in the hourly timeline. */
export function kitSummary(items: KitItem[]): string[] {
  return items.slice(0, 6).map((item) => item.label);
}

/** Compare two kit lists and name what changed, for the "during the ride" panel. */
export function kitChanges(before: KitItem[], after: KitItem[]): { added: string[]; removed: string[] } {
  const beforeLabels = new Set(before.map((item) => item.label));
  const afterLabels = new Set(after.map((item) => item.label));
  return {
    added: after.filter((item) => !beforeLabels.has(item.label)).map((item) => item.label),
    removed: before.filter((item) => !afterLabels.has(item.label)).map((item) => item.label),
  };
}

/** A simple diurnal curve for the seasonal fallback, peaking at 15:00 and bottoming at 06:00. */
export function seasonalTemp(high: number, low: number, hour: number): number {
  const mean = (high + low) / 2;
  const amplitude = (high - low) / 2;
  return mean + amplitude * Math.cos((2 * Math.PI * (hour - 15)) / 24);
}
