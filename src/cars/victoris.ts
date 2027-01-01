// Every Victoris price, spec and feature on the site comes from this file.
//
// How each entry was settled (checked on 29 Dec 2026):
// - Prices: the ex-showroom prices are the same on CarDekho and Autocar India. On-road prices are CarDekho's, as for the Duster.
// - Features: Maruti Suzuki's own feature sheet, photographed by RushLane at the launch in September 2025, checked against
//   the launch lists (Autocar India, RushLane, 91Wheels) and the current spec sheets (CarDekho, Autocar India).
// - Where those disagree, the maker's sheet decides if another source backs it. If both current spec sheets say something
//   else, the car may have changed since, so it is "disputed". docs/victoris-dealer-checklist.md holds both sides.
import { type CarInfo, type Engine, type EngineId, type FeatureId, type FeatureSet, type GearboxId, type Variant } from './types'

export const VICTORIS_ENGINES = {
  k15: { id: 'k15', name: '1.5 petrol', fuel: 'petrol', power: '103 PS', hp: 103, unit: 'PS', nm: 139 },
  k15c: { id: 'k15c', name: '1.5 CNG', fuel: 'cng', power: '88 PS on CNG', hp: 88, unit: 'PS', nm: 121.5 },
  m15h: { id: 'm15h', name: '1.5 strong hybrid', fuel: 'hybrid', power: '116 PS combined', hp: 116, unit: 'PS', nm: null },
} satisfies Partial<Record<EngineId, Engine>>

type Line = keyof typeof VICTORIS_ENGINES
type Trim = 'lxi' | 'vxi' | 'zxi' | 'zxi-o' | 'zxi-plus' | 'zxi-plus-o'
interface Spec { trim: Trim; engine: Line; gearbox: GearboxId; awd: boolean }

const NAMES: Record<Trim, string> = { lxi: 'LXi', vxi: 'VXi', zxi: 'ZXi', 'zxi-o': 'ZXi(O)', 'zxi-plus': 'ZXi+', 'zxi-plus-o': 'ZXi+(O)' }
/** The (O) trims add a sunroof to the trim before them; ZXi+ builds on the plain ZXi */
const BELOW: Record<Trim, Trim | null> = { lxi: null, vxi: 'lxi', zxi: 'vxi', 'zxi-o': 'zxi', 'zxi-plus': 'zxi', 'zxi-plus-o': 'zxi-plus' }

const SUNROOF: FeatureSet = { sunroof: true }
const ADDS: Record<Trim, (s: Spec) => FeatureSet> = {
  lxi: () => ({
    airbags: '6 airbags', esc: true, rearSensors: true, headlamps: 'Halogen projector', wheels: '17-inch steel',
    driverDisplay: '4.2-inch', touchscreen: '7-inch', wirelessPhone: true, speakers: '2 speakers', ac: 'Automatic', rearAc: true,
    pushStart: true, keyless: true,
  }),
  vxi: ({ engine, gearbox }) => ({
    rearCamera: true, tpms: true, cruise: true, connected: true, speakers: '2 speakers, 2 tweeters',
    ...(engine === 'm15h' ? { driverDisplay: '10.25-inch', driveModes: true } : {}),
    ...(engine === 'k15' && gearbox === 'auto' ? { autoHold: true, paddles: true } : {}),
  }),
  zxi: () => ({
    headlamps: 'LED projector', fogLamps: 'LED', wheels: '17-inch alloy', driverDisplay: '10.25-inch', tailgate: true, charger: true,
  }),
  'zxi-o': () => SUNROOF,
  'zxi-plus': ({ engine, gearbox, awd }) => ({
    frontSensors: true, cam360: true, hud: true, touchscreen: '10.1-inch', speakers: '8-speaker Infinity', ventSeats: true,
    powerSeats: 'Driver’s seat only', leatherette: true, ambient: '64-colour', mirrors: true, wheels: '17-inch machined alloy',
    ...(engine === 'k15' && gearbox === 'auto' ? { adas: true, blindSpot: true } : {}),
    ...(awd ? { awd: true, hillDescent: true } : {}),
  }),
  'zxi-plus-o': () => SUNROOF,
}

