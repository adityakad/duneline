// Every Seltos price, spec and feature on the site comes from this file. It covers the second-generation car launched in January 2026.
//
// How each entry was settled (checked on 1 Jan 2027):
// - Prices: CarDekho's, as for the other cars. 91Wheels and Autocar India give the same ex-showroom prices for all 38. CarDekho ends many
//   of them in 01 where 91Wheels has 00; the odd rupee is dropped here. On-road prices are CarDekho's as they stand.
// - The line-up changed during 2026. The plain X-Line and the clutchless turbo manual are gone, though some pages (91Wheels' among them)
//   still list them. CarDekho's price page and Autocar India's November 2026 guide both have the 38 here.
// - CarDekho's and Autocar India's spec sheets agree on almost everything. Where they don't, the articles from CarDekho, Autocar India,
//   RushLane and 91Wheels decide it. docs/seltos-dealer-checklist.md holds both sides.
import { type CarInfo, type Engine, type EngineId, type FeatureId, type FeatureSet, type GearboxId, type Variant } from './types'

export const SELTOS_ENGINES = {
  g15: { id: 'g15', name: '1.5 petrol', fuel: 'petrol', power: '115 PS', hp: 115, unit: 'PS', nm: 144 },
  g15t: { id: 'g15t', name: '1.5 turbo-petrol', fuel: 'petrol', power: '160 PS', hp: 160, unit: 'PS', nm: 253 },
  g15d: { id: 'g15d', name: '1.5 diesel', fuel: 'diesel', power: '116 PS', hp: 116, unit: 'PS', nm: 250 },
} satisfies Partial<Record<EngineId, Engine>>

type Line = keyof typeof SELTOS_ENGINES
type Trim = 'hte' | 'hte-o' | 'htk' | 'htk-o' | 'htx' | 'htx-a' | 'gtx' | 'gtx-a' | 'x-line-a' | 'gtx-o' | 'x-line-o'

const NAMES: Record<Trim, string> = {
  hte: 'HTE', 'hte-o': 'HTE(O)', htk: 'HTK', 'htk-o': 'HTK(O)', htx: 'HTX', 'htx-a': 'HTX(A)',
  gtx: 'GTX', 'gtx-a': 'GTX(A)', 'x-line-a': 'X-Line(A)', 'gtx-o': 'GTX(O)', 'x-line-o': 'X-Line(O)',
}

/** The trim each one builds on. They branch at the HTX: the GTX goes without what the HTX(A) adds. */
const BELOW: Record<Trim, Trim | null> = {
  hte: null, 'hte-o': 'hte', htk: 'hte-o', 'htk-o': 'htk', htx: 'htk-o', 'htx-a': 'htx',
  gtx: 'htx', 'gtx-a': 'gtx', 'x-line-a': 'gtx', 'gtx-o': 'gtx-a', 'x-line-o': 'x-line-a',
}

interface Spec { trim: Trim; engine: Line; gearbox: GearboxId }
const isAuto = (s: Spec) => s.gearbox !== 'manual'
/** The petrol manual keeps steel wheels where the others move to alloys; from the HTK(O) up, the sources split on it */
const isPetrolManual = (s: Spec) => s.engine === 'g15' && !isAuto(s)

/** The "(A)" pack: the same on the HTX, GTX and X-Line. Adaptive cruise control is for automatics only. */
const PACK_A = (s: Spec): FeatureSet => ({
  adas: true, blindSpot: true, blindView: true, cam360: true, driverDisplay: '12.3-inch', ...(isAuto(s) ? { cruise: 'Adaptive' } : {}),
})
const PACK_O = (): FeatureSet => ({ adas: 'Level 2+', hud: true, dashcam: 'Front and rear', wipers: true, keyless: 'Smart key and digital key' })

