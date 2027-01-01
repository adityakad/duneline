// Every Sierra price, spec and feature on the site comes from this file. It covers the petrol and diesel cars, not the Sierra EV.
//
// How each entry was settled (checked on 29 Dec 2026):
// - Prices: CarDekho's, as for the other cars. Autocar India lists the same variants at exactly ₹10,000 less each; its
//   December articles give CarDekho's range, so its Bangalore page looks out of date.
// - Dark editions: the spec sheets show no feature that a Dark has and its plain twin doesn't, so Dark is an option here, not a variant.
// - Features: the current spec sheets (CarDekho, Autocar India), Tata's own sheet for the L trims (photographed by RushLane
//   in September 2026) and the launch lists (91Wheels, RushLane, Autocar India).
// - One source against two or more loses. An even split is "disputed". docs/sierra-dealer-checklist.md holds both sides.
import { type CarInfo, type Engine, type EngineId, type FeatureId, type FeatureSet, type GearboxId, type Variant } from './types'

export const SIERRA_ENGINES = {
  s15: { id: 's15', name: '1.5 petrol', fuel: 'petrol', power: '106 hp', hp: 106, unit: 'hp', nm: 145 },
  s15t: { id: 's15t', name: '1.5 turbo-petrol', fuel: 'petrol', power: '160 hp', hp: 160, unit: 'hp', nm: 255 },
  s15d: { id: 's15d', name: '1.5 diesel', fuel: 'diesel', power: '118 hp', hp: 118, unit: 'hp', nm: 260 },
} satisfies Partial<Record<EngineId, Engine>>
const DIESEL_AUTO_NM = 280

type Line = keyof typeof SIERRA_ENGINES
type Trim = 'smart-plus' | 'smart-plus-l' | 'pure' | 'pure-l' | 'pure-l-o' | 'pure-plus-l' | 'adventure-plus' | 'adventure-plus-l' | 'accomplished' | 'accomplished-plus'
interface Spec { trim: Trim; engine: Line; gearbox: GearboxId }

const NAMES: Record<Trim, string> = {
  'smart-plus': 'Smart+', 'smart-plus-l': 'Smart+ L', pure: 'Pure', 'pure-l': 'Pure L', 'pure-l-o': 'Pure L (O)', 'pure-plus-l': 'Pure+ L',
  'adventure-plus': 'Adventure+', 'adventure-plus-l': 'Adventure+ L', accomplished: 'Accomplished', 'accomplished-plus': 'Accomplished+',
}
/** Adventure+ has fabric seats, so it builds on Pure and not on the L trims */
const BELOW: Record<Trim, Trim | null> = {
  'smart-plus': null, 'smart-plus-l': 'smart-plus', pure: 'smart-plus', 'pure-l': 'pure', 'pure-l-o': 'pure-l', 'pure-plus-l': 'pure-l-o',
  'adventure-plus': 'pure', 'adventure-plus-l': 'adventure-plus', accomplished: 'adventure-plus-l', 'accomplished-plus': 'accomplished',
}

const COVERS = '17-inch steel with covers'
const ADDS: Record<Trim, (s: Spec) => FeatureSet> = {
  'smart-plus': () => ({
    airbags: '6 airbags', esc: true, rearSensors: true, headlamps: 'LED projector', wheels: '17-inch steel', driverDisplay: '4-inch',
    ac: 'Single-zone', rearAc: true, autoHold: true, pushStart: true, keyless: true,
  }),
  'smart-plus-l': () => ({ leatherette: true, mirrors: true, wheels: COVERS }),
  pure: ({ engine, gearbox }) => ({
    touchscreen: '10.25-inch', wirelessPhone: true, speakers: '8 speakers', rearCamera: true, tpms: true, cruise: true, hillDescent: true, mirrors: true, wheels: COVERS,
    ...(engine === 's15' ? {} : { driveModes: true }),
    ...(gearbox === 'manual' ? {} : { paddles: true }),
  }),
  'pure-l': () => ({ leatherette: true, wheels: '17-inch alloy' }),
  'pure-l-o': () => ({ sunroof: true, wipers: true }),
  'pure-plus-l': () => ({ ventSeats: true, powerSeats: 'Driver’s seat only', ac: 'Dual-zone' }),
  'adventure-plus': ({ engine }) => ({
    sunroof: true, wipers: true, ac: 'Dual-zone', wheels: engine === 's15' ? '17-inch alloy' : '18-inch alloy', touchscreen: '12.3-inch',
    driverDisplay: '10.25-inch', cam360: true, blindView: true, frontSensors: true, fogLamps: 'LED', ambient: true, terrain: true,
  }),
  'adventure-plus-l': () => ({ leatherette: true, ventSeats: true, powerSeats: 'Driver’s seat only', charger: true }),
  accomplished: ({ engine, gearbox }) => ({
    adas: true, hud: true, speakers: '12-speaker JBL', ...(gearbox === 'manual' ? {} : { cruise: 'Adaptive' }), ...(engine === 's15' ? {} : { wheels: '19-inch alloy' }),
  }),
  'accomplished-plus': () => ({ blindSpot: true, connected: true, passengerScreen: true, tailgate: true }),
}