/** What the maker's sheet and a second source say a variant goes without, unless its own list has it */
const NOT_ON: [FeatureId[], (s: Spec) => boolean][] = [
  [['awd', 'hillDescent', 'adas', 'sunroof'], () => true],
  [['driveModes'], ({ engine }) => engine !== 'm15h'],
  [['autoHold', 'paddles', 'blindSpot'], () => true],
  [['rearCamera', 'tpms', 'cruise', 'connected'], ({ trim }) => trim === 'lxi'],
  [['charger', 'fogLamps', 'tailgate', 'leatherette'], ({ trim }) => trim === 'lxi' || trim === 'vxi'],
  [['frontSensors', 'cam360', 'hud', 'ventSeats', 'powerSeats', 'ambient', 'mirrors'], ({ trim }) => !trim.startsWith('zxi-plus')],
]

const DISPUTES: [FeatureId, (s: Spec) => boolean][] = [
  ['leatherette', ({ trim }) => trim === 'zxi' || trim === 'zxi-o'],
]

const listFor = (s: Spec): FeatureSet => {
  const below = BELOW[s.trim]
  return { ...(below ? listFor({ ...s, trim: below }) : {}), ...ADDS[s.trim](s) }
}

// trim, engine, gearbox, all-wheel drive, ex-showroom, on-road, then dual-tone paint's extra cost on each
const ROWS: [Trim, Line, GearboxId, boolean, number, number, number?, number?][] = [
  ['lxi', 'k15', 'manual', false, 1059900, 1324264],
  ['lxi', 'k15c', 'manual', false, 1164900, 1453991],
  ['vxi', 'k15', 'manual', false, 1179900, 1472524],
  ['vxi', 'k15c', 'manual', false, 1284900, 1602251],
  ['vxi', 'k15', 'auto', false, 1340900, 1671439],
  ['zxi', 'k15', 'manual', false, 1361900, 1697385, 15400, 19027],
  ['zxi-o', 'k15', 'manual', false, 1369000, 1706157, 15400, 19027],
  ['zxi', 'k15c', 'manual', false, 1466900, 1827113, 15400, 19027],
  ['zxi', 'k15', 'auto', false, 1517900, 1890123, 15400, 19027],
  ['zxi-o', 'k15', 'auto', false, 1525000, 1898895, 15400, 19027],
  ['zxi-plus', 'k15', 'manual', false, 1538900, 1916069, 15400, 19027],
  ['zxi-plus-o', 'k15', 'manual', false, 1548000, 1927312, 15400, 19027],
  ['vxi', 'm15h', 'auto', false, 1642900, 2044561],
  ['zxi-plus', 'k15', 'auto', false, 1733900, 2156991, 5400, 6672],
  ['zxi-plus-o', 'k15', 'auto', false, 1743000, 2168235, 15400, 19027],
  ['zxi', 'm15h', 'auto', false, 1784900, 2220002, 15400, 19027],
  ['zxi-o', 'm15h', 'auto', false, 1843900, 2292897, 15400, 19026],
  ['zxi-plus', 'k15', 'auto', true, 1868900, 2323785, 15400, 19027],
  ['zxi-plus-o', 'k15', 'auto', true, 1926900, 2395444, 15400, 19027],
  ['zxi-plus', 'm15h', 'auto', false, 1951900, 2426331, 15400, 19027],
  ['zxi-plus-o', 'm15h', 'auto', false, 1998900, 2484400, 0, 0],
]

const VARIANTS: Variant[] = ROWS.map(([trim, engine, gearbox, awd, ex, road, dualTone, dualToneRoad]) => {
  const spec: Spec = { trim, engine, gearbox, awd }
  const features = listFor(spec)
  const below = BELOW[trim]
  const before = below ? listFor({ ...spec, trim: below }) : {}
  const disputed = DISPUTES.filter(([, on]) => on(spec)).map(([id]) => id)
  const kind = engine === 'k15c' ? 'CNG' : engine === 'm15h' ? 'Hybrid' : gearbox === 'manual' ? 'Petrol Manual' : `Petrol Automatic${awd ? ' AWD' : ''}`
  return {
    id: `victoris-${trim}-${engine}-${gearbox}${awd ? '-awd' : ''}`,
    trim,
    name: NAMES[trim],
    short: `${NAMES[trim]} ${kind}`,
    engine,
    gearbox,
    ex,
    road,
    ...(dualTone === undefined ? {} : { dualTone, dualToneRoad }),
    features,
    adds: (Object.keys(features) as FeatureId[]).filter((id) => features[id] !== before[id]),
    first: below === null,
    disputed,
    ruledOut: NOT_ON.filter(([, on]) => on(spec)).flatMap(([ids]) => ids).filter((id) => !features[id] && !disputed.includes(id)),
    ...(engine === 'm15h' ? { note: 'The Aurum Edition adds ₹22,990 ex-showroom.' } : {}),
  }
})

