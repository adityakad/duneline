// Every price, spec and feature on the site comes from this file.
// Nothing here is inferred: if the source list doesn't mention something, no trim gets it,
// and the page shows "not listed" rather than "no".

export type EngineId = 'p10' | 'p13' | 'hyb'
export type GearboxId = 'manual' | 'dct' | 'auto'
export type PriceBasis = 'ex' | 'road'

export interface Engine {
  id: EngineId
  name: string
  power: string
  hp: number
  /** null means the source list gives no figure */
  nm: number | null
}

export const ENGINES: Record<EngineId, Engine> = {
  p10: { id: 'p10', name: '1.0 petrol', power: '100 hp', hp: 100, nm: 160 },
  p13: { id: 'p13', name: '1.3 petrol', power: '163 hp', hp: 163, nm: 280 },
  hyb: { id: 'hyb', name: '1.8 strong hybrid', power: '160 hp combined', hp: 160, nm: null },
}

export const GEARBOXES: Record<GearboxId, string> = {
  manual: 'Manual',
  dct: 'DCT',
  auto: 'Automatic',
}

export type TrimId =
  | 'authentic' | 'evolution' | 'adventure' | 'technoplus' | 'iconic'
  | 'h-evolution' | 'h-techno' | 'h-emotion'

export const TRIM_NAMES: Record<TrimId, string> = {
  authentic: 'Authentic',
  evolution: 'Evolution',
  adventure: 'Adventure',
  technoplus: 'Techno Plus',
  iconic: 'Iconic',
  'h-evolution': 'Hybrid Evolution',
  'h-techno': 'Hybrid Techno',
  'h-emotion': 'Hybrid Emotion',
}

export type FeatureGroup = 'Safety' | 'Driving' | 'Screens and sound' | 'Comfort' | 'Outside'
export const GROUPS: FeatureGroup[] = ['Safety', 'Driving', 'Screens and sound', 'Comfort', 'Outside']

/**
 * A feature is one row in the comparison. Most are simply listed or not listed.
 * Some hold a value that a higher trim replaces, such as wheels.
 */
export const FEATURES = {
  airbags: { group: 'Safety', label: 'Airbags' },
  esc: { group: 'Safety', label: 'Stability control' },
  tpms: { group: 'Safety', label: 'Tyre pressure monitor' },
  rearCamera: { group: 'Safety', label: 'Rear camera' },
  blindSpot: { group: 'Safety', label: 'Blind-spot warning' },
  frontSensors: { group: 'Safety', label: 'Front parking sensors' },
  adas: { group: 'Safety', label: 'Level 2 ADAS' },
  cam360: { group: 'Safety', label: '360-degree camera' },
  cruise: { group: 'Driving', label: 'Cruise control' },
  autoHold: { group: 'Driving', label: 'Auto-hold parking brake' },
  paddles: { group: 'Driving', label: 'Paddle shifters' },
  pushStart: { group: 'Driving', label: 'Push-button start' },
  keyless: { group: 'Driving', label: 'Keyless entry' },
  driverDisplay: { group: 'Screens and sound', label: 'Driver display' },
  touchscreen: { group: 'Screens and sound', label: 'Touchscreen' },
  wirelessPhone: { group: 'Screens and sound', label: 'Wireless CarPlay and Android Auto' },
  google: { group: 'Screens and sound', label: 'Google-enabled touchscreen' },
  connected: { group: 'Screens and sound', label: 'Connected car features' },
  speakers: { group: 'Screens and sound', label: 'Speakers' },
  charger: { group: 'Screens and sound', label: 'Wireless charger' },
  ac: { group: 'Comfort', label: 'Air conditioning' },
  sunroof: { group: 'Comfort', label: 'Panoramic sunroof' },
  ventSeats: { group: 'Comfort', label: 'Ventilated front seats' },
  powerSeats: { group: 'Comfort', label: 'Powered front seats' },
  leatherette: { group: 'Comfort', label: 'Leatherette seats' },
  ambient: { group: 'Comfort', label: 'Ambient lighting' },
  acoustic: { group: 'Comfort', label: 'Acoustic windshield' },
  tailgate: { group: 'Comfort', label: 'Powered tailgate' },
  wheels: { group: 'Outside', label: 'Wheels' },
  headlamps: { group: 'Outside', label: 'Headlamps' },
  fogLamps: { group: 'Outside', label: 'Fog lamps' },
  mirrors: { group: 'Outside', label: 'Auto-folding mirrors' },
  wipers: { group: 'Outside', label: 'Rain-sensing wipers' },
} satisfies Record<string, { group: FeatureGroup; label: string }>

export type FeatureId = keyof typeof FEATURES
export const FEATURE_IDS = Object.keys(FEATURES) as FeatureId[]

