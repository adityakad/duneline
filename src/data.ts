// Reading and comparing variants, whichever car they belong to. The facts are in src/cars/.
import { DUSTER, DUSTER_ENGINES } from './cars/duster'
import { VICTORIS, VICTORIS_ENGINES } from './cars/victoris'
import { SIERRA, SIERRA_ENGINES } from './cars/sierra'
import { CRETA, CRETA_ENGINES } from './cars/creta'
import { SELTOS, SELTOS_ENGINES } from './cars/seltos'
import {
  FEATURE_IDS, GEARBOXES,
  type CarInfo, type Engine, type EngineId, type FeatureId, type Fuel, type GearboxId, type PriceBasis, type Variant,
} from './cars/types'

export * from './cars/types'

/** Every car on the site, in the order they were added */
export const CARS: CarInfo[] = [DUSTER, VICTORIS, SIERRA, CRETA, SELTOS]
export const ENGINES: Record<EngineId, Engine> = { ...DUSTER_ENGINES, ...VICTORIS_ENGINES, ...SIERRA_ENGINES, ...CRETA_ENGINES, ...SELTOS_ENGINES }

export const variantById = (car: CarInfo, id: string) => car.variants.find((v) => v.id === id)
/** A variant of any car on the site */
export const findVariant = (id: string) => CARS.flatMap((c) => c.variants).find((v) => v.id === id)
export const carOf = (v: Variant) => CARS.find((c) => variantById(c, v.id))!
export const fuelOf = (v: Variant): Fuel => ENGINES[v.engine].fuel
/** In Nm, or null where the sources give no figure */
export const torqueOf = (v: Variant) => v.nm ?? ENGINES[v.engine].nm

/** "1.3 petrol, DCT" */
export const drivetrain = (v: Variant) =>
  `${ENGINES[v.engine].name}, ${v.gearbox === 'dct' ? 'DCT' : GEARBOXES[v.gearbox].toLowerCase()}${v.features.awd ? ', all-wheel drive' : ''}`

/** "Evolution 1.3 DCT", short enough for a dropdown and always unique */
export const shortName = (v: Variant) => v.short

/** "Duster Evolution 1.3 DCT", for when cars are mixed */
export const fullName = (v: Variant) => `${carOf(v).name} ${v.short}`

export const price = (v: Variant, basis: PriceBasis) => (basis === 'ex' ? v.ex : v.road)

/** Cheapest first. Equal ex-showroom prices are settled by the on-road price. */
export const byPrice = (basis: PriceBasis) => (a: Variant, b: Variant) =>
  price(a, basis) - price(b, basis) || a.road - b.road

/** The other car's variant most like this one: the same fuel first, then manual or not, then all-wheel drive, then the nearest price */
export function closest(v: Variant, other: CarInfo, basis: PriceBasis): Variant {
  const off = (o: Variant) =>
    (fuelOf(o) === fuelOf(v) ? 0 : 4) + ((o.gearbox === 'manual') === (v.gearbox === 'manual') ? 0 : 2) + (!!o.features.awd === !!v.features.awd ? 0 : 1)
  const gap = (o: Variant) => Math.abs(price(o, basis) - price(v, basis))
  return [...other.variants].sort((a, b) => off(a) - off(b) || gap(a) - gap(b))[0]
}

export interface Filters {
  budget: number
  engines: EngineId[]
  gearboxes: GearboxId[]
}

export const filterVariants = (car: CarInfo, f: Filters, basis: PriceBasis) =>
  car.variants.filter(
    (v) => price(v, basis) <= f.budget && f.engines.includes(v.engine) && f.gearboxes.includes(v.gearbox),
  ).sort(byPrice(basis))

export const NOT_LISTED = 'Not listed'
export const DISPUTED = 'Sources differ'

export function featureText(v: Variant, id: FeatureId): string {
  const value = v.features[id]
  if (value === true) return 'Yes'
  if (value) return value
  return v.ruledOut.includes(id) ? 'No' : v.disputed.includes(id) ? DISPUTED : NOT_LISTED
}

export interface Upgrade {
  diff: number
  gains: FeatureId[]
  changes: { id: FeatureId; from: string; to: string }[]
  /** On the new car's list, but the sources don't settle whether the old one has it */
  unconfirmed: FeatureId[]
  /** Listed on the first car, but not on the second */
  dropped: { id: FeatureId; ruledOut: boolean }[]
  hp: number
  /** null when either car has no torque figure listed */
  nm: number | null
}

export function upgrade(from: Variant, to: Variant, basis: PriceBasis): Upgrade {
  const gains: FeatureId[] = []
  const unconfirmed: FeatureId[] = []
  // trims with the same fuel build on each other; across two fuels, a gap in one list proves nothing
  const sure = fuelOf(from) === fuelOf(to)
  const changes: Upgrade['changes'] = []
  const dropped: Upgrade['dropped'] = []
  for (const id of FEATURE_IDS) {
    const a = from.features[id]
    const b = to.features[id]
    if (!a && b) (from.ruledOut.includes(id) || (sure && !from.disputed.includes(id)) ? gains : unconfirmed).push(id)
    else if (a && !b) dropped.push({ id, ruledOut: to.ruledOut.includes(id) })
    else if (a && b && a !== b) changes.push({ id, from: featureText(from, id), to: featureText(to, id) })
  }
  const nmA = torqueOf(from)
  const nmB = torqueOf(to)
  return {
    diff: price(to, basis) - price(from, basis),
    gains,
    unconfirmed,
    changes,
    dropped,
    hp: ENGINES[to.engine].hp - ENGINES[from.engine].hp,
    nm: nmA === null || nmB === null ? null : nmB - nmA,
  }
}

/** Hybrid introductory prices hold for deliveries until 31 Dec 2026, 23:59 IST. */
export const HYBRID_OFFER_ENDS = Date.parse('2026-12-31T23:59:00+05:30')
export const hybridOfferOpen = (now: number) => now < HYBRID_OFFER_ENDS

const inr = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 })
export const rupees = (n: number) => `₹${inr.format(Math.round(n))}`