export const VICTORIS: CarInfo = {
  id: 'victoris',
  maker: 'Maruti',
  name: 'Victoris',
  path: 'victoris/',
  model: { hero: 'victoris-zxi-plus-o-k15-auto', dual: true },
  engines: ['k15', 'k15c', 'm15h'],
  gearboxes: ['manual', 'auto'],
  fuels: ['petrol', 'cng', 'hybrid'],
  variants: VARIANTS,
  wants: {
    sunroof: 'a panoramic sunroof',
    cam360: 'a 360-degree camera',
    adas: 'Level 2 ADAS',
    awd: 'all-wheel drive',
    blindSpot: 'blind-spot warning',
    rearCamera: 'a rear camera',
    frontSensors: 'front parking sensors',
    cruise: 'cruise control',
    autoHold: 'an auto-hold parking brake',
    hud: 'a head-up display',
    charger: 'a wireless charger',
    ventSeats: 'ventilated front seats',
    powerSeats: 'a powered driver’s seat',
    leatherette: 'leatherette seats',
    tailgate: 'a powered tailgate',
  },
  quick: [
    { text: 'An automatic with a sunroof', gear: 'auto', wants: ['sunroof'] },
    { text: 'All-wheel drive', wants: ['awd'] },
    { text: 'A CNG', fuel: 'cng' },
  ],
  budget: { ex: [1050000, 2000000], road: [1320000, 2490000] },
  // Never change these four: links without them were shared with these cars in mind
  start: {
    picked: 'victoris-zxi-o-k15-manual',
    compare: ['victoris-zxi-o-k15-auto', 'victoris-zxi-m15h-auto'],
    from: 'victoris-vxi-k15-manual', to: 'victoris-zxi-k15-manual',
  },
  sources: [
    ['CarDekho: Bangalore prices', 'https://www.cardekho.com/maruti/victoris/price-in-bangalore'],
    ['Autocar India: Bangalore prices', 'https://www.autocarindia.com/cars/maruti-suzuki/victoris/price-in-bangalore'],
    ['Autocar India: variants and spec sheets', 'https://www.autocarindia.com/cars/maruti-suzuki/victoris/variants'],
    ['Autocar India: which trim to buy', 'https://www.autocarindia.com/auto-features/maruti-victoris-variants-and-features-explained-437003'],
    ['RushLane: Maruti Suzuki’s feature sheet, variants and photos', 'https://www.rushlane.com/new-maruti-victoris-variants-features-specs-mileage-12529405.html'],
    ['91Wheels: features by variant', 'https://www.91wheels.com/news/maruti-victoris-variant-wise-features-panoramic-sunroof-adas-more'],
    ['Autocar India: January 2027 price rise', 'https://www.autocarindia.com/car-news/maruti-to-hike-prices-by-up-to-rs-30000-in-january-2027-441599'],
  ],
  checked: 'Prices checked on 1 Jan 2027, before any January price list was out. On-road prices are estimates; confirm with a dealer. Maruti Suzuki has announced increases of up to ₹30,000 on some models from January 2027, and hasn’t said whether the Victoris is one of them.',
  about: [
    'This is an unofficial guide. It isn’t made, approved or sponsored by Maruti Suzuki. Maruti Suzuki and Victoris are names that belong to their owner.',
    'The 3D car is a hand-built likeness, not an official model. Its paint shows the engine and isn’t a Maruti Suzuki colour. The wheel covers on LXi and VXi are a plain stand-in, because our sources don’t show the real ones. Other small details may differ too, so go by the feature lists. The parts you see inside are a simple diagram.',
    '“Sources differ” means the sources we checked contradict each other, so ask a dealer before you count on that feature.',
  ],
}