const SMART: Trim[] = ['smart-plus', 'smart-plus-l']
const HIGH: Trim[] = ['adventure-plus', 'adventure-plus-l', 'accomplished', 'accomplished-plus']
/** What the sources say a variant goes without, unless its own list has it */
const NOT_ON: [FeatureId[], (s: Spec) => boolean][] = [
  [['awd', 'adas', 'hud', 'blindSpot', 'connected', 'passengerScreen', 'tailgate', 'charger', 'ventSeats', 'powerSeats', 'leatherette', 'sunroof', 'wipers'], () => true],
  [['paddles'], ({ gearbox }) => gearbox === 'manual'],
  [['driveModes', 'touchscreen', 'wirelessPhone', 'speakers', 'rearCamera', 'tpms', 'cruise', 'hillDescent', 'mirrors'], ({ trim }) => SMART.includes(trim)],
  [['cam360', 'blindView', 'frontSensors', 'fogLamps', 'ambient', 'terrain'], ({ trim }) => !HIGH.includes(trim)],
]

const DISPUTES: [FeatureId, (s: Spec) => boolean][] = [
  ['powerSeats', ({ trim }) => trim === 'pure-l-o'],
  ['driveModes', ({ trim, engine }) => engine === 's15' && !SMART.includes(trim)],
]

const listFor = (s: Spec): FeatureSet => {
  const below = BELOW[s.trim]
  return { ...(below ? listFor({ ...s, trim: below }) : {}), ...ADDS[s.trim](s) }
}

function noteFor({ trim, gearbox }: Spec): string | undefined {
  if (trim === 'accomplished-plus') return `Its ADAS has 22 functions, against 13 on the Accomplished.${gearbox === 'manual' ? ADAPTIVE : ''}`
  if (trim === 'accomplished') return `Its ADAS has 13 functions, against 22 on the Accomplished+.${gearbox === 'manual' ? ADAPTIVE : ''}`
  if (!HIGH.includes(trim) && trim !== 'pure-plus-l') return 'Our sources contradict each other on whether its AC is automatic or manual.'
}
const ADAPTIVE = ' Our sources contradict each other on whether the cruise control on manuals is adaptive.'