/** `true` = listed. A string = listed, with this value. */
export type FeatureValue = true | string
export type FeatureSet = Partial<Record<FeatureId, FeatureValue>>

interface Step {
  trim: TrimId
  adds: FeatureSet
  /** Only on this trim's DCT versions, and carried up to the DCT versions above it */
  dctAdds?: FeatureSet
}

const PETROL_LINE: Step[] = [
  {
    trim: 'authentic',
    adds: {
      airbags: '6 airbags', esc: true, tpms: true, headlamps: 'LED', wheels: '17-inch steel',
      driverDisplay: '7-inch', ac: 'Manual', keyless: true,
    },
  },
  {
    trim: 'evolution',
    adds: {
      touchscreen: '10.1-inch', wirelessPhone: true, speakers: '6 speakers', cruise: true,
      rearCamera: true, wheels: '17-inch alloy',
    },
    dctAdds: { autoHold: true, paddles: true },
  },
  {
    trim: 'adventure',
    adds: {
      sunroof: true, tailgate: true, ac: 'Dual-zone', pushStart: true, charger: true,
      fogLamps: 'LED', mirrors: true,
    },
  },
  {
    trim: 'technoplus',
    adds: {
      blindSpot: true, frontSensors: true, wheels: '18-inch alloy', driverDisplay: '10.25-inch',
      acoustic: true,
    },
  },
  {
    trim: 'iconic',
    adds: {
      adas: true, cam360: true, ventSeats: true, leatherette: true, wipers: true, google: true,
      ambient: true,
    },
  },
]

const HYBRID_LINE: Step[] = [
  {
    trim: 'h-evolution',
    adds: {
      touchscreen: '10.1-inch', driverDisplay: '7-inch', ac: 'Dual-zone', cruise: true,
      wheels: '18-inch', airbags: '6 airbags', rearCamera: true,
    },
  },
  { trim: 'h-techno', adds: { sunroof: true, pushStart: true, connected: true, headlamps: 'Full LED' } },
  {
    trim: 'h-emotion',
    adds: { driverDisplay: '10.25-inch', powerSeats: true, ventSeats: true, tailgate: true },
  },
]

/** The only things the source list says a car does NOT get. Everything else missing is "not listed". */
const HYBRID_RULED_OUT: FeatureId[] = ['cam360', 'adas']

export interface Variant {
  id: string
  trim: TrimId
  name: string
  engine: EngineId
  gearbox: GearboxId
  ex: number
  road: number
  /** Extra ex-showroom cost of dual-tone paint. Its on-road cost isn't listed. */
  dualTone?: number
  features: FeatureSet
  /** What this trim adds over the one below it in the same line */
  adds: FeatureId[]
  ruledOut: FeatureId[]
}

export const DUAL_TONE_EX = 20000

const ROWS: [TrimId, EngineId, GearboxId, number, number][] = [
  ['authentic', 'p10', 'manual', 1049000, 1304102],
  ['evolution', 'p10', 'manual', 1169000, 1452152],
  ['adventure', 'p10', 'manual', 1299000, 1612540],
  ['evolution', 'p13', 'manual', 1299000, 1619672],
  ['adventure', 'p13', 'manual', 1399000, 1743222],
  ['evolution', 'p13', 'dct', 1449000, 1804997],
  ['technoplus', 'p13', 'manual', 1529000, 1903838],
  ['adventure', 'p13', 'dct', 1539000, 1916193],
  ['technoplus', 'p13', 'dct', 1669000, 2076808],
  ['iconic', 'p13', 'manual', 1699000, 2113873],
  ['h-evolution', 'hyb', 'auto', 1699000, 2133331],
  ['iconic', 'p13', 'dct', 1849000, 2299198],
  ['h-techno', 'hyb', 'auto', 1899000, 2380784],
  ['h-emotion', 'hyb', 'auto', 1949000, 2442647],
]

function buildFeatures(trim: TrimId, gearbox: GearboxId) {
  const line = trim.startsWith('h-') ? HYBRID_LINE : PETROL_LINE
  const features: FeatureSet = {}
  let adds: FeatureId[] = []
  for (const step of line) {
    const now = { ...step.adds, ...(gearbox === 'dct' ? step.dctAdds : undefined) }
    Object.assign(features, now)
    adds = Object.keys(now) as FeatureId[]
    if (step.trim === trim) break
  }
  return { features, adds }
}

/** The budget slider's ends. The top end means any budget. */
export const BUDGET_RANGE: Record<PriceBasis, [number, number]> = { ex: [1040000, 1950000], road: [1300000, 2450000] }

