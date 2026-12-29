import test from 'node:test'
import assert from 'node:assert/strict'
import { DUSTER } from '../src/cars/duster'
import {
  filterVariants as filterFor, featureText, upgrade, variantById as byId, byPrice, rupees, shortName,
  hybridOfferOpen, HYBRID_OFFER_ENDS, type Filters, type PriceBasis, type Variant,
} from '../src/data'

const VARIANTS = DUSTER.variants, SOURCES = DUSTER.sources
const variantById = (id: string) => byId(DUSTER, id)
const filterVariants = (f: Filters, b: PriceBasis) => filterFor(DUSTER, f, b)

const v = (id: string): Variant => variantById(id) ?? assert.fail(`no variant ${id}`)
const all = { budget: Infinity, engines: ['p10', 'p13', 'hyb'] as const, gearboxes: ['manual', 'dct', 'auto'] as const }
const filters = (o: object) => ({ ...all, ...o }) as never

// Typed out again from the brief, on purpose, so a slip in data.ts can't hide here.
const BRIEF = `Authentic | 1.0 petrol, manual | 1049000 | 1304102
Evolution | 1.0 petrol, manual | 1169000 | 1452152
Adventure | 1.0 petrol, manual | 1299000 | 1612540
Evolution | 1.3 petrol, manual | 1299000 | 1619672
Adventure | 1.3 petrol, manual | 1399000 | 1743222
Evolution | 1.3 petrol, DCT | 1449000 | 1804997
Techno Plus | 1.3 petrol, manual | 1529000 | 1903838
Adventure | 1.3 petrol, DCT | 1539000 | 1916193
Techno Plus | 1.3 petrol, DCT | 1669000 | 2076808
Iconic | 1.3 petrol, manual | 1699000 | 2113873
Hybrid Evolution | 1.8 strong hybrid, automatic | 1699000 | 2133331
Iconic | 1.3 petrol, DCT | 1849000 | 2299198
Hybrid Techno | 1.8 strong hybrid, automatic | 1899000 | 2380784
Hybrid Emotion | 1.8 strong hybrid, automatic | 1949000 | 2442647`

test('all 14 prices match the brief', async () => {
  const { drivetrain } = await import('../src/data')
  const got = VARIANTS.map((x) => `${x.name} | ${drivetrain(x)} | ${x.ex} | ${x.road}`).join('\n')
  assert.equal(got, BRIEF)
})

test('ids and dropdown names are unique', () => {
  assert.equal(new Set(VARIANTS.map((x) => x.id)).size, 14)
  assert.equal(new Set(VARIANTS.map(shortName)).size, 14)
})

test('higher petrol trims keep everything below them, and replace what they should', () => {
  const iconic = v('iconic-p13-manual')
  assert.equal(featureText(iconic, 'esc'), 'Yes')
  assert.equal(featureText(iconic, 'sunroof'), 'Yes')
  assert.equal(featureText(iconic, 'wheels'), '18-inch alloy')
  assert.equal(featureText(iconic, 'driverDisplay'), '10.25-inch')
  assert.equal(featureText(iconic, 'ac'), 'Dual-zone')
  assert.equal(featureText(v('evolution-p10-manual'), 'wheels'), '17-inch alloy')
  assert.equal(featureText(v('evolution-p10-manual'), 'ac'), 'Manual')
  assert.equal(featureText(v('authentic-p10-manual'), 'wheels'), '17-inch steel')
})

test('auto-hold and paddles are only on DCT cars, at every trim', () => {
  for (const x of VARIANTS) {
    const want = x.gearbox === 'dct' ? 'Yes' : 'Not listed'
    assert.equal(featureText(x, 'autoHold'), want, x.id)
    assert.equal(featureText(x, 'paddles'), want, x.id)
  }
})

test('missing means "Not listed", and "No" appears only where the brief rules it out', () => {
  assert.equal(featureText(v('authentic-p10-manual'), 'touchscreen'), 'Not listed')
  assert.equal(featureText(v('h-evolution-hyb-auto'), 'esc'), 'Not listed')
  assert.equal(featureText(v('h-evolution-hyb-auto'), 'headlamps'), 'Not listed')
  assert.equal(featureText(v('h-emotion-hyb-auto'), 'adas'), 'No')
  assert.equal(featureText(v('h-emotion-hyb-auto'), 'cam360'), 'No')
  assert.equal(featureText(v('evolution-p13-dct'), 'adas'), 'Not listed')
})

