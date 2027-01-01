import test from 'node:test'
import assert from 'node:assert/strict'
import { NO_ANSWERS, choose, gearOf, type Answers } from '../src/choose'
import { CRETA } from '../src/cars/creta'
import { DUSTER } from '../src/cars/duster'
import { CARS, closest, featureText, fuelOf, price, shortName, upgrade, type FeatureId, type Variant } from '../src/data'
import { readChoices, startOf, writeChoices } from '../src/link'

const all = CRETA.variants
const v = (name: string): Variant => all.find((x) => shortName(x) === name) ?? assert.fail(`no variant ${name}`)

// Written out from CarDekho's Bangalore page, not from creta.ts, so a slip there can't hide here. "Dual" and "Knight" prices are whole prices.
const PRICES = `E Petrol Manual 10,95,700 13,68,494
EX Petrol Manual 12,11,700 15,11,812
E Diesel Manual 12,69,000 15,82,607
EX(O) Petrol Manual 13,19,200 16,44,629
EX Diesel Manual 13,81,000 17,20,983
S(O) Petrol Manual 14,25,700 17,76,210 Knight 14,39,200 17,92,890
EX(O) Petrol Automatic 14,54,700 18,12,039
EX(O) Diesel Manual 14,88,200 18,53,429
SX Petrol Manual 15,09,400 18,79,621 Dual 15,24,400 18,98,154
S(O) Petrol Automatic 15,70,700 19,55,358
S(O) Diesel Manual 15,99,700 19,91,188 Knight 16,18,200 20,14,044
EX(O) Diesel Automatic 16,23,200 20,20,221
SX Premium Petrol Manual 16,39,200 20,39,990 Dual 16,54,200 20,58,522
King Petrol Manual 17,27,800 21,49,455 Dual 17,42,800 21,67,988
S(O) Diesel Automatic 17,44,700 21,70,335
SX Premium Petrol Automatic 17,83,700 22,18,520 Dual 17,98,700 22,37,052
SX Premium Diesel Manual 18,07,700 22,48,171 Dual 18,22,700 22,66,704
King Petrol Automatic 18,68,800 23,23,661 Dual 18,83,800 23,42,194 Knight 18,83,300 23,41,576
King Diesel Manual 18,95,300 23,56,402 Dual 19,10,300 23,74,934
King Lounge Petrol Automatic 19,21,700 23,89,019 Dual 19,36,700 24,07,552
King Diesel Automatic 19,83,300 24,65,126 Dual 19,98,300 24,83,659
King Turbo DCT 19,91,300 24,75,010 Dual 20,06,300 25,15,812
King Lounge Diesel Automatic 20,33,200 25,49,346 Dual 20,48,200 25,68,045`

test('all 23 Creta prices, and the dual-tone and Knight ones, match the source', () => {
  const inr = new Intl.NumberFormat('en-IN')
  const line = (x: Variant) => `${shortName(x)} ${inr.format(x.ex)} ${inr.format(x.road)}`
    + (x.dualTone ? ` Dual ${inr.format(x.ex + x.dualTone)} ${inr.format(x.road + x.dualToneRoad!)}` : '')
    + (x.edition ? ` Knight ${inr.format(x.ex + x.edition.ex)} ${inr.format(x.road + x.edition.road)}` : '')
  assert.deepEqual(all.map(line).sort(), PRICES.split('\n').sort())
  assert.equal(all.length, 23)
})

test('Creta features start on the trim the sources give them to', () => {
  const order = ['E', 'EX', 'EX(O)', 'S(O)', 'SX', 'SX Premium', 'King', 'King Lounge']
  const from = (id: FeatureId, trim: string) => {
    for (const x of all) assert.equal(!!x.features[id], order.indexOf(x.name) >= order.indexOf(trim), `${id} on ${x.id}`)
  }
  for (const id of ['airbags', 'esc', 'tpms', 'rearSensors', 'rearAc'] as const) from(id, 'E')
  for (const id of ['touchscreen', 'wirelessPhone', 'speakers', 'pushStart', 'keyless'] as const) from(id, 'EX')
  for (const id of ['sunroof', 'rearCamera'] as const) from(id, 'EX(O)')
  for (const id of ['cruise', 'mirrors', 'dashcam'] as const) from(id, 'S(O)')
  for (const id of ['connected', 'charger', 'leatherette', 'ambient'] as const) from(id, 'SX')
  for (const id of ['ventSeats', 'powerSeats', 'cam360', 'blindView', 'frontSensors'] as const) from(id, 'SX Premium')
  for (const id of ['adas', 'blindSpot', 'wipers'] as const) from(id, 'King')
  from('rearScreen', 'King Lounge')
  assert.equal(featureText(v('E Petrol Manual'), 'keyless'), 'Sources differ')
  assert.equal(featureText(v('E Petrol Manual'), 'touchscreen'), 'No')
  assert.equal(featureText(v('King Petrol Manual'), 'tailgate'), 'Not listed')
})