export const VARIANTS: Variant[] = ROWS.map(([trim, engine, gearbox, ex, road]) => ({
  id: `${trim}-${engine}-${gearbox}`,
  trim,
  name: TRIM_NAMES[trim],
  engine,
  gearbox,
  ex,
  road,
  ...(trim === 'technoplus' || trim === 'iconic' ? { dualTone: DUAL_TONE_EX } : {}),
  ...buildFeatures(trim, gearbox),
  ruledOut: engine === 'hyb' ? HYBRID_RULED_OUT : [],
}))

export const variantById = (id: string) => VARIANTS.find((v) => v.id === id)

/** "1.3 petrol, DCT" */
export const drivetrain = (v: Variant) =>
  `${ENGINES[v.engine].name}, ${v.gearbox === 'dct' ? 'DCT' : GEARBOXES[v.gearbox].toLowerCase()}`

/** "Evolution 1.3 DCT", short enough for a dropdown and always unique */
export const shortName = (v: Variant) =>
  v.engine === 'hyb' ? v.name : `${v.name} ${ENGINES[v.engine].name.split(' ')[0]} ${GEARBOXES[v.gearbox]}`

export const price = (v: Variant, basis: PriceBasis) => (basis === 'ex' ? v.ex : v.road)

/** Cheapest first. Equal ex-showroom prices are settled by the on-road price. */
export const byPrice = (basis: PriceBasis) => (a: Variant, b: Variant) =>
  price(a, basis) - price(b, basis) || a.road - b.road

export interface Filters {
  budget: number
  engines: EngineId[]
  gearboxes: GearboxId[]
}

export const filterVariants = (f: Filters, basis: PriceBasis) =>
  VARIANTS.filter(
    (v) => price(v, basis) <= f.budget && f.engines.includes(v.engine) && f.gearboxes.includes(v.gearbox),
  ).sort(byPrice(basis))

export const NOT_LISTED = 'Not listed'

export function featureText(v: Variant, id: FeatureId): string {
  const value = v.features[id]
  if (value === true) return 'Yes'
  if (value) return value
  return v.ruledOut.includes(id) ? 'No' : NOT_LISTED
}

export interface Upgrade {
  diff: number
  gains: FeatureId[]
  changes: { id: FeatureId; from: string; to: string }[]
  /** Listed on the first car, but not on the second */
  /** On the new car's list, but the old car's sources don't mention it either way */
  unconfirmed: FeatureId[]
  dropped: { id: FeatureId; ruledOut: boolean }[]
  hp: number
  /** null when either car has no torque figure listed */
  nm: number | null
}

export function upgrade(from: Variant, to: Variant, basis: PriceBasis): Upgrade {
  const gains: FeatureId[] = []
  const unconfirmed: FeatureId[] = []
  // petrol trims build on each other, and so do hybrids; across the two, a gap in one list proves nothing
  const sure = (from.engine === 'hyb') === (to.engine === 'hyb')
  const changes: Upgrade['changes'] = []
  const dropped: Upgrade['dropped'] = []
  for (const id of FEATURE_IDS) {
    const a = from.features[id]
    const b = to.features[id]
    if (!a && b) (sure || from.ruledOut.includes(id) ? gains : unconfirmed).push(id)
    else if (a && !b) dropped.push({ id, ruledOut: to.ruledOut.includes(id) })
    else if (a && b && a !== b) changes.push({ id, from: featureText(from, id), to: featureText(to, id) })
  }
  const nmA = ENGINES[from.engine].nm
  const nmB = ENGINES[to.engine].nm
  return {
    diff: price(to, basis) - price(from, basis),
    gains,
    unconfirmed,
    changes,
    dropped,
    hp: ENGINES[to.engine].hp - ENGINES[from.engine].hp,
    nm: nmA === null || nmB === null ? null : nmB - nmA,
  }
}

/** Hybrid introductory prices hold for deliveries until 31 Dec 2026, 23:59 IST. */
export const HYBRID_OFFER_ENDS = Date.parse('2026-12-31T23:59:00+05:30')
export const hybridOfferOpen = (now: number) => now < HYBRID_OFFER_ENDS

const inr = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 })
export const rupees = (n: number) => `₹${inr.format(Math.round(n))}`

export const SOURCES = [
  ['CarDekho: Bangalore prices', 'https://www.cardekho.com/renault/duster/price-in-bangalore'],
  ['Autocar India: Bangalore prices', 'https://www.autocarindia.com/cars/renault/duster/price-in-bangalore'],
  ['Autocar India: which variant to buy', 'https://www.autocarindia.com/auto-features/which-variant-of-the-2026-renault-duster-should-you-buy-440349'],
  ['Autocar India: hybrid launch', 'https://www.autocarindia.com/car-news/renault-duster-hybrid-launched-at-rs-1699-lakh-441073'],
  ['MotorBeam: January 2027 price rise', 'https://www.motorbeam.com/renault-car-price-hike-january-2027/'],
] as const
