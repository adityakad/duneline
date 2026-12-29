import test from 'node:test'
import assert from 'node:assert/strict'
import { NO_ANSWERS, choose, gearOf, type Answers } from '../src/choose'
import { DUSTER } from '../src/cars/duster'
import { SIERRA } from '../src/cars/sierra'
import { VICTORIS } from '../src/cars/victoris'
import { closest, featureText, fuelOf, price, shortName, torqueOf, upgrade, type FeatureId, type Variant } from '../src/data'
import { readChoices, startOf, writeChoices } from '../src/link'
import { lookOf } from '../src/three/looks'

const all = SIERRA.variants
const v = (name: string): Variant => all.find((x) => shortName(x) === name) ?? assert.fail(`no variant ${name}`)

// Written out from CarDekho's Bangalore page, not from sierra.ts, so a slip there can't hide here.
const PRICES = `Smart+ Petrol Manual 11,59,000 14,46,702
Smart+ L Petrol Manual 12,09,000 15,08,477
Smart+ Diesel Manual 13,09,000 16,32,027
Pure Petrol Manual 13,24,000 16,50,559
Smart+ L Diesel Manual 13,59,000 16,93,802
Pure L Petrol Manual 13,89,000 17,30,867 Dark 14,09,000 17,55,577
Pure L (O) Petrol Manual 14,39,000 17,92,642 Dark 14,69,000 18,29,707
Pure Petrol DCT 14,59,000 18,17,352
Pure Diesel Manual 14,69,000 18,29,707
Pure L Petrol DCT 15,09,000 18,79,128 Dark 15,29,000 19,03,838
Pure+ L Petrol Manual 15,09,000 18,79,128 Dark 15,39,000 19,16,193
Pure L Diesel Manual 15,34,000 19,10,015 Dark 15,54,000 19,34,725
Pure L (O) Petrol DCT 15,69,000 19,53,258 Dark 15,99,000 19,90,323
Pure L (O) Diesel Manual 15,84,000 19,71,790 Dark 16,14,000 20,08,855
Pure Diesel Automatic 16,09,000 20,02,678
Adventure+ Petrol Manual 16,24,000 20,21,210
Pure+ L Petrol DCT 16,39,000 20,39,743 Dark 16,69,000 20,76,808
Pure+ L Diesel Manual 16,54,000 20,58,275 Dark 16,84,000 20,95,340
Adventure+ L Petrol Manual 17,09,000 21,26,228 Dark 17,39,000 21,63,293
Pure L (O) Diesel Automatic 17,09,000 21,26,228 Dark 17,44,000 21,69,470
Adventure+ Diesel Manual 17,44,000 21,69,470
Adventure+ Petrol DCT 17,54,000 21,81,825
Pure+ L Diesel Automatic 17,84,000 22,18,890 Dark 18,14,000 22,55,955
Accomplished Petrol Manual 18,09,000 22,49,778 Dark 18,39,000 22,86,843
Adventure+ Turbo Automatic 18,24,000 22,68,310
Adventure+ L Diesel Manual 18,29,000 22,74,488 Dark 18,59,000 23,11,553
Adventure+ L Petrol DCT 18,39,000 22,86,843 Dark 18,69,000 23,23,908
Adventure+ Diesel Automatic 18,74,000 23,30,085
Accomplished Diesel Manual 19,09,000 23,73,329 Dark 19,39,000 24,10,394
Adventure+ L Turbo Automatic 19,09,000 23,73,329 Dark 19,39,000 24,10,394
Adventure+ L Diesel Automatic 19,59,000 24,35,104 Dark 19,89,000 24,72,169
Accomplished Turbo Automatic 20,09,000 25,19,179 Dark 20,39,000 25,56,577
Accomplished Diesel Automatic 20,09,000 25,19,179 Dark 20,39,000 25,56,577
Accomplished+ Diesel Manual 20,39,000 25,56,577 Dark 20,69,000 25,93,975
Accomplished+ Turbo Automatic 21,09,000 26,43,839 Dark 21,39,000 26,81,237
Accomplished+ Diesel Automatic 21,39,000 26,81,237 Dark 21,69,000 27,18,635`

