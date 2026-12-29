import test from 'node:test'
import assert from 'node:assert/strict'
import { readChoices as readFor, sectionLink, startOf, writeChoices as writeFor, type Choices } from '../src/link'
import { DUSTER } from '../src/cars/duster'

const VARIANTS = DUSTER.variants, START = startOf(DUSTER)
const readChoices = (search: string) => readFor(DUSTER, search)
const writeChoices = (c: Choices, search?: string) => writeFor(DUSTER, c, search)

const PAGE = 'https://example.test/duneline/'
const busy: Choices = {
  basis: 'road', budget: 1850000, engines: ['p13', 'hyb'], gearboxes: ['dct'], picked: 'adventure-p13-dct',
  compare: ['adventure-p13-manual', 'iconic-p13-dct', 'h-emotion-hyb-auto'], from: 'authentic-p10-manual', to: 'iconic-p13-manual',
  answers: { budget: 2000000, gear: 'auto', fuel: 'petrol', wants: ['sunroof', 'cam360'] },
}
const search = (url: string) => new URL(url).search

test('a plain address gives the starting choices, and they add nothing to it', () => {
  assert.deepEqual(readChoices(''), START)
  assert.equal(writeChoices(START), '')
})

test('every choice survives a round trip', () => {
  assert.deepEqual(readChoices(writeChoices(busy)), busy)
  assert.deepEqual(readChoices(writeChoices({ ...START, compare: [] })).compare, [])
  for (const v of VARIANTS) assert.equal(readChoices(writeChoices({ ...START, picked: v.id })).picked, v.id)
})

test('broken links fall back instead of breaking', () => {
  assert.deepEqual(readChoices('?price=free&budget=lots&engine=diesel&gearbox=&car=nope&cars=x,y&from=a&to=b'), START)
  assert.deepEqual(readChoices('?cars=iconic-p13-dct,nope,iconic-p13-dct').compare, ['iconic-p13-dct'])
  assert.equal(readChoices(`?cars=${VARIANTS.map((v) => v.id).join()}`).compare.length, 3)
  assert.equal(readChoices('?from=iconic-p13-dct&to=iconic-p13-dct').from, START.from)
  assert.equal(readChoices('?from=iconic-p13-dct').from, START.from)
  assert.equal(readChoices('?car=__proto__&engine=constructor').engines.length, 0)
})

test('budgets stay on the slider', () => {
  assert.equal(readChoices('?budget=1').budget, 1040000)
  assert.equal(readChoices('?budget=1500000').budget, 1500000)
  for (const b of ['99999999', '1950000', '-5', 'Infinity', 'NaN', '']) assert.equal(readChoices(`?budget=${b}`).budget, null, b)
  assert.equal(readChoices('?budget=2000000&price=road').budget, 2000000)
})

test('other parameters are left alone', () => {
  assert.equal(writeChoices({ ...START, basis: 'road' }, '?utm_source=x&price=ex&cars='), '?utm_source=x&price=road')
})

test('a shared link holds its own section and nothing else', () => {
  assert.equal(sectionLink('compare', busy, PAGE), `${PAGE}?cars=adventure-p13-manual,iconic-p13-dct,h-emotion-hyb-auto&price=road#compare`)
  assert.equal(sectionLink('upgrade', START, PAGE), `${PAGE}?from=evolution-p13-manual&to=adventure-p13-manual#upgrade`)
  assert.deepEqual(readChoices(search(sectionLink('prices', busy, PAGE))), { ...busy, compare: START.compare, from: START.from, to: START.to, answers: START.answers })
  assert.deepEqual(readChoices(search(sectionLink('compare', busy, PAGE))).compare, busy.compare)
})

test('answers to "Help me choose" survive a link, and bad ones are ignored', () => {
  assert.equal(sectionLink('choose', busy, PAGE), `${PAGE}?upto=2000000&drive=auto&fuel=petrol&want=sunroof,cam360&price=road#choose`)
  assert.deepEqual(readChoices(search(sectionLink('choose', busy, PAGE))).answers, busy.answers)
  assert.deepEqual(readChoices('?upto=x&drive=sideways&fuel=coal&want=wings,toString').answers, START.answers)
  assert.equal(readChoices('?want=sunroof,cam360,adas,charger,tailgate').answers.wants.length, 3)
})

test('shared links spell out the cars even when they are the starting ones', () => {
  assert.match(sectionLink('compare', START, PAGE), /cars=evolution-p13-dct,h-techno-hyb-auto/)
  assert.match(sectionLink('prices', START, PAGE), /car=adventure-p13-manual/)
})
