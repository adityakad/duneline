import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync } from 'node:fs'
import { lookOf } from '../src/three/looks'
import { NO_ANSWERS, choose, gearOf, type Answers } from '../src/choose'
import { DUSTER } from '../src/cars/duster'
import { VICTORIS } from '../src/cars/victoris'
import { CARS, FEATURE_IDS, featureText, fuelOf, price, shortName, upgrade, variantById, type FeatureId, type PriceBasis, type Variant } from '../src/data'
import { readChoices, startOf, writeChoices } from '../src/link'

const all = VICTORIS.variants
const v = (name: string): Variant => all.find((x) => shortName(x) === name) ?? assert.fail(`no variant ${name}`)
const ask = (o: Partial<Answers>, b: PriceBasis = 'ex') => choose(VICTORIS, { ...NO_ANSWERS, ...o }, b)

// Typed out again from CarDekho's Bangalore page, on purpose, so a slip in victoris.ts can't hide here.
const PRICES = `LXi Petrol Manual 10,59,900 13,24,264
LXi CNG 11,64,900 14,53,991
VXi Petrol Manual 11,79,900 14,72,524
VXi CNG 12,84,900 16,02,251
VXi Petrol Automatic 13,40,900 16,71,439
ZXi Petrol Manual 13,61,900 16,97,385
ZXi(O) Petrol Manual 13,69,000 17,06,157
ZXi CNG 14,66,900 18,27,113
ZXi Petrol Automatic 15,17,900 18,90,123
ZXi(O) Petrol Automatic 15,25,000 18,98,895
ZXi+ Petrol Manual 15,38,900 19,16,069
ZXi+(O) Petrol Manual 15,48,000 19,27,312
VXi Hybrid 16,42,900 20,44,561
ZXi+ Petrol Automatic 17,33,900 21,56,991
ZXi+(O) Petrol Automatic 17,43,000 21,68,235
ZXi Hybrid 17,84,900 22,20,002
ZXi(O) Hybrid 18,43,900 22,92,897
ZXi+ Petrol Automatic AWD 18,68,900 23,23,785
ZXi+(O) Petrol Automatic AWD 19,26,900 23,95,444
ZXi+ Hybrid 19,51,900 24,26,331
ZXi+(O) Hybrid 19,98,900 24,84,400`

test('all 21 Victoris prices match the source', () => {
  const inr = new Intl.NumberFormat('en-IN')
  assert.equal(all.map((x) => `${shortName(x)} ${inr.format(x.ex)} ${inr.format(x.road)}`).join('\n'), PRICES)
})

test('no two variants on the site share an id, whichever car they belong to', () => {
  const ids = CARS.flatMap((c) => c.variants.map((x) => x.id))
  assert.equal(new Set(ids).size, ids.length)
  for (const c of CARS) assert.equal(new Set(c.variants.map(shortName)).size, c.variants.length)
})

test('every car starts on variants it has, inside its budget slider', () => {
  for (const c of CARS) {
    const s = c.start
    for (const id of [s.picked, s.from, s.to, ...s.compare]) assert.ok(variantById(c, id), id)
    for (const b of ['ex', 'road'] as const) for (const x of c.variants) assert.ok(price(x, b) > c.budget[b][0] && price(x, b) <= c.budget[b][1], x.id)
    for (const x of c.variants) { assert.ok(c.engines.includes(x.engine)); assert.ok(c.gearboxes.includes(x.gearbox)); assert.ok(c.fuels.includes(fuelOf(x))) }
  }
})

test('a feature is never listed, ruled out and disputed at once', () => {
  for (const x of CARS.flatMap((c) => c.variants)) for (const id of FEATURE_IDS) {
    const said = [!!x.features[id], x.ruledOut.includes(id), x.disputed.includes(id)].filter(Boolean).length
    assert.ok(said <= 1, `${x.id} ${id}`)
  }
})

test('features sit on the variants the sources give them to', () => {
  const having = (id: FeatureId) => all.filter((x) => x.features[id]).map(shortName)
  assert.deepEqual(having('adas'), ['ZXi+ Petrol Automatic', 'ZXi+(O) Petrol Automatic', 'ZXi+ Petrol Automatic AWD', 'ZXi+(O) Petrol Automatic AWD'])
  assert.deepEqual(having('awd'), ['ZXi+ Petrol Automatic AWD', 'ZXi+(O) Petrol Automatic AWD'])
  assert.ok(all.every((x) => !!x.features.sunroof === x.name.includes('(O)')))
  assert.ok(all.every((x) => !!x.features.cam360 === x.name.startsWith('ZXi+')))
  assert.equal(featureText(v('ZXi+ Hybrid'), 'adas'), 'No')
  assert.equal(featureText(v('VXi Hybrid'), 'driverDisplay'), '10.25-inch')
  assert.equal(featureText(v('VXi CNG'), 'driverDisplay'), '4.2-inch')
  assert.equal(featureText(v('LXi CNG'), 'tpms'), 'No')
  // settled by Maruti Suzuki's own sheet
  for (const id of ['blindSpot', 'mirrors'] as const) assert.equal(featureText(v('ZXi(O) Petrol Automatic'), id), 'No')
  for (const id of ['paddles', 'autoHold'] as const) { assert.equal(featureText(v('ZXi+ Hybrid'), id), 'No'); assert.equal(featureText(v('VXi Petrol Automatic'), id), 'Yes') }
  assert.equal(featureText(v('LXi Petrol Manual'), 'rearCamera'), 'No')
})

