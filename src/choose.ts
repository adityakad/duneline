// "Help me choose": turns four answers into up to three variants, with a reason for each.
// Like the rest of the site it never reads a gap in the sources as a "no".
import { BUDGET_RANGE, FEATURE_IDS, VARIANTS, byPrice, price, rupees, type FeatureId, type PriceBasis, type Variant } from './data'

export type Gear = 'manual' | 'auto'
export type Fuel = 'petrol' | 'hybrid'
export interface Answers { budget: number | null; gear: Gear | null; fuel: Fuel | null; wants: Want[] }

export const NO_ANSWERS: Answers = { budget: null, gear: null, fuel: null, wants: [] }
export const MAX_WANTS = 3
export const GEARS: Record<Gear, string> = { manual: 'Manual', auto: 'Automatic' }
export const FUELS: Record<Fuel, string> = { petrol: 'Petrol', hybrid: 'Hybrid' }

/** The features on offer as must-haves, and how each reads in a sentence */
export const WANTS = {
  sunroof: 'a panoramic sunroof',
  cam360: 'a 360-degree camera',
  adas: 'Level 2 ADAS',
  blindSpot: 'blind-spot warning',
  rearCamera: 'a rear camera',
  frontSensors: 'front parking sensors',
  cruise: 'cruise control',
  autoHold: 'an auto-hold parking brake',
  wirelessPhone: 'wireless CarPlay and Android Auto',
  charger: 'a wireless charger',
  ventSeats: 'ventilated front seats',
  powerSeats: 'powered front seats',
  leatherette: 'leatherette seats',
  tailgate: 'a powered tailgate',
} satisfies Partial<Record<FeatureId, string>>
export type Want = keyof typeof WANTS
export const WANT_IDS = Object.keys(WANTS) as Want[]
const phrase = (id: Want) => WANTS[id]

export const gearOf = (v: Variant): Gear => (v.gearbox === 'manual' ? 'manual' : 'auto')
export const fuelOf = (v: Variant): Fuel => (v.engine === 'hyb' ? 'hybrid' : 'petrol')
export const answered = (a: Answers) => a.budget !== null || a.gear !== null || a.fuel !== null || a.wants.length > 0

/** The budget as the slider shows it: inside its range, or null for any */
export function budgetOn(budget: number | null, basis: PriceBasis): number | null {
  const [min, max] = BUDGET_RANGE[basis]
  return budget === null || budget >= max ? null : Math.max(min, budget)
}

const andList = (x: string[]) => (x.length < 2 ? x.join('') : `${x.slice(0, -1).join(', ')} and ${x[x.length - 1]}`)
const listed = new Map(VARIANTS.map((v) => [v.id, FEATURE_IDS.filter((id) => v.features[id]).length]))

/** Neither this car's list nor any other in its petrol or hybrid line mentions the feature, so its absence tells us nothing */
export const silentOn = (v: Variant, id: FeatureId) =>
  !v.ruledOut.includes(id) && !VARIANTS.some((o) => fuelOf(o) === fuelOf(v) && o.features[id])

const suits = (v: Variant, a: Answers, basis: PriceBasis) =>
  (a.budget === null || price(v, basis) <= a.budget) && (!a.gear || gearOf(v) === a.gear) && (!a.fuel || fuelOf(v) === a.fuel)

const fitting = (a: Answers, basis: PriceBasis) =>
  VARIANTS.filter((v) => suits(v, a, basis) && a.wants.every((id) => v.features[id])).sort(byPrice(basis))

export interface Match { v: Variant; reason: string; room: string | null }
/** One smallest set of changes that would bring in a car */
export interface Way { text: string; v: Variant; answers: Answers }
export interface Result {
  /** How many variants fit, before the list is cut to three */
  count: number
  matches: Match[]
  ways: Way[]
  /** Cars that suit in every way we can check, where the sources never mention a must-have */
  ask: { cars: Variant[]; missing: string } | null
}

/** "petrol automatic with a panoramic sunroof" */
function wish(a: Answers) {
  const kind = [a.fuel, a.gear && (a.gear === 'auto' ? 'automatic' : 'manual')].filter(Boolean).join(' ')
  return `${kind || 'variant'}${kind && !a.gear ? ' variant' : ''}${a.wants.length ? ` with ${andList(a.wants.map(phrase))}` : ''}`
}

export function choose(asked: Answers, basis: PriceBasis): Result {
  const a = { ...asked, budget: budgetOn(asked.budget, basis) }
  const fits = fitting(a, basis)
  return { count: fits.length, matches: pickThree(fits, a, basis), ways: fits.length ? [] : waysIn(a, basis), ask: askAbout(a, basis) }
}