// trim, engine, gearbox, ex-showroom, on-road, then the Dark edition's extra cost on each
const ROWS: [Trim, Line, GearboxId, number, number, number?, number?][] = [
  ['smart-plus', 's15', 'manual', 1159000, 1446702],
  ['smart-plus-l', 's15', 'manual', 1209000, 1508477],
  ['smart-plus', 's15d', 'manual', 1309000, 1632027],
  ['pure', 's15', 'manual', 1324000, 1650559],
  ['smart-plus-l', 's15d', 'manual', 1359000, 1693802],
  ['pure-l', 's15', 'manual', 1389000, 1730867, 20000, 24710],
  ['pure-l-o', 's15', 'manual', 1439000, 1792642, 30000, 37065],
  ['pure', 's15', 'dct', 1459000, 1817352],
  ['pure', 's15d', 'manual', 1469000, 1829707],
  ['pure-l', 's15', 'dct', 1509000, 1879128, 20000, 24710],
  ['pure-plus-l', 's15', 'manual', 1509000, 1879128, 30000, 37065],
  ['pure-l', 's15d', 'manual', 1534000, 1910015, 20000, 24710],
  ['pure-l-o', 's15', 'dct', 1569000, 1953258, 30000, 37065],
  ['pure-l-o', 's15d', 'manual', 1584000, 1971790, 30000, 37065],
  ['pure', 's15d', 'auto', 1609000, 2002678],
  ['adventure-plus', 's15', 'manual', 1624000, 2021210],
  ['pure-plus-l', 's15', 'dct', 1639000, 2039743, 30000, 37065],
  ['pure-plus-l', 's15d', 'manual', 1654000, 2058275, 30000, 37065],
  ['adventure-plus-l', 's15', 'manual', 1709000, 2126228, 30000, 37065],
  ['pure-l-o', 's15d', 'auto', 1709000, 2126228, 35000, 43242],
  ['adventure-plus', 's15d', 'manual', 1744000, 2169470],
  ['adventure-plus', 's15', 'dct', 1754000, 2181825],
  ['pure-plus-l', 's15d', 'auto', 1784000, 2218890, 30000, 37065],
  ['accomplished', 's15', 'manual', 1809000, 2249778, 30000, 37065],
  ['adventure-plus', 's15t', 'auto', 1824000, 2268310],
  ['adventure-plus-l', 's15d', 'manual', 1829000, 2274488, 30000, 37065],
  ['adventure-plus-l', 's15', 'dct', 1839000, 2286843, 30000, 37065],
  ['adventure-plus', 's15d', 'auto', 1874000, 2330085],
  ['adventure-plus-l', 's15t', 'auto', 1909000, 2373329, 30000, 37065],
  ['accomplished', 's15d', 'manual', 1909000, 2373329, 30000, 37065],
  ['adventure-plus-l', 's15d', 'auto', 1959000, 2435104, 30000, 37065],
  ['accomplished', 's15t', 'auto', 2009000, 2519179, 30000, 37398],
  ['accomplished', 's15d', 'auto', 2009000, 2519179, 30000, 37398],
  ['accomplished-plus', 's15d', 'manual', 2039000, 2556577, 30000, 37398],
  ['accomplished-plus', 's15t', 'auto', 2109000, 2643839, 30000, 37398],
  ['accomplished-plus', 's15d', 'auto', 2139000, 2681237, 30000, 37398],
]

const VARIANTS: Variant[] = ROWS.map(([trim, engine, gearbox, ex, road, darkEx, darkRoad]) => {
  const spec: Spec = { trim, engine, gearbox }
  const features = listFor(spec)
  const below = BELOW[trim]
  const before = below ? listFor({ ...spec, trim: below }) : {}
  const disputed = DISPUTES.filter(([, on]) => on(spec)).map(([id]) => id)
  const note = noteFor(spec)
  return {
    id: `sierra-${trim}-${engine}-${gearbox}`,
    trim,
    name: NAMES[trim],
    short: `${NAMES[trim]} ${{ s15: 'Petrol', s15t: 'Turbo', s15d: 'Diesel' }[engine]} ${{ manual: 'Manual', dct: 'DCT', auto: 'Automatic' }[gearbox]}`,
    engine,
    gearbox,
    ex,
    road,
    ...(engine === 's15d' && gearbox === 'auto' ? { nm: DIESEL_AUTO_NM } : {}),
    ...(darkEx && darkRoad ? { edition: { ex: darkEx, road: darkRoad } } : {}),
    features,
    adds: (Object.keys(features) as FeatureId[]).filter((id) => features[id] !== before[id]),
    first: below === null,
    disputed,
    ruledOut: NOT_ON.filter(([, on]) => on(spec)).flatMap(([ids]) => ids).filter((id) => !features[id] && !disputed.includes(id)),
    ...(note ? { note } : {}),
  }
})

