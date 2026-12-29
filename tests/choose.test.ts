import test from 'node:test'
import assert from 'node:assert/strict'
import { NO_ANSWERS, answered, choose as chooseFor, gearOf, silentOn as silentFor, type Answers } from '../src/choose'
import { DUSTER } from '../src/cars/duster'
import { fuelOf, price, shortName, variantById as byId, type FeatureId, type PriceBasis, type Variant } from '../src/data'

type Want = FeatureId
const VARIANTS = DUSTER.variants, WANT_IDS = Object.keys(DUSTER.wants) as Want[]
const choose = (a: Answers, b: PriceBasis) => chooseFor(DUSTER, a, b)
const silentOn = (v: Variant, id: FeatureId) => silentFor(DUSTER, v, id)
const variantById = (id: string) => byId(DUSTER, id)

const ask = (o: Partial<Answers>, basis: PriceBasis = 'ex') => choose({ ...NO_ANSWERS, ...o }, basis)
const names = (o: Partial<Answers>) => ask(o).matches.map((m) => shortName(m.v))
const ok = (v: (typeof VARIANTS)[number], a: Answers, b: PriceBasis) =>
  (a.budget === null || price(v, b) <= a.budget) && (!a.gear || gearOf(v) === a.gear) && (!a.fuel || fuelOf(v) === a.fuel) && a.wants.every((w) => v.features[w])

// every mix of gearbox, fuel, several budgets and up to three must-haves, on both prices
const every: [Answers, PriceBasis][] = []
const pairs: Want[][] = [[], ...WANT_IDS.map((x) => [x]), ...WANT_IDS.flatMap((x, i) => WANT_IDS.slice(i + 1).map((y) => [x, y])),
  ['sunroof', 'cam360', 'powerSeats'], ['sunroof', 'charger', 'wirelessPhone'], ['tailgate', 'ventSeats', 'powerSeats']]
for (const basis of ['ex', 'road'] as const) for (const gear of [null, 'manual', 'auto'] as const) for (const fuel of [null, 'petrol', 'hybrid'] as const)
  for (const budget of basis === 'ex' ? [null, 1040000, 1300000, 1500000, 1700000, 1900000] : [null, 1300000, 1800000, 2200000])
    for (const wants of pairs) every.push([{ budget, gear, fuel, wants }, basis])

test('every match really fits, over all combinations', () => {
  for (const [a, b] of every) {
    const r = choose(a, b)
    assert.equal(r.count, VARIANTS.filter((v) => ok(v, a, b)).length)
    assert.equal(r.matches.length, Math.min(3, r.count))
    assert.equal(new Set(r.matches.map((m) => m.v.id)).size, r.matches.length)
    for (const m of r.matches) assert.ok(ok(m.v, a, b), `${m.v.id} ${JSON.stringify(a)}`)
  }
})

test('the reasons are true', () => {
  for (const [a, b] of every) {
    const fits = VARIANTS.filter((v) => ok(v, a, b))
    for (const { v, reason } of choose(a, b).matches) {
      const same = (f: (x: typeof v) => unknown) => fits.filter((x) => f(x) === f(v)).every((x) => price(x, b) >= price(v, b))
      const least = fits.every((x) => price(x, b) >= price(v, b)), ties = fits.filter((x) => price(x, b) === price(v, b)).length
      if (/^Cheapest (petrol|hybrid) that fits/.test(reason)) assert.ok(same(fuelOf) && reason.includes(fuelOf(v)))
      else if (/^Cheapest (automatic|manual) that fits/.test(reason)) assert.ok(same(gearOf))
      else if (reason.startsWith('Cheapest')) assert.ok(least && ties === 1, reason)
      else if (reason.startsWith('Joint cheapest')) assert.ok(least && ties > 1, reason)
      else if (reason.startsWith('The only')) assert.equal(fits.length, 1)
      else if (reason.startsWith('Most')) assert.ok(fits.every((x) => Object.keys(x.features).length <= Object.keys(v.features).length))
      else assert.match(reason, /^Next one up/)
    }
  }
})

test('when nothing fits there is always a way in, and taking it works', () => {
  let empty = 0
  for (const [a, b] of every) {
    const r = choose(a, b)
    if (r.count) { assert.equal(r.ways.length, 0); continue }
    empty++
    assert.ok(r.ways.length > 0, JSON.stringify(a))
    for (const w of r.ways) assert.ok(choose(w.answers, b).matches.some((m) => m.v.id === w.v.id), `${w.text} ${JSON.stringify(a)}`)
  }
  assert.ok(empty > 100)
})

test('some answers worked out by hand', () => {
  assert.equal(names({ gear: 'auto', wants: ['sunroof'] })[0], 'Adventure 1.3 DCT')
  assert.equal(ask({ gear: 'auto', wants: ['sunroof'] }).matches[0].reason, 'Cheapest automatic with a panoramic sunroof')
  assert.deepEqual(names({ wants: ['powerSeats'] }), ['Hybrid Emotion'])
  assert.equal(ask({ wants: ['powerSeats'] }).matches[0].reason, 'The only variant with powered front seats')
  assert.equal(ask({ budget: 1600000, gear: 'auto', wants: ['sunroof'] }).matches[0].room, '₹61,000 under your budget')
  const r = ask({ budget: 1500000, gear: 'auto', wants: ['sunroof'] })
  assert.equal(r.count, 0)
  assert.ok(r.ways.some((w) => w.text === 'Raise your budget by ₹39,000' && shortName(w.v) === 'Adventure 1.3 DCT' && w.answers.budget === 1540000))
  assert.ok(r.ways.some((w) => w.text === 'Leave out a panoramic sunroof' && shortName(w.v) === 'Evolution 1.3 DCT'))
  assert.ok(r.ways.some((w) => w.text === 'Choose a manual' && shortName(w.v) === 'Adventure 1.0 Manual'))
})

test('a gap in the sources is a question for the dealer, never a no', () => {
  const r = ask({ fuel: 'hybrid', wants: ['wirelessPhone'] })
  assert.equal(r.count, 0)
  assert.deepEqual(r.ask?.cars.map(shortName), ['Hybrid Evolution', 'Hybrid Techno', 'Hybrid Emotion'])
  assert.equal(r.ask?.missing, 'wireless CarPlay and Android Auto')
  // the sources do rule these out for hybrids
  assert.equal(ask({ fuel: 'hybrid', wants: ['adas'] }).ask, null)
  assert.equal(silentOn(variantById('h-evolution-hyb-auto')!, 'cam360'), false)
  // a lower petrol trim isn't silent about something a higher petrol trim is listed with
  assert.equal(silentOn(variantById('authentic-p10-manual')!, 'sunroof'), false)
})

test('no answers yet is told apart from any answer', () => {
  assert.equal(answered(NO_ANSWERS), false)
  assert.equal(answered({ ...NO_ANSWERS, wants: ['adas'] }), true)
})