test('hybrid trims follow their own line', () => {
  const e = v('h-emotion-hyb-auto')
  assert.equal(featureText(e, 'headlamps'), 'Full LED')
  assert.equal(featureText(e, 'driverDisplay'), '10.25-inch')
  assert.equal(featureText(e, 'wheels'), '18-inch')
  assert.equal(featureText(e, 'wirelessPhone'), 'Not listed')
  assert.equal(featureText(v('h-techno-hyb-auto'), 'tailgate'), 'Not listed')
})

test('dual-tone is offered on Techno Plus and Iconic only', () => {
  assert.deepEqual(
    [...new Set(VARIANTS.filter((x) => x.dualTone).map((x) => x.trim))], ['technoplus', 'iconic'])
})

test('filters work, and the budget follows the chosen price', () => {
  assert.equal(filterVariants(filters({}), 'ex').length, 14)
  assert.equal(filterVariants(filters({ budget: 1299000 }), 'ex').length, 4)
  assert.equal(filterVariants(filters({ budget: 1299000 }), 'road').length, 0)
  assert.equal(filterVariants(filters({ engines: ['hyb'] }), 'ex').length, 3)
  assert.equal(filterVariants(filters({ gearboxes: ['dct'] }), 'ex').length, 4)
  assert.equal(filterVariants(filters({ engines: ['p10'], gearboxes: ['dct'] }), 'ex').length, 0)
})

test('ladder is cheapest first, with ties settled by the on-road price', () => {
  const ids = [...VARIANTS].reverse().sort(byPrice('ex')).map((x) => x.id)
  assert.deepEqual(ids, VARIANTS.map((x) => x.id))
})

test('upgrade: Evolution to Adventure, 1.3 manual', () => {
  const u = upgrade(v('evolution-p13-manual'), v('adventure-p13-manual'), 'ex')
  assert.equal(u.diff, 100000)
  assert.deepEqual(new Set(u.gains), new Set(['sunroof', 'tailgate', 'pushStart', 'charger', 'fogLamps', 'mirrors']))
  assert.deepEqual(u.changes, [{ id: 'ac', from: 'Manual', to: 'Dual-zone' }])
  assert.deepEqual(u.dropped, [])
  assert.equal(u.hp, 0)
})

test('upgrade: Iconic DCT to Hybrid Techno loses ADAS for certain and has no torque figure', () => {
  const u = upgrade(v('iconic-p13-dct'), v('h-techno-hyb-auto'), 'road')
  assert.equal(u.diff, 2380784 - 2299198)
  assert.equal(u.hp, -3)
  assert.equal(u.nm, null)
  assert.deepEqual(u.dropped.find((d) => d.id === 'adas'), { id: 'adas', ruledOut: true })
  assert.deepEqual(u.dropped.find((d) => d.id === 'esc'), { id: 'esc', ruledOut: false })
})

test('upgrade: a feature the hybrid list never mentions is not called a gain', () => {
  const u = upgrade(v('h-techno-hyb-auto'), v('iconic-p13-dct'), 'ex')
  assert.ok(u.unconfirmed.includes('esc'))
  assert.ok(!u.gains.includes('esc'))
  // the hybrid's sources do rule these two out
  assert.deepEqual(new Set(u.gains), new Set(['adas', 'cam360']))
})

test('upgrade: swapping the two cars mirrors the answer', () => {
  for (const a of VARIANTS) for (const b of VARIANTS) {
    const ab = upgrade(a, b, 'road'), ba = upgrade(b, a, 'road')
    assert.equal(ab.diff + ba.diff, 0)
    assert.deepEqual(new Set([...ab.gains, ...ab.unconfirmed]), new Set(ba.dropped.map((d) => d.id)))
    assert.equal(ab.changes.length, ba.changes.length)
  }
})

test('hybrid offer closes at 23:59 IST on 31 Dec 2026', () => {
  assert.equal(new Date(HYBRID_OFFER_ENDS).toISOString(), '2026-12-31T18:29:00.000Z')
  assert.equal(hybridOfferOpen(Date.parse('2026-12-31T23:58:59+05:30')), true)
  assert.equal(hybridOfferOpen(Date.parse('2026-12-31T23:59:00+05:30')), false)
})

test('rupees use Indian grouping, and there are five sources', () => {
  assert.equal(rupees(1049000), '₹10,49,000')
  assert.equal(SOURCES.length, 5)
})