test('all 36 Sierra prices, and the 23 Dark ones, match the source', () => {
  const inr = new Intl.NumberFormat('en-IN')
  const line = (x: Variant) => `${shortName(x)} ${inr.format(x.ex)} ${inr.format(x.road)}${x.edition ? ` Dark ${inr.format(x.ex + x.edition.ex)} ${inr.format(x.road + x.edition.road)}` : ''}`
  assert.deepEqual(all.map(line).sort(), PRICES.split('\n').sort())
  assert.equal(all.length, 36)
  assert.equal(all.filter((x) => x.edition).length, 23)
})

test('Sierra features sit on the trims the sources give them to', () => {
  const trims = (id: FeatureId) => [...new Set(all.filter((x) => x.features[id]).map((x) => x.name))].sort()
  const every = [...new Set(all.map((x) => x.name))].sort()
  const without = (...out: string[]) => every.filter((x) => !out.includes(x))
  assert.deepEqual(trims('touchscreen'), without('Smart+', 'Smart+ L'))
  assert.deepEqual(trims('mirrors'), without('Smart+'))
  assert.deepEqual(trims('leatherette'), without('Smart+', 'Pure', 'Adventure+'))
  assert.deepEqual(trims('sunroof'), without('Smart+', 'Smart+ L', 'Pure', 'Pure L'))
  assert.deepEqual(trims('ventSeats'), ['Accomplished', 'Accomplished+', 'Adventure+ L', 'Pure+ L'])
  assert.deepEqual(trims('charger'), ['Accomplished', 'Accomplished+', 'Adventure+ L'])
  assert.deepEqual(trims('cam360'), ['Accomplished', 'Accomplished+', 'Adventure+', 'Adventure+ L'])
  assert.deepEqual(trims('adas'), ['Accomplished', 'Accomplished+'])
  for (const id of ['blindSpot', 'tailgate', 'connected'] as const) assert.deepEqual(trims(id), ['Accomplished+'])
  assert.deepEqual(trims('awd'), [])
  assert.equal(featureText(v('Adventure+ Turbo Automatic'), 'ventSeats'), 'No')
  assert.equal(featureText(v('Pure L (O) Diesel Manual'), 'powerSeats'), 'Sources differ')
})

test('wheels, drive modes, paddles, cruise and torque follow the engine and gearbox', () => {
  const wheels = (n: string) => featureText(v(n), 'wheels')
  assert.equal(wheels('Smart+ Petrol Manual'), '17-inch steel')
  assert.equal(wheels('Smart+ L Diesel Manual'), '17-inch steel with covers')
  assert.equal(wheels('Pure L Diesel Manual'), '17-inch alloy')
  assert.equal(wheels('Adventure+ Petrol DCT'), '17-inch alloy')
  assert.equal(wheels('Adventure+ L Diesel Manual'), '18-inch alloy')
  assert.equal(wheels('Accomplished Petrol Manual'), '17-inch alloy')
  assert.equal(wheels('Accomplished Turbo Automatic'), '19-inch alloy')
  for (const x of all) {
    const smart = x.name.startsWith('Smart+')
    assert.equal(featureText(x, 'driveModes'), smart ? 'No' : x.engine === 's15' ? 'Sources differ' : 'Yes', x.id)
    assert.equal(!!x.features.paddles, x.gearbox !== 'manual', x.id)
    assert.equal(x.features.cruise === 'Adaptive', !!x.features.adas && x.gearbox !== 'manual', x.id)
    assert.equal(torqueOf(x), { s15: 145, s15t: 255, s15d: x.gearbox === 'auto' ? 280 : 260 }[x.engine as 's15'], x.id)
  }
})

