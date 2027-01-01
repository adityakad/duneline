// Every Creta price, spec and feature on the site comes from this file. It covers the petrol and diesel cars, not the Creta Electric or the N Line.
//
// How each entry was settled (checked on 29 Dec 2026):
// - Prices: CarDekho's, as for the other cars. Autocar India is ₹5,000 (petrol) or ₹2,500 to ₹8,000 (diesel) lower on most, and it
//   reports a rise of up to ₹8,000 in December 2026, so its Bangalore page looks out of date.
// - Hyundai's "Summer Edition" (April 2026) moved features down to EX, EX(O), S(O), SX and SX Premium. Today's prices are the Summer
//   cars' plus the later rises, and CarDekho's December articles and spec sheets list those features. Autocar India's sheets don't yet.
// - Knight and dual-tone cars are options here, not variants: they change paint and trim. The King Lounge adds a screen, so it is a variant.
// - One source against two or more loses. An even split is "disputed". docs/creta-dealer-checklist.md holds both sides.
import { type CarInfo, type Engine, type EngineId, type FeatureId, type FeatureSet, type GearboxId, type Variant } from './types'

export const CRETA_ENGINES = {
  c15: { id: 'c15', name: '1.5 petrol', fuel: 'petrol', power: '115 PS', hp: 115, unit: 'PS', nm: 144 },
  c15t: { id: 'c15t', name: '1.5 turbo-petrol', fuel: 'petrol', power: '160 PS', hp: 160, unit: 'PS', nm: 253 },
  c15d: { id: 'c15d', name: '1.5 diesel', fuel: 'diesel', power: '116 PS', hp: 116, unit: 'PS', nm: 250 },
} satisfies Partial<Record<EngineId, Engine>>

type Line = keyof typeof CRETA_ENGINES
/** Cheapest first. Each builds on the one before it. */
const TRIMS = ['e', 'ex', 'ex-o', 's-o', 'sx', 'sx-premium', 'king', 'king-lounge'] as const
type Trim = (typeof TRIMS)[number]

const NAMES: Record<Trim, string> = {
  e: 'E', ex: 'EX', 'ex-o': 'EX(O)', 's-o': 'S(O)', sx: 'SX', 'sx-premium': 'SX Premium', king: 'King', 'king-lounge': 'King Lounge',
}

const ADDS: Record<Trim, (auto: boolean) => FeatureSet> = {
  e: () => ({
    airbags: '6 airbags', esc: true, tpms: true, rearSensors: true, headlamps: 'Halogen projector', wheels: '16-inch steel with covers',
    driverDisplay: 'Small colour screen', ac: 'Manual', rearAc: true,
  }),
  ex: () => ({ touchscreen: '8-inch', wirelessPhone: true, speakers: '6 speakers', pushStart: true, keyless: true }),
  'ex-o': () => ({ sunroof: true, rearCamera: true, headlamps: 'LED' }),
  's-o': (auto) => ({
    wheels: '17-inch alloy', ac: 'Dual-zone', cruise: true, mirrors: true, dashcam: true,
    ...(auto ? { autoHold: true, driveModes: true, terrain: true, paddles: true } : {}),
  }),
  sx: () => ({ touchscreen: '10.25-inch', driverDisplay: '10.25-inch', connected: true, charger: true, leatherette: true, ambient: true }),
  'sx-premium': () => ({ ventSeats: true, powerSeats: 'Driver’s seat only', speakers: '8-speaker Bose', cam360: true, blindView: true, frontSensors: true }),
  king: (auto) => ({ adas: true, blindSpot: true, powerSeats: true, wipers: true, wheels: '18-inch alloy', ...(auto ? { cruise: 'Adaptive' } : {}) }),
  'king-lounge': () => ({ rearScreen: '11.6-inch' }),
}

const from = (trim: Trim) => (t: Trim) => TRIMS.indexOf(t) >= TRIMS.indexOf(trim)
/** What the sources say a variant goes without, unless its own list has it */
const NOT_ON: [FeatureId[], (t: Trim) => boolean][] = [
  [['awd', 'hillDescent', 'hud', 'fogLamps', 'acoustic', 'autoHold', 'driveModes', 'terrain', 'paddles', 'rearScreen'], () => true],
  [['adas', 'blindSpot', 'wipers'], (t) => !from('king')(t)],
  [['ventSeats', 'powerSeats', 'cam360', 'blindView', 'frontSensors'], (t) => !from('sx-premium')(t)],
  [['connected', 'charger', 'leatherette', 'ambient'], (t) => !from('sx')(t)],
  [['cruise', 'mirrors', 'dashcam'], (t) => !from('s-o')(t)],
  [['sunroof', 'rearCamera'], (t) => !from('ex-o')(t)],
  [['touchscreen', 'wirelessPhone', 'speakers', 'pushStart'], (t) => t === 'e'],
]
const disputedOn = (t: Trim): FeatureId[] => (t === 'e' ? ['keyless'] : [])