test('what the sources contradict each other on is shown as that, not as yes or no', () => {
  assert.equal(featureText(v('ZXi Petrol Manual'), 'leatherette'), 'Sources differ')
  assert.ok(upgrade(v('ZXi Petrol Manual'), v('ZXi+ Petrol Manual'), 'ex').unconfirmed.includes('leatherette'))
  const r = ask({ budget: 1530000, gear: 'auto', wants: ['leatherette'] }).ask
  assert.equal(r?.disputed, true)
  assert.deepEqual(r?.cars.map(shortName), ['ZXi Petrol Automatic', 'ZXi(O) Petrol Automatic'])
})

test('every 3D model exists, and starts on a variant its car has', () => {
  for (const c of CARS) if (c.model) {
    assert.ok(variantById(c, c.model.hero), c.id)
    for (const x of c.variants) assert.ok(lookOf(c.id).dress(x).wheels.length, x.id)
    for (const f of ['car.glb', 'car-lite.glb', 'shadow.png']) assert.ok(existsSync(`public/${lookOf(c.id).folder}${f}`), `${c.id} ${f}`)
  }
})

test('the 3D Victoris wears what each variant has', () => {
  const dress = lookOf('victoris').dress
  assert.deepEqual(dress(v('LXi Petrol Manual')).wheels, ['tyre17', 'wheel_cover17'])
  assert.deepEqual(dress(v('ZXi Hybrid')).wheels, ['tyre17', 'wheel_alloy17'])
  assert.deepEqual(dress(v('ZXi+ Hybrid')).wheels, ['tyre17', 'wheel_alloy17', 'wheel_facets'])
  for (const x of all) {
    const { parts } = dress(x)
    assert.deepEqual([parts.battery, parts.gas_tanks, parts.drive_rear, parts.rails], [fuelOf(x) === 'hybrid', fuelOf(x) === 'cng', !!x.features.awd, x.name !== 'LXi'], x.id)
  }
})

test('upgrade: ZXi to ZXi(O) is the sunroof and nothing else', () => {
  const u = upgrade(v('ZXi Petrol Manual'), v('ZXi(O) Petrol Manual'), 'ex')
  assert.equal(u.diff, 7100)
  assert.deepEqual([u.gains, u.changes, u.dropped, u.unconfirmed], [['sunroof'], [], [], []])
})

test('Help me choose finds a true match, or a way in, for every mix of answers', () => {
  const wants = Object.keys(VICTORIS.wants) as FeatureId[]
  const sets: FeatureId[][] = [[], ...wants.map((x) => [x]), ...wants.flatMap((x, i) => wants.slice(i + 1).map((y) => [x, y]))]
  for (const basis of ['ex', 'road'] as const) for (const gear of [null, 'manual', 'auto'] as const) for (const fuel of [null, ...VICTORIS.fuels])
    for (const budget of [null, 1200000, 1550000, 1900000]) for (const w of sets) {
      const a: Answers = { budget, gear, fuel, wants: w }
      const r = choose(VICTORIS, a, basis)
      const least = Math.max(budget ?? Infinity, VICTORIS.budget[basis][0])
      for (const m of r.matches) assert.ok(price(m.v, basis) <= least && (!gear || gearOf(m.v) === gear) && (!fuel || fuelOf(m.v) === fuel) && w.every((id) => m.v.features[id]))
      if (!r.count) { assert.ok(r.ways.length, JSON.stringify(a)); for (const x of r.ways) assert.ok(choose(VICTORIS, x.answers, basis).matches.some((m) => m.v === x.v), x.text) }
    }
  assert.equal(ask({ fuel: 'cng' }).matches[0].reason, 'Cheapest CNG variant')
  assert.equal(ask({ fuel: 'cng', wants: ['sunroof'] }).count, 0)
  assert.ok(ask({ fuel: 'cng', wants: ['sunroof'] }).ways.some((w) => w.text === 'Choose a petrol'))
  for (const c of CARS) for (const { text, ...a } of c.quick) assert.ok(choose(c, { ...NO_ANSWERS, ...a }, 'ex').count, text)
})

test('Victoris links keep their meaning, and one car never reads the other’s', () => {
  const start = startOf(VICTORIS)
  assert.deepEqual(readChoices(VICTORIS, ''), start)
  assert.equal(writeChoices(VICTORIS, start), '')
  for (const x of all) assert.equal(readChoices(VICTORIS, writeChoices(VICTORIS, { ...start, picked: x.id })).picked, x.id)
  assert.deepEqual(readChoices(VICTORIS, '?fuel=cng&engine=k15c,p13').engines, ['k15c'])
  assert.equal(readChoices(VICTORIS, '?fuel=cng').answers.fuel, 'cng')
  assert.equal(readChoices(DUSTER, '?fuel=cng').answers.fuel, null)
  assert.equal(readChoices(DUSTER, `?car=${start.picked}`).picked, DUSTER.start.picked)
  assert.equal(readChoices(VICTORIS, '?car=iconic-p13-dct').picked, start.picked)
})
