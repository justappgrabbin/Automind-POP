/**
 * 4-Zodiac Ephemeris Engine
 * Individuality: Draconic Tropical Mean (North Node = 0° Aries)
 * Ego: Draconic Tropical Mean
 * Being: Tropical
 * Evolution: Sidereal (Lahiri)
 * Personality: emergent from interplay
 */

const DEG_TO_RAD = Math.PI / 180;

// Julian Day from Gregorian date (UTC)
export function julianDay(year: number, month: number, day: number, hour: number = 0, minute: number = 0): number {
  let y = year;
  let m = month;
  if (m <= 2) {
    y -= 1;
    m += 12;
  }
  const A = Math.floor(y / 100);
  const B = 2 - A + Math.floor(A / 4);
  const dayFraction = (hour + minute / 60) / 24;
  return Math.floor(365.25 * (y + 4716)) + Math.floor(30.6001 * (m + 1)) + day + dayFraction + B - 1524.5;
}

// Days since J2000.0
export function daysSinceJ2000(year: number, month: number, day: number, hour: number = 0, minute: number = 0): number {
  return julianDay(year, month, day, hour, minute) - 2451545.0;
}

// Mean Sun longitude (0-360°) — tropical zodiac
export function tropicalSunLongitude(year: number, month: number, day: number, hour: number = 0, minute: number = 0): number {
  const d = daysSinceJ2000(year, month, day, hour, minute);
  let L = (280.460 + 0.9856474 * d) % 360;
  if (L < 0) L += 360;
  const g = DEG_TO_RAD * ((357.528 + 0.9856003 * d) % 360);
  const deltaL = 1.915 * Math.sin(g) + 0.020 * Math.sin(2 * g);
  let lambda = (L + deltaL) % 360;
  if (lambda < 0) lambda += 360;
  return lambda;
}

// Mean North Node longitude (approximate, for draconic)
export function meanNodeLongitude(year: number, month: number, day: number, hour: number = 0, minute: number = 0): number {
  const d = daysSinceJ2000(year, month, day, hour, minute);
  // Mean node moves backward ~0.05295°/day
  let node = (125.04 - 0.0529538083 * d) % 360;
  if (node < 0) node += 360;
  return node;
}

// True North Node (with oscillation correction)
export function trueNodeLongitude(year: number, month: number, day: number, hour: number = 0, minute: number = 0): number {
  const d = daysSinceJ2000(year, month, day, hour, minute);
  const meanNode = (125.04 - 0.0529538083 * d) % 360;
  const g = DEG_TO_RAD * ((357.528 + 0.9856003 * d) % 360);
  const correction = 1.4979 * Math.sin(2 * (DEG_TO_RAD * meanNode)) + 0.0608 * Math.sin(2 * (DEG_TO_RAD * meanNode) + g);
  let node = (meanNode + correction) % 360;
  if (node < 0) node += 360;
  return node;
}

// Lahiri Ayanamsa (sidereal correction) for 2026 — approximate
export function lahiriAyanamsa(year: number): number {
  // Lahiri ayanamsa at 2026 ≈ 24.2°, increasing ~50"/year
  return 24.2 + (year - 2026) * (50.290966 / 3600);
}

// === Zodiac Conversions ===

// Tropical → Sidereal (Lahiri)
export function tropicalToSidereal(longitude: number, year: number): number {
  let sid = longitude - lahiriAyanamsa(year);
  if (sid < 0) sid += 360;
  return sid;
}

// Tropical → Draconic (North Node = 0° Aries)
export function tropicalToDraconic(longitude: number, nodeLongitude: number): number {
  let dra = longitude - nodeLongitude;
  if (dra < 0) dra += 360;
  return dra;
}

// Sidereal → Draconic (via tropical conversion)
export function siderealToDraconic(siderealLongitude: number, year: number, nodeLongitude: number): number {
  // First convert sidereal to tropical
  const ayanamsa = lahiriAyanamsa(year);
  let tropical = siderealLongitude + ayanamsa;
  if (tropical >= 360) tropical -= 360;
  // Then tropical to draconic
  return tropicalToDraconic(tropical, nodeLongitude);
}

// === Gate Calculations ===

const GATE_DEGREES = 5.625;

export interface GatePosition {
  gate: number;
  line: number;
  color: number;
  tone: number;
  base: number;
  degree: number;
  longitude: number;
  zodiac: "tropical" | "sidereal" | "draconic";
}

export function longitudeToGate(longitude: number, zodiac: "tropical" | "sidereal" | "draconic" = "tropical"): GatePosition {
  const normalized = longitude % 360;
  const gateIndex = Math.floor(normalized / GATE_DEGREES);
  const gate = ((gateIndex % 64) + 1);
  const gateFraction = (normalized % GATE_DEGREES) / GATE_DEGREES;

  const line = Math.floor(gateFraction * 6) + 1;
  const lineFraction = (gateFraction * 6) % 1;

  const color = Math.floor(lineFraction * 6) + 1;
  const colorFraction = (lineFraction * 6) % 1;

  const tone = Math.floor(colorFraction * 6) + 1;
  const toneFraction = (colorFraction * 6) % 1;

  const base = Math.floor(toneFraction * 5) + 1;
  const degree = (normalized % GATE_DEGREES);

  return { gate, line, color, tone, base, degree, longitude, zodiac };
}

// Profile from personality line and design line
export function profile(personalityLine: number, designLine: number): string {
  return `${personalityLine}/${designLine}`;
}