test('upgrades: what the sunroof trim adds, and torque that changes with the gearbox alone', () => {
  const u = upgrade(v('Pure L Petrol Manual'), v('Pure L (O) Petrol Manual'), 'ex')
  assert.equal(u.diff, 50000)
  assert.deepEqual([u.gains, u.changes, u.dropped, u.unconfirmed], [['sunroof', 'wipers'], [], [], []])
  assert.equal(upgrade(v('Pure Diesel Manual'), v('Pure Diesel Automatic'), 'ex').nm, 20)
  assert.deepEqual(upgrade(v('Pure+ L Petrol Manual'), v('Adventure+ Petrol Manual'), 'ex').dropped.map((d) => [d.id, d.ruledOut]), [['ventSeats', true], ['powerSeats', true], ['leatherette', true]])
})

test('Help me choose finds a true Sierra, or a way in, for every mix of answers', () => {
  const wants = Object.keys(SIERRA.wants) as FeatureId[]
  const sets: FeatureId[][] = [[], ...wants.map((x) => [x]), ...wants.flatMap((x, i) => wants.slice(i + 1).map((y) => [x, y]))]
  for (const gear of [null, 'manual', 'auto'] as const) for (const fuel of [null, ...SIERRA.fuels]) for (const budget of [null, 1300000, 1600000, 1900000]) for (const w of sets) {
    const a: Answers = { budget, gear, fuel, wants: w }
    const r = choose(SIERRA, a, 'ex')
    for (const m of r.matches) assert.ok(price(m.v, 'ex') <= (budget ?? Infinity) && (!gear || gearOf(m.v) === gear) && (!fuel || fuelOf(m.v) === fuel) && w.every((id) => m.v.features[id]))
    if (!r.count) { assert.ok(r.ways.length, JSON.stringify(a)); for (const x of r.ways) assert.ok(choose(SIERRA, x.answers, 'ex').matches.some((m) => m.v === x.v), x.text) }
  }
  assert.equal(choose(SIERRA, { ...NO_ANSWERS, fuel: 'diesel', gear: 'auto' }, 'ex').matches[0].reason, 'Cheapest diesel automatic')
})

test('Sierra links keep their meaning', () => {
  const start = startOf(SIERRA)
  assert.equal(writeChoices(SIERRA, start), '')
  for (const x of all) assert.equal(readChoices(SIERRA, writeChoices(SIERRA, { ...start, picked: x.id })).picked, x.id)
  const c = readChoices(SIERRA, '?fuel=diesel&engine=s15d,p13&gearbox=dct')
  assert.deepEqual([c.answers.fuel, c.engines, c.gearboxes], ['diesel', ['s15d'], ['dct']])
  assert.equal(readChoices(DUSTER, '?fuel=diesel').answers.fuel, null)
})

test('the closest Sierra to another car, and back, keeps manual or automatic', () => {
  for (const other of [DUSTER, VICTORIS]) {
    for (const x of other.variants) assert.equal(gearOf(closest(x, SIERRA, 'ex')), gearOf(x), x.id)
    for (const x of all) assert.equal(gearOf(closest(x, other, 'ex')), gearOf(x), x.id)
  }
})

test('the 3D Sierra wears what each variant has', () => {
  const look = lookOf('sierra')
  const wheels = (name: string) => look.dress(v(name)).wheels
  assert.deepEqual(wheels('Smart+ Petrol Manual'), ['tyre17', 'wheel_steel17'])
  assert.deepEqual(wheels('Pure Petrol Manual'), ['tyre17', 'wheel_cover17'])
  assert.deepEqual(wheels('Pure L Petrol Manual'), ['tyre17', 'wheel_alloy17', 'wheel_facets17'])
  assert.deepEqual(wheels('Adventure+ Diesel Manual'), ['tyre18', 'wheel_alloy18', 'wheel_facets18'])
  assert.deepEqual(wheels('Accomplished+ Diesel Manual'), ['tyre19', 'wheel_alloy19', 'wheel_facets19'])
  for (const x of all) {
    const { parts, wheels: on } = look.dress(x)
    assert.deepEqual([parts.rails, parts.fog_lamps], [x.name !== 'Smart+', !!x.features.fogLamps], x.id)
    for (const w of on) assert.ok(look.wheels.includes(w), `${x.id}: ${w}`)
  }
})