const ADDS: Record<Trim, (s: Spec) => FeatureSet> = {
  hte: () => ({
    airbags: '6 airbags', esc: true, tpms: true, rearCamera: true, rearSensors: true, hillDescent: true, cruise: true, keyless: 'Remote key',
    headlamps: 'LED', wheels: '16-inch steel with covers', touchscreen: '10.25-inch', wirelessPhone: true, speakers: '6 speakers',
    driverDisplay: '4.2-inch', ac: 'Manual', rearAc: true,
  }),
  'hte-o': (s) => ({ leatherette: 'Part leatherette', ...(isAuto(s) ? { autoHold: true, driveModes: true, terrain: true, paddles: true } : {}) }),
  htk: (s) => ({ pushStart: true, keyless: 'Smart key', mirrors: true, ...(isPetrolManual(s) ? {} : { wheels: '17-inch alloy' }) }),
  'htk-o': (s) => ({
    sunroof: true, charger: true, frontSensors: true, leatherette: 'Full leatherette',
    ...(isAuto(s) ? { ventSeats: true, powerSeats: 'Driver’s seat only' } : {}),
    ...(isPetrolManual(s) ? { wheels: '16-inch steel or 17-inch alloy' } : {}),
  }),
  htx: () => ({ touchscreen: '12.3-inch', connected: true, speakers: '8-speaker Bose', ac: 'Dual-zone', ambient: '64-colour', fogLamps: true, ventSeats: true }),
  'htx-a': PACK_A,
  gtx: () => ({ wheels: '18-inch alloy', headlamps: 'LED projector', powerSeats: 'Driver’s seat, with memory' }),
  'gtx-a': PACK_A,
  'x-line-a': (s) => ({ ...PACK_A(s), wheels: '18-inch black alloy' }),
  'gtx-o': PACK_O,
  'x-line-o': PACK_O,
}

const listFor = (spec: Spec, trim: Trim | null = spec.trim): FeatureSet =>
  trim ? { ...listFor(spec, BELOW[trim]), ...ADDS[trim](spec) } : {}

/** What the sources say a variant goes without, unless its own list has it. Nothing says a word on the rest, such as a powered tailgate. */
const NOT_ON: FeatureId[] = [
  'awd', 'rearScreen', 'hud', 'dashcam', 'wipers', 'adas', 'blindSpot', 'blindView', 'cam360', 'frontSensors', 'sunroof', 'charger', 'ventSeats', 'powerSeats',
  'leatherette', 'connected', 'ambient', 'fogLamps', 'pushStart', 'mirrors', 'autoHold', 'driveModes', 'terrain', 'paddles',
]

function noteFor(spec: Spec): string | undefined {
  const { trim } = spec
  if (isPetrolManual(spec) && ['htk-o', 'htx', 'htx-a'].includes(trim)) {
    return `Ask which wheels it comes on. CarDekho’s spec sheet says 16-inch steel with covers; Autocar India’s says 17-inch alloys.${trim === 'htx-a' ? ' Its Level 2 ADAS leaves out adaptive cruise control, which only the automatics have.' : ''}`
  }
  if (trim === 'htx-a' && !isAuto(spec)) return 'Its Level 2 ADAS leaves out adaptive cruise control, which only the automatics have.'
  if (trim === 'gtx') return 'It goes without the Level 2 ADAS, 360-degree camera and 12.3-inch driver display that the cheaper HTX(A) has. Kia also sold it with a black roof in 2026, but today’s price lists leave that out, so ask.'
  if (trim === 'gtx-a') return 'Kia also sold it with a black roof in 2026, but today’s price lists leave that out, so ask.'
  if (trim === 'x-line-a') return 'The same features as the GTX(A), at the same price. It has black trim and wheels, a black and green cabin, and comes in matte grey.'
  if (trim === 'gtx-o') return 'It also adds an air purifier, built-in navigation and one-touch windows all round.'
  if (trim === 'x-line-o') return 'The same features as the GTX(O), at the same price. It has black trim and wheels, a black and green cabin, and comes in matte grey.'
}

