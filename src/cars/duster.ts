// Every Duster price, spec and feature on the site comes from this file.
// Nothing here is inferred: if the source list doesn't mention something, no trim gets it,
// and the page shows "not listed" rather than "no".
import { GEARBOXES, type CarInfo, type Engine, type EngineId, type FeatureId, type FeatureSet, type GearboxId, type Variant } from './types'

export const DUSTER_ENGINES = {
  p10: { id: 'p10', name: '1.0 petrol', fuel: 'petrol', power: '100 hp', hp: 100, unit: 'hp', nm: 160 },
  p13: { id: 'p13', name: '1.3 petrol', fuel: 'petrol', power: '163 hp', hp: 163, unit: 'hp', nm: 280 },
  hyb: { id: 'hyb', name: '1.8 strong hybrid', fuel: 'hybrid', power: '160 hp combined', hp: 160, unit: 'hp', nm: null },
} satisfies Partial<Record<EngineId, Engine>>

type TrimId =
  | 'authentic' | 'evolution' | 'adventure' | 'technoplus' | 'iconic'
  | 'h-evolution' | 'h-techno' | 'h-emotion'

const TRIM_NAMES: Record<TrimId, string> = {
  authentic: 'Authentic',
  evolution: 'Evolution',
  adventure: 'Adventure',
  technoplus: 'Techno Plus',
  iconic: 'Iconic',
  'h-evolution': 'Hybrid Evolution',
  'h-techno': 'Hybrid Techno',
  'h-emotion': 'Hybrid Emotion',
}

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

const DUAL_TONE_EX = 20000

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

const VARIANTS: Variant[] = ROWS.map(([trim, engine, gearbox, ex, road]) => ({
  id: `${trim}-${engine}-${gearbox}`,
  trim,
  name: TRIM_NAMES[trim],
  short: engine === 'hyb' ? TRIM_NAMES[trim] : `${TRIM_NAMES[trim]} ${engine === 'p10' ? '1.0' : '1.3'} ${GEARBOXES[gearbox]}`,
  engine,
  gearbox,
  ex,
  road,
  ...(trim === 'technoplus' || trim === 'iconic' ? { dualTone: DUAL_TONE_EX } : {}),
  ...buildFeatures(trim, gearbox),
  first: trim === 'authentic' || trim === 'h-evolution',
  disputed: [],
  ...(engine === 'hyb' ? { intro: true } : {}),
  ...(trim === 'iconic' ? { note: 'The Iconic Launch Edition costs the same as the dual-tone Iconic.' } : {}),
  ruledOut: engine === 'hyb' ? HYBRID_RULED_OUT : [],
}))

export const DUSTER: CarInfo = {
  id: 'duster',
  maker: 'Renault',
  name: 'Duster',
  path: '',
  model: { hero: 'iconic-p13-dct' },
  engines: ['p10', 'p13', 'hyb'],
  gearboxes: ['manual', 'dct', 'auto'],
  fuels: ['petrol', 'hybrid'],
  variants: VARIANTS,
  wants: {
    sunroof: 'a panoramic sunroof',
    cam360: 'a 360-degree camera',
    adas: 'Level 2 ADAS',
    blindSpot: 'blind-spot warning',
    rearCamera: 'a rear camera',
    frontSensors: 'front parking sensors',
    cruise: 'cruise control',
    autoHold: 'an auto-hold parking brake',
    wirelessPhone: 'wireless CarPlay and Android Auto',
    charger: 'a wireless charger',
    ventSeats: 'ventilated front seats',
    powerSeats: 'powered front seats',
    leatherette: 'leatherette seats',
    tailgate: 'a powered tailgate',
  },
  quick: [
    { text: 'An automatic with a sunroof', gear: 'auto', wants: ['sunroof'] },
    { text: 'A 360-degree camera and Level 2 ADAS', wants: ['cam360', 'adas'] },
    { text: 'A hybrid', fuel: 'hybrid' },
  ],
  budget: { ex: [1040000, 1950000], road: [1300000, 2450000] },
  // Never change these four: links without them were shared with these cars in mind
  start: {
    picked: 'adventure-p13-manual',
    compare: ['evolution-p13-dct', 'h-techno-hyb-auto'],
    from: 'evolution-p13-manual', to: 'adventure-p13-manual',
  },
  sources: [
    ['CarDekho: Bangalore prices', 'https://www.cardekho.com/renault/duster/price-in-bangalore'],
    ['Autocar India: Bangalore prices', 'https://www.autocarindia.com/cars/renault/duster/price-in-bangalore'],
    ['Autocar India: which variant to buy', 'https://www.autocarindia.com/auto-features/which-variant-of-the-2026-renault-duster-should-you-buy-440349'],
    ['Autocar India: hybrid launch', 'https://www.autocarindia.com/car-news/renault-duster-hybrid-launched-at-rs-1699-lakh-441073'],
    ['MotorBeam: January 2027 price rise', 'https://www.motorbeam.com/renault-car-price-hike-january-2027/'],
  ],
  checked: 'Prices checked on 1 Jan 2027, before any January price list was out. On-road prices are estimates; confirm with a dealer. Renault has announced increases of up to 3.5% from January 2027. It hasn’t published new prices yet, including what the hybrids cost now that their introductory offer has ended.',
  about: [
    'This is an unofficial guide. It isn’t made, approved or sponsored by Renault. Renault and Duster are names that belong to their owner.',
    'The 3D car is a hand-built likeness, not an official model. Its paint shows the engine and isn’t a Renault colour. Small details may differ from the car you see at a dealer, so go by the feature lists. The parts you see inside are a simple diagram.',
  ],
}
