import test from 'node:test'
import assert from 'node:assert/strict'
import { CARS, ENGINES, carOf, closest, findVariant, fullName, fuelOf } from '../src/data'
import { DUSTER } from '../src/cars/duster'
import { VICTORIS } from '../src/cars/victoris'
import { readChoices, sectionLink, startOf, writeChoices } from '../src/link'

const pair = ['adventure-p13-dct', 'victoris-zxi-k15-auto']
const PAGE = 'https://example.test/duneline/'

test('every variant is found by its id, under its own car', () => {
  for (const c of CARS) for (const v of c.variants) {
    assert.equal(findVariant(v.id), v)
    assert.equal(carOf(v), c)
  }
  assert.equal(findVariant('nope'), undefined)
  const names = CARS.flatMap((c) => c.variants.map(fullName))
  assert.equal(new Set(names).size, names.length)
})

test('a mixed comparison survives a link, on either page', () => {
  for (const car of CARS) {
    const c = { ...startOf(car), compare: pair }
    assert.deepEqual(readChoices(car, writeChoices(car, c)), c)
    assert.equal(sectionLink('compare', c, PAGE), `${PAGE}?cars=${pair.join()}#compare`)
  }
})

test('only the comparison may hold another car', () => {
  const start = startOf(DUSTER)
  const v = 'victoris-zxi-k15-auto', w = 'victoris-lxi-k15-manual'
  assert.deepEqual(readChoices(DUSTER, `?car=${v}&from=${v}&to=${w}`), start)
})

test('the closest variant matches on fuel and gearbox before price', () => {
  const from = findVariant('adventure-p13-dct')!
  const to = closest(from, VICTORIS, 'ex')
  assert.equal(fuelOf(to), 'petrol')
  assert.equal(to.gearbox, 'auto')
  assert.ok(!to.features.awd)
  for (const o of VICTORIS.variants) {
    if (fuelOf(o) === 'petrol' && o.gearbox === 'auto' && !o.features.awd) assert.ok(Math.abs(o.ex - from.ex) >= Math.abs(to.ex - from.ex))
  }
  // the Duster has no CNG or all-wheel drive, so the gearbox decides, then price
  const cng = VICTORIS.variants.find((v) => v.engine === 'k15c')!
  assert.equal(closest(cng, DUSTER, 'ex').gearbox, 'manual')
  for (const v of VICTORIS.variants.filter((x) => x.engine === 'm15h')) assert.equal(ENGINES[closest(v, DUSTER, 'road').engine].fuel, 'hybrid')
})