// trim, engine, gearbox, ex-showroom, on-road
const ROWS: [Trim, Line, GearboxId, number, number][] = [
  ['hte', 'g15', 'manual', 1124900, 1404571],
  ['hte-o', 'g15', 'manual', 1241900, 1549125],
  ['hte', 'g15d', 'manual', 1293900, 1613372],
  ['htk', 'g15', 'manual', 1341900, 1672675],
  ['hte-o', 'g15', 'auto', 1371900, 1709741],
  ['hte-o', 'g15d', 'manual', 1403900, 1749276],
  ['htk-o', 'g15', 'manual', 1451900, 1808581],
  ['htk', 'g15', 'auto', 1471900, 1833291],
  ['htk', 'g15d', 'manual', 1503900, 1872828],
  ['hte-o', 'g15d', 'auto', 1532400, 1908040],
  ['htk-o', 'g15', 'auto', 1581900, 1969197],
  ['htx', 'g15', 'manual', 1591900, 1981552],
  ['htk-o', 'g15d', 'manual', 1613900, 2008731],
  ['htk', 'g15d', 'auto', 1633900, 2033443],
  ['htk-o', 'g15t', 'dct', 1661900, 2068037],
  ['htx-a', 'g15', 'manual', 1701900, 2117456],
  ['htx', 'g15', 'auto', 1721900, 2142167],
  ['htk-o', 'g15d', 'auto', 1743900, 2169348],
  ['htx', 'g15d', 'manual', 1753900, 2181701],
  ['htx', 'g15t', 'dct', 1801900, 2241007],
  ['htx-a', 'g15', 'auto', 1831900, 2278072],
  ['htx-a', 'g15d', 'manual', 1863900, 2317609],
  ['gtx', 'g15', 'auto', 1871900, 2327492],
  ['htx', 'g15d', 'auto', 1883900, 2342319],
  ['htx-a', 'g15t', 'dct', 1911900, 2376912],
  ['gtx', 'g15t', 'dct', 1951900, 2426332],
  ['gtx-a', 'g15', 'auto', 1981900, 2463397],
  ['x-line-a', 'g15', 'auto', 1981900, 2463397],
  ['htx-a', 'g15d', 'auto', 1993900, 2478224],
  ['gtx-a', 'g15t', 'dct', 1999900, 2485637],
  ['x-line-a', 'g15t', 'dct', 1999900, 2485637],
  ['gtx', 'g15d', 'auto', 1999900, 2485637],
  ['gtx-a', 'g15d', 'auto', 2032400, 2548350],
  ['x-line-a', 'g15d', 'auto', 2032400, 2548350],
  ['gtx-o', 'g15t', 'dct', 2156900, 2703551],
  ['x-line-o', 'g15t', 'dct', 2156900, 2703551],
  ['x-line-o', 'g15d', 'auto', 2181900, 2734716],
  ['gtx-o', 'g15d', 'auto', 2181900, 2734717],
]

const VARIANTS: Variant[] = ROWS.map(([trim, engine, gearbox, ex, road]) => {
  const spec: Spec = { trim, engine, gearbox }
  const features = listFor(spec)
  const before = listFor(spec, BELOW[trim])
  const note = noteFor(spec)
  return {
    id: `seltos-${trim}-${engine}-${gearbox}`,
    trim,
    name: NAMES[trim],
    short: `${NAMES[trim]} ${{ g15: 'Petrol', g15t: 'Turbo', g15d: 'Diesel' }[engine]} ${{ manual: 'Manual', dct: 'DCT', auto: 'Automatic' }[gearbox]}`,
    engine,
    gearbox,
    ex,
    road,
    features,
    adds: (Object.keys(features) as FeatureId[]).filter((id) => features[id] !== before[id]),
    first: !BELOW[trim],
    disputed: [],
    ruledOut: NOT_ON.filter((id) => !features[id]),
    ...(note ? { note } : {}),
  }
})

