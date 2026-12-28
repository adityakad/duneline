// The page's choices, to and from the web address, so a link opens on what its sender was looking at.
// Reading is forgiving: anything a link gets wrong is ignored, and the usual starting choice is used instead.
import {
  BUDGET_RANGE, ENGINES, GEARBOXES, variantById,
  type EngineId, type GearboxId, type PriceBasis,
} from './data'

export interface FilterChoice { budget: number | null; engines: EngineId[]; gearboxes: GearboxId[] }
export interface Choices extends FilterChoice {
  basis: PriceBasis
  picked: string
  compare: string[]
  from: string
  to: string
}
export type Section = 'prices' | 'compare' | 'upgrade'

export const START: Choices = {
  basis: 'ex', budget: null, engines: [], gearboxes: [],
  picked: 'adventure-p13-manual',
  compare: ['evolution-p13-dct', 'h-techno-hyb-auto'],
  from: 'evolution-p13-manual', to: 'adventure-p13-manual',
}

const PARAMS = ['price', 'budget', 'engine', 'gearbox', 'car', 'cars', 'from', 'to']
const some = <T extends string>(text: string | null, known: Record<T, unknown>) => {
  const asked = (text ?? '').split(',')
  return (Object.keys(known) as T[]).filter((k) => asked.includes(k))
}

export function readChoices(search: string): Choices {
  const q = new URLSearchParams(search)
  const basis: PriceBasis = q.get('price') === 'road' ? 'road' : 'ex'
  const [min, max] = BUDGET_RANGE[basis]
  const asked = Number(q.get('budget'))
  const car = (name: string) => variantById(q.get(name) ?? '')?.id

  const cars = q.get('cars')
  const known = [...new Set((cars ?? '').split(','))].filter((id) => variantById(id)).slice(0, 3)
  // "cars=" on its own means none chosen; a list with nothing we recognise is a broken link
  const compare = known.length || cars === '' ? known : START.compare

  const from = car('from'), to = car('to')
  const pair = from && to && from !== to ? { from, to } : { from: START.from, to: START.to }
  return {
    basis,
    budget: asked > 0 && asked < max ? Math.max(min, Math.round(asked / 10000) * 10000) : null,
    engines: some(q.get('engine'), ENGINES),
    gearboxes: some(q.get('gearbox'), GEARBOXES),
    picked: car('car') ?? START.picked,
    compare,
    ...pair,
  }
}

/** The address bar's version: only what differs from the start. Keeps parameters that aren't ours. */
export function writeChoices(c: Choices, search = ''): string {
  const q = new URLSearchParams(search)
  PARAMS.forEach((p) => q.delete(p))
  if (c.basis !== START.basis) q.set('price', c.basis)
  if (c.budget !== null) q.set('budget', String(c.budget))
  if (c.engines.length) q.set('engine', c.engines.join())
  if (c.gearboxes.length) q.set('gearbox', c.gearboxes.join())
  if (c.picked !== START.picked) q.set('car', c.picked)
  if (c.compare.join() !== START.compare.join()) q.set('cars', c.compare.join())
  if (c.from !== START.from || c.to !== START.to) { q.set('from', c.from); q.set('to', c.to) }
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
  if (section === 'compare') q.set('cars', c.compare.join())
  if (section === 'upgrade') { q.set('from', c.from); q.set('to', c.to) }
  if (c.basis !== 'ex') q.set('price', c.basis)
  const url = new URL(page)
  url.search = tidy(q)
  url.hash = section
  return url.href
}

const tidy = (q: URLSearchParams) => {
  const s = q.toString().replaceAll('%2C', ',')
  return s && `?${s}`
}