const listFor = (trim: Trim, auto: boolean): FeatureSet =>
  Object.assign({}, ...TRIMS.slice(0, TRIMS.indexOf(trim) + 1).map((t) => ADDS[t](auto)))

function noteFor(trim: Trim, engine: Line, gearbox: GearboxId): string | undefined {
  if (trim === 's-o' && gearbox === 'manual') return 'CarDekho lists 18-inch alloys on the Knight, in place of the 17-inch ones.'
  if (trim === 'sx') return 'Its seats are part leatherette; the SX Premium’s are fully leatherette.'
  if (trim === 'king' && gearbox === 'manual') return 'Its Level 2 ADAS leaves out adaptive cruise control, which only the automatics have.'
  if (trim === 'king' && engine === 'c15d') return 'Autocar India and 91Wheels also list a King Knight diesel automatic at ₹20.14 to ₹20.17 lakh ex-showroom. CarDekho doesn’t, so ask a dealer.'
  if (trim === 'king-lounge') return 'The Lounge Edition also has white ambient lighting, an all-black cabin and black trim outside.'
}

// trim, engine, gearbox, ex-showroom, on-road, then the extra cost of each option on both: [ex-showroom, on-road]
type Options = { dual?: [number, number]; knight?: [number, number] }
const ROWS: [Trim, Line, GearboxId, number, number, Options?][] = [
  ['e', 'c15', 'manual', 1095700, 1368494],
  ['ex', 'c15', 'manual', 1211700, 1511812],
  ['e', 'c15d', 'manual', 1269000, 1582607],
  ['ex-o', 'c15', 'manual', 1319200, 1644629],
  ['ex', 'c15d', 'manual', 1381000, 1720983],
  ['s-o', 'c15', 'manual', 1425700, 1776210, { knight: [13500, 16680] }],
  ['ex-o', 'c15', 'auto', 1454700, 1812039],
  ['ex-o', 'c15d', 'manual', 1488200, 1853429],
  ['sx', 'c15', 'manual', 1509400, 1879621, { dual: [15000, 18533] }],
  ['s-o', 'c15', 'auto', 1570700, 1955358],
  ['s-o', 'c15d', 'manual', 1599700, 1991188, { knight: [18500, 22856] }],
  ['ex-o', 'c15d', 'auto', 1623200, 2020221],
  ['sx-premium', 'c15', 'manual', 1639200, 2039990, { dual: [15000, 18532] }],
  ['king', 'c15', 'manual', 1727800, 2149455, { dual: [15000, 18533] }],
  ['s-o', 'c15d', 'auto', 1744700, 2170335],
  ['sx-premium', 'c15', 'auto', 1783700, 2218520, { dual: [15000, 18532] }],
  ['sx-premium', 'c15d', 'manual', 1807700, 2248171, { dual: [15000, 18533] }],
  ['king', 'c15', 'auto', 1868800, 2323661, { dual: [15000, 18533], knight: [14500, 17915] }],
  ['king', 'c15d', 'manual', 1895300, 2356402, { dual: [15000, 18532] }],
  ['king-lounge', 'c15', 'auto', 1921700, 2389019, { dual: [15000, 18533] }],
  ['king', 'c15d', 'auto', 1983300, 2465126, { dual: [15000, 18533] }],
  ['king', 'c15t', 'dct', 1991300, 2475010, { dual: [15000, 40802] }],
  ['king-lounge', 'c15d', 'auto', 2033200, 2549346, { dual: [15000, 18699] }],
]

const VARIANTS: Variant[] = ROWS.map(([trim, engine, gearbox, ex, road, { dual, knight } = {}]) => {
  const auto = gearbox !== 'manual'
  const features = listFor(trim, auto)
  const below = TRIMS[TRIMS.indexOf(trim) - 1]
  const before = below ? listFor(below, auto) : {}
  const disputed = disputedOn(trim)
  const note = noteFor(trim, engine, gearbox)
  return {
    id: `creta-${trim}-${engine}-${gearbox}`,
    trim,
    name: NAMES[trim],
    short: `${NAMES[trim]} ${{ c15: 'Petrol', c15t: 'Turbo', c15d: 'Diesel' }[engine]} ${{ manual: 'Manual', dct: 'DCT', auto: 'Automatic' }[gearbox]}`,
    engine,
    gearbox,
    ex,
    road,
    ...(knight ? { edition: { ex: knight[0], road: knight[1] } } : {}),
    ...(dual ? { dualTone: dual[0], dualToneRoad: dual[1] } : {}),
    features,
    adds: (Object.keys(features) as FeatureId[]).filter((id) => features[id] !== before[id]),
    first: !below,
    disputed,
    ruledOut: NOT_ON.filter(([, on]) => on(trim)).flatMap(([ids]) => ids).filter((id) => !features[id] && !disputed.includes(id)),
    ...(note ? { note } : {}),
  }
})

