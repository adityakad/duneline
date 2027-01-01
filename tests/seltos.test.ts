import test from 'node:test'
import assert from 'node:assert/strict'
import { NO_ANSWERS, choose, gearOf, type Answers } from '../src/choose'
import { SELTOS } from '../src/cars/seltos'
import { DUSTER } from '../src/cars/duster'
import { CARS, closest, featureText, fuelOf, price, shortName, upgrade, type FeatureId, type Variant } from '../src/data'
import { readChoices, startOf, writeChoices } from '../src/link'

const all = SELTOS.variants
const v = (name: string): Variant => all.find((x) => shortName(x) === name) ?? assert.fail(`no variant ${name}`)

// Written out from CarDekho's Bangalore page, not from seltos.ts, so a slip there can't hide here. Ex-showroom prices ending in 01 there end in 00 here.
const PRICES = `HTE Petrol Manual 11,24,900 14,04,571
HTE(O) Petrol Manual 12,41,900 15,49,125
HTE Diesel Manual 12,93,900 16,13,372
HTK Petrol Manual 13,41,900 16,72,675
HTE(O) Petrol Automatic 13,71,900 17,09,741
HTE(O) Diesel Manual 14,03,900 17,49,276
HTK(O) Petrol Manual 14,51,900 18,08,581
HTK Petrol Automatic 14,71,900 18,33,291
HTK Diesel Manual 15,03,900 18,72,828
HTE(O) Diesel Automatic 15,32,400 19,08,040
HTK(O) Petrol Automatic 15,81,900 19,69,197
HTX Petrol Manual 15,91,900 19,81,552
HTK(O) Diesel Manual 16,13,900 20,08,731
HTK Diesel Automatic 16,33,900 20,33,443
HTK(O) Turbo DCT 16,61,900 20,68,037
HTX(A) Petrol Manual 17,01,900 21,17,456
HTX Petrol Automatic 17,21,900 21,42,167
HTK(O) Diesel Automatic 17,43,900 21,69,348
HTX Diesel Manual 17,53,900 21,81,701
HTX Turbo DCT 18,01,900 22,41,007
HTX(A) Petrol Automatic 18,31,900 22,78,072
HTX(A) Diesel Manual 18,63,900 23,17,609
GTX Petrol Automatic 18,71,900 23,27,492
HTX Diesel Automatic 18,83,900 23,42,319
HTX(A) Turbo DCT 19,11,900 23,76,912
GTX Turbo DCT 19,51,900 24,26,332
GTX(A) Petrol Automatic 19,81,900 24,63,397
X-Line(A) Petrol Automatic 19,81,900 24,63,397
HTX(A) Diesel Automatic 19,93,900 24,78,224
GTX(A) Turbo DCT 19,99,900 24,85,637
X-Line(A) Turbo DCT 19,99,900 24,85,637
GTX Diesel Automatic 19,99,900 24,85,637
GTX(A) Diesel Automatic 20,32,400 25,48,350
X-Line(A) Diesel Automatic 20,32,400 25,48,350
GTX(O) Turbo DCT 21,56,900 27,03,551
X-Line(O) Turbo DCT 21,56,900 27,03,551
X-Line(O) Diesel Automatic 21,81,900 27,34,716
GTX(O) Diesel Automatic 21,81,900 27,34,717`

test('all 38 Seltos prices match the source', () => {
  const inr = new Intl.NumberFormat('en-IN')
  assert.deepEqual(all.map((x) => `${shortName(x)} ${inr.format(x.ex)} ${inr.format(x.road)}`).sort(), PRICES.split('\n').sort())
  assert.equal(all.length, 38)
})

test('Seltos features sit on the trims the sources give them to', () => {
  const on = (id: FeatureId, names: string[]) => { for (const x of all) assert.equal(featureText(x, id) !== 'No', names.includes(x.name), `${id} on ${x.id}`) }
  const order = ['HTE', 'HTE(O)', 'HTK', 'HTK(O)', 'HTX', 'HTX(A)', 'GTX', 'GTX(A)', 'X-Line(A)', 'GTX(O)', 'X-Line(O)']
  const from = (trim: string) => order.slice(order.indexOf(trim))
  const withA = ['HTX(A)', 'GTX(A)', 'X-Line(A)', 'GTX(O)', 'X-Line(O)'], withO = ['GTX(O)', 'X-Line(O)']
  for (const id of ['airbags', 'esc', 'tpms', 'rearCamera', 'rearSensors', 'hillDescent', 'cruise', 'keyless', 'wirelessPhone', 'rearAc'] as const) on(id, order)
  on('leatherette', from('HTE(O)'))
  for (const id of ['pushStart', 'mirrors'] as const) on(id, from('HTK'))
  for (const id of ['sunroof', 'charger', 'frontSensors'] as const) on(id, from('HTK(O)'))
  for (const id of ['connected', 'ambient', 'fogLamps'] as const) on(id, from('HTX'))
  for (const id of ['adas', 'blindSpot', 'blindView', 'cam360'] as const) on(id, withA)
  for (const id of ['hud', 'dashcam', 'wipers'] as const) on(id, withO)
  for (const id of ['awd', 'rearScreen'] as const) on(id, [])
  for (const x of all) {
    assert.equal(featureText(x, 'tailgate'), 'Not listed')
    assert.equal(x.features.adas === 'Level 2+', withO.includes(x.name), x.id)
    assert.equal(x.features.driverDisplay, withA.includes(x.name) ? '12.3-inch' : '4.2-inch', x.id)
  }
})

