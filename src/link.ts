// The page's choices, to and from the web address, so a link opens on what its sender was looking at.
// Reading is forgiving: anything a link gets wrong is ignored, and the usual starting choice is used instead.
import { GEARS, MAX_WANTS, NO_ANSWERS, type Answers, type Gear } from './choose'
import { findVariant, variantById, type CarInfo, type EngineId, type FeatureId, type GearboxId, type PriceBasis } from './data'

export interface FilterChoice { budget: number | null; engines: EngineId[]; gearboxes: GearboxId[] }
export interface Choices extends FilterChoice {
  basis: PriceBasis
  picked: string
  compare: string[]
  from: string
  to: string
  answers: Answers
}
export type Section = 'choose' | 'prices' | 'compare' | 'upgrade'

/** What a page shows before anyone has chosen anything */
export const startOf = (car: CarInfo): Choices => ({ basis: 'ex', budget: null, engines: [], gearboxes: [], ...car.start, answers: NO_ANSWERS })

const PARAMS = ['price', 'budget', 'engine', 'gearbox', 'car', 'cars', 'from', 'to', 'upto', 'drive', 'fuel', 'want']
const some = <T extends string>(text: string | null, known: readonly T[]) => {
  const asked = (text ?? '').split(',')
  return known.filter((k) => asked.includes(k))
}

export function readChoices(car: CarInfo, search: string): Choices {
  const start = startOf(car)
  const q = new URLSearchParams(search)
  const basis: PriceBasis = q.get('price') === 'road' ? 'road' : 'ex'
  const [min, max] = car.budget[basis]
  const money = (name: string) => {
    const asked = Number(q.get(name))
    return asked > 0 && asked < max ? Math.max(min, Math.round(asked / 10000) * 10000) : null
  }
  const variant = (name: string) => variantById(car, q.get(name) ?? '')?.id

  // the one choice that may hold other cars' variants
  const cars = q.get('cars')
  const known = [...new Set((cars ?? '').split(','))].filter((id) => findVariant(id)).slice(0, 3)
  // "cars=" on its own means none chosen; a list with nothing we recognise is a broken link
  const compare = known.length || cars === '' ? known : start.compare

  const from = variant('from'), to = variant('to')
  const pair = from && to && from !== to ? { from, to } : { from: start.from, to: start.to }
  return {
    basis,
    budget: money('budget'),
    engines: some(q.get('engine'), car.engines),
    gearboxes: some(q.get('gearbox'), car.gearboxes),
    picked: variant('car') ?? start.picked,
    compare,
    ...pair,
    answers: {
      budget: money('upto'),
      gear: some(q.get('drive'), Object.keys(GEARS) as Gear[])[0] ?? null,
      fuel: some(q.get('fuel'), car.fuels)[0] ?? null,
      wants: some(q.get('want'), Object.keys(car.wants) as FeatureId[]).slice(0, MAX_WANTS),
    },
  }
}

/** The address bar's version: only what differs from the start. Keeps parameters that aren't ours. */
export function writeChoices(car: CarInfo, c: Choices, search = ''): string {
  const start = startOf(car)
  const q = new URLSearchParams(search)
  PARAMS.forEach((p) => q.delete(p))
  if (c.basis !== start.basis) q.set('price', c.basis)
  if (c.budget !== null) q.set('budget', String(c.budget))
  if (c.engines.length) q.set('engine', c.engines.join())
  if (c.gearboxes.length) q.set('gearbox', c.gearboxes.join())
  if (c.picked !== start.picked) q.set('car', c.picked)
  if (c.compare.join() !== start.compare.join()) q.set('cars', c.compare.join())
  if (c.from !== start.from || c.to !== start.to) { q.set('from', c.from); q.set('to', c.to) }
  setAnswers(q, c.answers)
  return tidy(q)
}

/** A link to one section, holding only what that section shows. Its cars are always spelled out, so it keeps its meaning if the start ever changes. */
export function sectionLink(section: Section, c: Choices, page: string): string {
  const q = new URLSearchParams()
  if (section === 'prices') {
    if (c.budget !== null) q.set('budget', String(c.budget))
    if (c.engines.length) q.set('engine', c.engines.join())
    if (c.gearboxes.length) q.set('gearbox', c.gearboxes.join())
    q.set('car', c.picked)
  }
  if (section === 'choose') setAnswers(q, c.answers)
  if (section === 'compare') q.set('cars', c.compare.join())
  if (section === 'upgrade') { q.set('from', c.from); q.set('to', c.to) }
  if (c.basis !== 'ex') q.set('price', c.basis)
  const url = new URL(page)
  url.search = tidy(q)
  url.hash = section
  return url.href
}

const setAnswers = (q: URLSearchParams, a: Answers) => {
  if (a.budget !== null) q.set('upto', String(a.budget))
  if (a.gear) q.set('drive', a.gear)
  if (a.fuel) q.set('fuel', a.fuel)
  if (a.wants.length) q.set('want', a.wants.join())
}

const tidy = (q: URLSearchParams) => {
  const s = q.toString().replaceAll('%2C', ',')
  return s && `?${s}`
}