export const SIERRA: CarInfo = {
  id: 'sierra',
  maker: 'Tata',
  name: 'Sierra',
  path: 'sierra/',
  model: { hero: 'sierra-accomplished-plus-s15t-auto' },
  engines: ['s15', 's15t', 's15d'],
  gearboxes: ['manual', 'dct', 'auto'],
  fuels: ['petrol', 'diesel'],
  variants: VARIANTS,
  edition: { name: 'Dark', changes: 'It changes the paint and trim; the spec sheets list no extra features.' },
  wants: {
    sunroof: 'a panoramic sunroof',
    cam360: 'a 360-degree camera',
    adas: 'Level 2 ADAS',
    blindSpot: 'blind-spot warning',
    rearCamera: 'a rear camera',
    frontSensors: 'front parking sensors',
    cruise: 'cruise control',
    driveModes: 'drive modes',
    hud: 'a head-up display',
    charger: 'a wireless charger',
    ventSeats: 'ventilated front seats',
    powerSeats: 'a powered driver’s seat',
    leatherette: 'leatherette seats',
    connected: 'connected car features',
    tailgate: 'a powered tailgate',
  },
  quick: [
    { text: 'An automatic with a sunroof', gear: 'auto', wants: ['sunroof'] },
    { text: 'A diesel automatic', gear: 'auto', fuel: 'diesel' },
    { text: 'A 360-degree camera', wants: ['cam360'] },
  ],
  budget: { ex: [1150000, 2150000], road: [1440000, 2690000] },
  // Never change these four: links without them were shared with these cars in mind
  start: {
    picked: 'sierra-pure-l-o-s15-manual',
    compare: ['sierra-pure-l-o-s15d-manual', 'sierra-adventure-plus-s15-manual'],
    from: 'sierra-pure-s15-manual', to: 'sierra-pure-l-o-s15-manual',
  },
  sources: [
    ['CarDekho: Bangalore prices', 'https://www.cardekho.com/tata/sierra/price-in-bangalore'],
    ['Autocar India: Bangalore prices', 'https://www.autocarindia.com/cars/tata/sierra/price-in-bangalore'],
    ['Autocar India: variants and spec sheets', 'https://www.autocarindia.com/cars/tata/sierra/variants'],
    ['Autocar India: launch variants explained', 'https://www.autocarindia.com/auto-features/2025-tata-sierra-variants-explained-439270'],
    ['RushLane: the L trims, with Tata’s feature sheet', 'https://www.rushlane.com/new-tata-sierra-legend-series-launch-price-rs-11-99-lakh-12556168.html'],
    ['RushLane: launch features by variant', 'https://www.rushlane.com/tata-sierra-variants-wise-features-list-smart-pure-adventure-accomplished-12535041.html'],
    ['91Wheels: features by variant', 'https://www.91wheels.com/news/tata-sierra-variant-wise-features-panoramic-sunroof-triple-screen-more'],
    ['CarDekho: Dark edition', 'https://www.cardekho.com/news/general/2026-tata-sierra-dark-edition-launched-sierra-finally-enters-the-dark-theme-club-36681.htm'],
    ['Autocar India: January 2027 price rise', 'https://www.autocarindia.com/car-news/tata-car-prices-to-rise-by-up-to-rs-35000-from-january-2027-441615'],
  ],
  checked: 'Prices checked on 1 Jan 2027, before any January price list was out. On-road prices are estimates; confirm with a dealer. Tata has announced increases of up to ₹35,000 across its cars from January 2027, and hasn’t said how much each Sierra goes up.',
  about: [
    'This is an unofficial guide. It isn’t made, approved or sponsored by Tata Motors. Tata and Sierra are names that belong to their owner. It covers the petrol and diesel Sierra, not the Sierra EV.',
    'The 3D car is a hand-built likeness, not an official model. Its paint shows the engine and isn’t a Tata colour. The wheel covers on Smart+ L and Pure are a plain stand-in, because our sources don’t show the real ones, and the 18-inch wheel borrows the 19-inch design. Other small details may differ too, so go by the feature lists. The parts you see inside are a simple diagram.',
    'The Dark edition is a paint and trim option on 23 of these variants. The spec sheets give it no extra features, so it isn’t counted as a separate variant. Tata calls its DCT a “DCA”.',
    '“Sources differ” means the sources we checked contradict each other, so ask a dealer before you count on that feature.',
  ],
}