test('what depends on the gearbox, and values that change up the range', () => {
  for (const x of all) {
    const high = !['E', 'EX', 'EX(O)'].includes(x.name), auto = x.gearbox !== 'manual'
    for (const id of ['autoHold', 'driveModes', 'terrain', 'paddles'] as const) assert.equal(featureText(x, id), high && auto ? 'Yes' : 'No', `${id} on ${x.id}`)
    assert.equal(x.features.cruise === 'Adaptive', !!x.features.adas && auto, x.id)
  }
  const across = (id: FeatureId) => ['E', 'EX', 'EX(O)', 'S(O)', 'SX', 'SX Premium', 'King'].map((t) => featureText(v(`${t} Petrol Manual`), id))
  assert.deepEqual(across('wheels'), [...Array(3).fill('16-inch steel with covers'), ...Array(3).fill('17-inch alloy'), '18-inch alloy'])
  assert.deepEqual(across('headlamps'), ['Halogen projector', 'Halogen projector', ...Array(5).fill('LED')])
  assert.deepEqual(across('speakers'), ['No', ...Array(4).fill('6 speakers'), '8-speaker Bose', '8-speaker Bose'])
  assert.deepEqual(across('driverDisplay'), [...Array(4).fill('Small colour screen'), ...Array(3).fill('10.25-inch')])
  assert.deepEqual(across('powerSeats'), [...Array(5).fill('No'), 'Driver’s seat only', 'Yes'])
})

test('upgrades: S(O) to SX, and King to King Lounge', () => {
  const u = upgrade(v('S(O) Petrol Manual'), v('SX Petrol Manual'), 'ex')
  assert.equal(u.diff, 83700)
  assert.deepEqual([u.gains, u.changes.map((c) => c.id), u.dropped, u.unconfirmed], [['connected', 'charger', 'leatherette', 'ambient'], ['driverDisplay', 'touchscreen'], [], []])
  const l = upgrade(v('King Petrol Automatic'), v('King Lounge Petrol Automatic'), 'ex')
  assert.deepEqual([l.gains, l.changes, l.dropped], [['rearScreen'], [], []])
})

test('Help me choose finds a true Creta, or a way in, for every mix of answers', () => {
  const wants = Object.keys(CRETA.wants) as FeatureId[]
  const sets: FeatureId[][] = [[], ...wants.map((x) => [x]), ...wants.flatMap((x, i) => wants.slice(i + 1).map((y) => [x, y]))]
  for (const gear of [null, 'manual', 'auto'] as const) for (const fuel of [null, ...CRETA.fuels]) for (const budget of [null, 1200000, 1500000, 1800000]) for (const w of sets) {
    const a: Answers = { budget, gear, fuel, wants: w }
    const r = choose(CRETA, a, 'ex')
    for (const m of r.matches) assert.ok(price(m.v, 'ex') <= (budget ?? Infinity) && (!gear || gearOf(m.v) === gear) && (!fuel || fuelOf(m.v) === fuel) && w.every((id) => m.v.features[id]))
    if (!r.count) { assert.ok(r.ways.length, JSON.stringify(a)); for (const x of r.ways) assert.ok(choose(CRETA, x.answers, 'ex').matches.some((m) => m.v === x.v), x.text) }
  }
  assert.equal(choose(CRETA, { ...NO_ANSWERS, fuel: 'diesel', gear: 'auto' }, 'ex').matches[0].reason, 'Cheapest diesel automatic')
})

test('Creta links keep their meaning', () => {
  const start = startOf(CRETA)
  assert.equal(writeChoices(CRETA, start), '')
  for (const x of all) assert.equal(readChoices(CRETA, writeChoices(CRETA, { ...start, picked: x.id })).picked, x.id)
  const c = readChoices(CRETA, '?fuel=diesel&engine=c15d,s15d&gearbox=dct')
  assert.deepEqual([c.answers.fuel, c.engines, c.gearboxes], ['diesel', ['c15d'], ['dct']])
  assert.equal(readChoices(DUSTER, '?car=creta-e-c15-manual').picked, startOf(DUSTER).picked)
})

test('the closest Creta to another car, and back, keeps manual or automatic', () => {
  for (const other of CARS.filter((c) => c !== CRETA)) {
    for (const x of other.variants) assert.equal(gearOf(closest(x, CRETA, 'ex')), gearOf(x), x.id)
    for (const x of all) assert.equal(gearOf(closest(x, other, 'ex')), gearOf(x), x.id)
  }
})

test('one car’s special edition is never named on another', () => {
  for (const c of CARS) for (const x of c.variants) assert.ok(!x.edition || c.edition, x.id)
  assert.deepEqual(CARS.map((c) => c.edition?.name), [undefined, undefined, 'Dark', 'Knight', undefined])
})