function pickThree(fits: Variant[], a: Answers, basis: PriceBasis): Match[] {
  if (!fits.length) return []
  const cheapest = fits[0]
  const chosen = new Map<Variant, string>()
  const tied = fits.length > 1 && price(fits[1], basis) === price(cheapest, basis)
  chosen.set(cheapest, fits.length === 1 && VARIANTS.length > 1 ? `The only ${wish(a)}${a.budget === null ? '' : ' in your budget'}` : `${tied ? 'Joint cheapest' : 'Cheapest'} ${wish(a)}`)

  const fullest = fits.reduce((m, v) => (listed.get(v.id)! > listed.get(m.id)! ? v : m))
  if (!chosen.has(fullest)) chosen.set(fullest, 'Most features listed, of those that fit')

  // a third with something really different about it, or else the next step up
  const other = fits.find((v) => ![...chosen.keys()].some((c) => fuelOf(c) === fuelOf(v)))
  const gear = fits.find((v) => ![...chosen.keys()].some((c) => gearOf(c) === gearOf(v)))
  const next = fits.find((v) => !chosen.has(v))
  if (other) chosen.set(other, `Cheapest ${fuelOf(other)} that fits`)
  else if (gear) chosen.set(gear, `Cheapest ${gearOf(gear) === 'auto' ? 'automatic' : 'manual'} that fits`)
  else if (next) {
    const more = price(next, basis) - price(cheapest, basis)
    chosen.set(next, more ? `Next one up, ${rupees(more)} more than the ${tied ? 'joint cheapest' : 'cheapest'}` : 'Joint cheapest')
  }
  return [...chosen].sort(([x], [y]) => byPrice(basis)(x, y)).map(([v, reason]) => {
    const room = a.budget === null ? null : a.budget - price(v, basis)
    return { v, reason, room: room === null ? null : room ? `${rupees(room)} under your budget` : 'Exactly your budget' }
  })
}

/** When nothing fits: the fewest answers to change, and the cheapest car each change would bring in */
function waysIn(a: Answers, basis: PriceBasis): Way[] {
  type Loosen = { key: string; apply: (x: Answers) => Answers }
  const options: Loosen[] = [
    ...(a.budget !== null ? [{ key: 'budget', apply: (x: Answers) => ({ ...x, budget: null }) }] : []),
    ...a.wants.map((id) => ({ key: id, apply: (x: Answers) => ({ ...x, wants: x.wants.filter((w) => w !== id) }) })),
    ...(a.gear ? [{ key: 'gear', apply: (x: Answers) => ({ ...x, gear: null }) }] : []),
    ...(a.fuel ? [{ key: 'fuel', apply: (x: Answers) => ({ ...x, fuel: null }) }] : []),
  ]
  const sets = Array.from({ length: 2 ** options.length - 1 }, (_, n) => options.filter((_, i) => (n + 1) & (1 << i)))
  for (let size = 1; size <= options.length; size++) {
    const ways = sets.filter((s) => s.length === size).flatMap((set): Way[] => {
      const loose = set.reduce((x, o) => o.apply(x), a)
      const v = fitting(loose, basis)[0]
      if (!v) return []
      const keys = set.map((o) => o.key)
      const has = (k: string) => keys.includes(k)
      const dropped = a.wants.filter(has)
      const parts = [
        has('budget') && `raise your budget by ${rupees(price(v, basis) - a.budget!)}`,
        dropped.length > 0 && `leave out ${andList(dropped.map(phrase))}`,
        has('gear') && `choose ${a.gear === 'manual' ? 'an automatic' : 'a manual'}`,
        has('fuel') && `choose a ${a.fuel === 'petrol' ? 'hybrid' : 'petrol'}`,
      ].filter(Boolean) as string[]
      const text = andList(parts)
      const budget = has('budget') ? budgetOn(Math.ceil(price(v, basis) / 10000) * 10000, basis) : a.budget
      return [{
        v, text: text[0].toUpperCase() + text.slice(1),
        answers: { ...loose, budget, gear: has('gear') ? gearOf(v) : a.gear, fuel: has('fuel') ? fuelOf(v) : a.fuel },
      }]
    })
    if (ways.length) return ways.sort((x, y) => byPrice(basis)(x.v, y.v)).slice(0, 3)
  }
  return []
}

function askAbout(a: Answers, basis: PriceBasis): Result['ask'] {
  const gaps = (v: Variant) => a.wants.filter((id) => !v.features[id])
  const cars = VARIANTS.filter((v) => suits(v, a, basis) && gaps(v).length && gaps(v).every((id) => silentOn(v, id))).sort(byPrice(basis))
  // cars in one line share the same silences; keep to the cheapest car's line so the sentence is true of them all
  const same = cars.filter((v) => gaps(v).join() === gaps(cars[0]).join())
  return same.length ? { cars: same, missing: andList(gaps(same[0]).map((id) => phrase(id).replace(/^an? /, ''))) } : null
}