test('what depends on the gearbox or engine', () => {
  for (const x of all) {
    const auto = x.gearbox !== 'manual', upper = !['HTE', 'HTE(O)', 'HTK'].includes(x.name)
    for (const id of ['autoHold', 'driveModes', 'terrain', 'paddles'] as const) assert.equal(featureText(x, id), auto ? 'Yes' : 'No', `${id} on ${x.id}`)
    assert.equal(x.features.cruise === 'Adaptive', !!x.features.adas && auto, x.id)
    assert.equal(!!x.features.powerSeats, upper && auto, x.id)
    assert.equal(!!x.features.ventSeats, x.name === 'HTK(O)' ? auto : upper, x.id)
  }
  const wheels = (kind: string, trims: string[]) => trims.map((t) => featureText(v(`${t} ${kind}`), 'wheels'))
  const steel = '16-inch steel with covers', split = '16-inch steel or 17-inch alloy', alloy = '17-inch alloy'
  assert.deepEqual(wheels('Petrol Manual', ['HTE', 'HTE(O)', 'HTK', 'HTK(O)', 'HTX', 'HTX(A)']), [steel, steel, steel, split, split, split])
  assert.deepEqual(wheels('Diesel Manual', ['HTE', 'HTE(O)', 'HTK', 'HTK(O)', 'HTX', 'HTX(A)']), [steel, steel, alloy, alloy, alloy, alloy])
  assert.deepEqual(wheels('Turbo DCT', ['HTK(O)', 'HTX', 'GTX', 'GTX(A)', 'X-Line(A)', 'GTX(O)', 'X-Line(O)']), [alloy, alloy, '18-inch alloy', '18-inch alloy', '18-inch black alloy', '18-inch alloy', '18-inch black alloy'])
})

test('upgrades: HTK(O) to HTX, HTX(A) to GTX loses its driver aids, and X-Line(A) matches GTX(A)', () => {
  const u = upgrade(v('HTK(O) Petrol Automatic'), v('HTX Petrol Automatic'), 'ex')
  assert.equal(u.diff, 140000)
  assert.deepEqual([[...u.gains].sort(), u.changes.map((c) => c.id).sort(), u.dropped, u.unconfirmed], [['ambient', 'connected', 'fogLamps'], ['ac', 'speakers', 'touchscreen'], [], []])
  const g = upgrade(v('HTX(A) Petrol Automatic'), v('GTX Petrol Automatic'), 'ex')
  assert.ok(g.diff > 0)
  assert.deepEqual(g.dropped.map((d) => d.id).sort(), ['adas', 'blindSpot', 'blindView', 'cam360'])
  const x = upgrade(v('GTX(A) Turbo DCT'), v('X-Line(A) Turbo DCT'), 'ex')
  assert.deepEqual([x.diff, x.gains, x.changes.map((c) => c.id), x.dropped], [0, [], ['wheels'], []])
})

test('Help me choose finds a true Seltos, or a way in, for every mix of answers', () => {
  const wants = Object.keys(SELTOS.wants) as FeatureId[]
  const sets: FeatureId[][] = [[], ...wants.map((x) => [x]), ...wants.flatMap((x, i) => wants.slice(i + 1).map((y) => [x, y]))]
  for (const gear of [null, 'manual', 'auto'] as const) for (const fuel of [null, ...SELTOS.fuels]) for (const budget of [null, 1200000, 1500000, 1800000]) for (const w of sets) {
    const a: Answers = { budget, gear, fuel, wants: w }
    const r = choose(SELTOS, a, 'ex')
    for (const m of r.matches) assert.ok(price(m.v, 'ex') <= (budget ?? Infinity) && (!gear || gearOf(m.v) === gear) && (!fuel || fuelOf(m.v) === fuel) && w.every((id) => m.v.features[id]))
    if (!r.count) { assert.ok(r.ways.length, JSON.stringify(a)); for (const x of r.ways) assert.ok(choose(SELTOS, x.answers, 'ex').matches.some((m) => m.v === x.v), x.text) }
  }
  assert.equal(choose(SELTOS, { ...NO_ANSWERS, fuel: 'diesel', gear: 'auto' }, 'ex').matches[0].reason, 'Cheapest diesel automatic')
})

test('Seltos links keep their meaning', () => {
  const start = startOf(SELTOS)
  assert.equal(writeChoices(SELTOS, start), '')
  for (const x of all) assert.equal(readChoices(SELTOS, writeChoices(SELTOS, { ...start, picked: x.id })).picked, x.id)
  const c = readChoices(SELTOS, '?fuel=diesel&engine=g15d,c15d&gearbox=dct')
  assert.deepEqual([c.answers.fuel, c.engines, c.gearboxes], ['diesel', ['g15d'], ['dct']])
  assert.equal(readChoices(DUSTER, '?car=seltos-hte-g15-manual').picked, startOf(DUSTER).picked)
})

test('the closest Seltos to another car, and back, keeps manual or automatic', () => {
  for (const other of CARS.filter((c) => c !== SELTOS)) {
    for (const x of other.variants) assert.equal(gearOf(closest(x, SELTOS, 'ex')), gearOf(x), x.id)
    for (const x of all) assert.equal(gearOf(closest(x, other, 'ex')), gearOf(x), x.id)
  }
})