export const CRETA: CarInfo = {
  id: 'creta',
  maker: 'Hyundai',
  name: 'Creta',
  path: 'creta/',
  model: { hero: 'creta-king-c15t-dct' },
  engines: ['c15', 'c15t', 'c15d'],
  gearboxes: ['manual', 'dct', 'auto'],
  fuels: ['petrol', 'diesel'],
  variants: VARIANTS,
  edition: { name: 'Knight', changes: 'It changes the paint, trim and cabin colours.' },
  wants: {
    sunroof: 'a panoramic sunroof',
    cam360: 'a 360-degree camera',
    adas: 'Level 2 ADAS',
    blindSpot: 'blind-spot warning',
    rearCamera: 'a rear camera',
    frontSensors: 'front parking sensors',
    dashcam: 'a dashcam',
    cruise: 'cruise control',
    driveModes: 'drive modes',
    autoHold: 'an auto-hold parking brake',
    charger: 'a wireless charger',
    ventSeats: 'ventilated front seats',
    powerSeats: 'a powered driver’s seat',
    leatherette: 'leatherette seats',
    connected: 'connected car features',
  },
  quick: [
    { text: 'An automatic with a sunroof', gear: 'auto', wants: ['sunroof'] },
    { text: 'A diesel automatic', gear: 'auto', fuel: 'diesel' },
    { text: 'Ventilated front seats', wants: ['ventSeats'] },
  ],
  budget: { ex: [1090000, 2040000], road: [1360000, 2560000] },
  // Never change these four: links without them were shared with these cars in mind
  start: {
    picked: 'creta-s-o-c15-manual',
    compare: ['creta-s-o-c15-manual', 'creta-sx-c15-manual'],
    from: 'creta-ex-o-c15-manual', to: 'creta-s-o-c15-manual',
  },
  sources: [
    ['CarDekho: Bangalore prices', 'https://www.cardekho.com/hyundai/creta/price-in-bangalore'],
    ['Autocar India: Bangalore prices', 'https://www.autocarindia.com/cars/hyundai/creta/price-in-bangalore'],
    ['91Wheels: variants and prices', 'https://www.91wheels.com/cars/hyundai/creta'],
    ['Autocar India: variants and spec sheets', 'https://www.autocarindia.com/cars/hyundai/creta/variants'],
    ['Autocar India: which variant to buy', 'https://www.autocarindia.com/auto-features/hyundai-creta-facelift-price-variants-features-explained-430371'],
    ['CarDekho: E and EX compared', 'https://www.cardekho.com/news/general/2026-hyundai-creta-e-vs-ex-is-spending-rs-116-lakh-more-worth-it-37170.htm'],
    ['CarDekho: EX(O) and S(O) compared, with the Knight', 'https://www.cardekho.com/news/general/hyundai-creta-ex-o-vs-s-o-is-the-s-o-worth-up-to-rs-122-lakh-more-37201.htm'],
    ['CarDekho: SX and SX Premium compared', 'https://www.cardekho.com/news/general/hyundai-creta-sx-vs-sx-premium-are-ventilated-seats-and-a-360degree-camera-worth-the-upgrade-37211.htm'],
    ['CarDekho: what the Summer Edition added', 'https://www.cardekho.com/india-car-news/hyundai-creta-summer-edition-launched-makes-lower-and-midspec-variants-more-feature-rich-for-a-premium-of-up-to-rs-58000-35870.htm'],
    ['Autocar India: Lounge Edition', 'https://www.autocarindia.com/car-news/hyundai-launches-creta-creta-electric-alcazar-lounge-edition-440708'],
    ['Autocar India: January 2027 price rise', 'https://www.autocarindia.com/car-news/hyundai-to-hike-prices-by-up-to-rs-30000-in-january-2027-441568'],
    ['CarDekho: the new Creta expected in 2027', 'https://www.cardekho.com/hyundai/creta-2027'],
  ],
  checked: 'Prices checked on 1 Jan 2027, before any January price list was out. On-road prices are estimates; confirm with a dealer. Hyundai has announced increases of up to ₹30,000 across its cars from January 2027, and hasn’t said how much each Creta goes up. A new-generation Creta is expected during 2027; Hyundai hasn’t given a date.',
  about: [
    'This is an unofficial guide. It isn’t made, approved or sponsored by Hyundai. Hyundai and Creta are names that belong to their owner. It covers the petrol and diesel Creta, not the Creta Electric or the Creta N Line.',
    'The 3D car is a hand-built likeness, not an official model. Its paint shows the engine and isn’t a Hyundai colour, and the maker’s badge is left off. It was matched to photos of the E, SX and King, so trim details on the others may differ. Go by the feature lists. The parts you see inside are a simple diagram.',
    'The Knight edition and dual-tone paint are options on some of these variants, so they aren’t counted separately. The King Lounge is, because it adds a rear screen. Hyundai calls the petrol automatic an “iVT”.',
    'In April 2026 Hyundai moved several features down to cheaper trims as a “Summer Edition”. The lists here include them. A car built before that may have fewer, so check the one you’re offered.',
    '“Sources differ” means the sources we checked contradict each other, so ask a dealer before you count on that feature.',
  ],
}