export const SELTOS: CarInfo = {
  id: 'seltos',
  maker: 'Kia',
  name: 'Seltos',
  path: 'seltos/',
  model: null,
  engines: ['g15', 'g15t', 'g15d'],
  gearboxes: ['manual', 'dct', 'auto'],
  fuels: ['petrol', 'diesel'],
  variants: VARIANTS,
  wants: {
    sunroof: 'a panoramic sunroof',
    cam360: 'a 360-degree camera',
    adas: 'Level 2 ADAS',
    blindSpot: 'blind-spot warning',
    frontSensors: 'front parking sensors',
    dashcam: 'a dashcam',
    driveModes: 'drive modes',
    autoHold: 'an auto-hold parking brake',
    hud: 'a head-up display',
    charger: 'a wireless charger',
    ventSeats: 'ventilated front seats',
    powerSeats: 'a powered driver’s seat',
    leatherette: 'leatherette seats',
    connected: 'connected car features',
  },
  quick: [
    { text: 'An automatic with a sunroof', gear: 'auto', wants: ['sunroof'] },
    { text: 'A diesel automatic', gear: 'auto', fuel: 'diesel' },
    { text: 'A 360-degree camera and Level 2 ADAS', wants: ['cam360', 'adas'] },
  ],
  budget: { ex: [1120000, 2190000], road: [1400000, 2740000] },
  // Never change these four: links without them were shared with these cars in mind
  start: {
    picked: 'seltos-htk-o-g15-auto',
    compare: ['seltos-htk-o-g15-auto', 'seltos-htx-g15-auto'],
    from: 'seltos-htk-g15-auto', to: 'seltos-htk-o-g15-auto',
  },
  sources: [
    ['CarDekho: Bangalore prices', 'https://www.cardekho.com/kia/seltos/price-in-bangalore'],
    ['91Wheels: Bangalore prices', 'https://www.91wheels.com/cars/kia/seltos/price-in-bangalore'],
    ['Autocar India: Bangalore prices', 'https://www.autocarindia.com/cars/kia/seltos/price-in-bangalore'],
    ['CarDekho: variants and spec sheets', 'https://www.cardekho.com/kia/seltos'],
    ['Autocar India: variants and spec sheets', 'https://www.autocarindia.com/cars/kia/seltos/variants'],
    ['Autocar India: which variant to buy', 'https://www.autocarindia.com/auto-features/new-kia-seltos-variants-and-features-explained-439635'],
    ['RushLane: features by variant', 'https://www.rushlane.com/new-2026-kia-seltos-variant-wise-features-full-details-12536030.html'],
    ['91Wheels: features by variant', 'https://www.91wheels.com/expert-review/2026-kia-seltos-variant-wise-features-explained-a-big-step'],
    ['CarDekho: HTK(O) explained', 'https://www.cardekho.com/news/general/kia-seltos-htko-variant-explained-the-most-valueformoney-midspec-variant-36159.htm'],
    ['CarDekho: HTK(O) and HTX compared', 'https://www.cardekho.com/news/general/2026-kia-seltos-htk-o-vs-htx-is-the-midvariant-the-best-one-to-buy-36172.htm'],
    ['CarDekho: GTX(O) and X-Line(O)', 'https://www.cardekho.com/news/general/kia-seltos-gets-new-top-variants-gtx-o-and-xline-o-variants-check-out-details-below-36240.htm'],
    ['Autocar India: January 2027 price rise', 'https://www.autocarindia.com/car-news/kia-cars-to-become-more-expensive-from-january-2027-441507'],
    ['CarDekho: the Seltos hybrid expected in 2027', 'https://www.cardekho.com/news/general/waiting-for-the-kia-seltos-hybrid-heres-what-to-expect-when-it-arrives-in-2027-37206.htm'],
  ],
  checked: 'Prices checked on 1 Jan 2027, before any January price list was out. On-road prices are estimates; confirm with a dealer. Kia has announced increases of up to 2% across its cars from 1 January 2027, and hasn’t said how much each Seltos goes up. Kia has confirmed a Seltos hybrid for India; reports expect it in the second half of 2027.',
  about: [
    'This is an unofficial guide. It isn’t made, approved or sponsored by Kia. Kia and Seltos are names that belong to their owner. It covers the second-generation Seltos, on sale since January 2026.',
    'The trims branch after the HTX. The HTX(A) adds driver aids and a 360-degree camera. The GTX adds bigger wheels, a memory seat and a sportier look, but not those aids. The GTX(A) has both.',
    'The X-Line(A) and X-Line(O) are the GTX(A) and GTX(O) in a darker style. Kia lists them as trims of their own, so they’re counted here. Kia calls the petrol automatic an “IVT”.',
    'Some websites still list a turbo-petrol with a clutchless manual gearbox, and an X-Line without driver aids. Both were dropped during 2026, so they aren’t here.',
    'Where a variant shows two wheel sizes, the sources we checked contradict each other, so ask a dealer.',
  ],
}
