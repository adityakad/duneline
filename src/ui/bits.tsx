import { CARS, FEATURES, price, rupees, shortName, type CarInfo, type FeatureId, type PriceBasis, type Variant } from '../data'
import { useCar } from './car'
import { useCount } from './hooks'

export const BASIS: Record<PriceBasis, string> = { ex: 'ex-showroom', road: 'on-road' }

/** A price that counts up. Screen readers get the final figure only. */
export function Rupees({ value, active = true, sign = false }: { value: number; active?: boolean; sign?: boolean }) {
  const n = useCount(value, active)
  const pre = sign && value > 0 ? '+' : ''
  return (
    <span className="num">
      <span aria-hidden="true">{pre}{rupees(n)}</span>
      <span className="sr">{pre}{rupees(value)}</span>
    </span>
  )
}

/** "18-inch alloy wheels", "Dual-zone AC", "Rear camera" */
export function featureName(v: Variant, id: FeatureId): string {
  const x = v.features[id]
  if (typeof x !== 'string') return FEATURES[id].label
  switch (id) {
    case 'airbags': case 'speakers': return x
    case 'wheels': return x.includes(' with ') ? x.replace(' with ', ' wheels with ') : `${x} wheels`
    case 'ac': return `${x} AC`
    case 'powerSeats': return x.replace('Driver’s seat', 'Powered driver’s seat').replace(' only', '')
    case 'adas': return `${x} ADAS`
    case 'leatherette': return `${x} seats`
    case 'keyless': return x
    default: return `${x} ${FEATURES[id].label.toLowerCase()}`
  }
}

/** A feature. On a car with a 3D model, tapping it shows where it sits. */
export function Chip({ text, on, onPick }: { text: string; on: boolean; onPick: () => void }) {
  if (!useCar().model) return <li className="chip still">{text}</li>
  return <li><button type="button" className="chip" aria-pressed={on} onClick={onPick}>{text}</button></li>
}

/** A row of choices where one is always on */
export function Toggle<T extends string>({ value, onChange, name, legend, options, hideLegend }: {
  value: T; onChange: (x: T) => void; name: string; legend: string; options: readonly (readonly [T, string])[]; hideLegend?: boolean
}) {
  return (
    <fieldset className="choice">
      <legend className={hideLegend ? 'sr' : undefined}>{legend}</legend>
      <div className="toggle">
        {options.map(([id, text]) => (
          <label key={id} className={value === id ? 'on' : ''}>
            <input type="radio" name={name} checked={value === id} onChange={() => onChange(id)} />
            {text}
          </label>
        ))}
      </div>
    </fieldset>
  )
}

/** All the way right means any budget */
export function BudgetSlider({ id, budget, onChange, basis }: { id: string; budget: number | null; onChange: (n: number | null) => void; basis: PriceBasis }) {
  const [min, max] = useCar().budget[basis]
  const limit = budget === null ? max : Math.min(max, Math.max(min, budget))
  return (
    <div className="slider">
      <label htmlFor={id}>Budget, {BASIS[basis]} <output htmlFor={id}>{limit >= max ? 'any' : `up to ${rupees(limit)}`}</output></label>
      <input
        id={id} type="range" min={min} max={max} step={10000} value={limit}
        aria-valuetext={limit >= max ? 'Any budget' : `Up to ${rupees(limit)}`}
        style={{ '--fill': `${((limit - min) / (max - min)) * 100}%` } as React.CSSProperties}
        onChange={(e) => { const n = Number(e.target.value); onChange(n >= max ? null : n) }}
      />
    </div>
  )
}

export function BasisToggle({ value, onChange, name }: { value: PriceBasis; onChange: (b: PriceBasis) => void; name: string }) {
  return (
    <fieldset className="toggle">
      <legend className="sr">Which price to show</legend>
      {(['ex', 'road'] as const).map((b) => (
        <label key={b} className={value === b ? 'on' : ''}>
          <input type="radio" name={name} checked={value === b} onChange={() => onChange(b)} />
          {b === 'ex' ? 'Ex-showroom' : 'On-road'}
        </label>
      ))}
    </fieldset>
  )
}

export function VariantSelect({ id, label, value, onChange, basis, empty, taken = [], all }: {
  id: string; label: string; value: string; onChange: (id: string) => void; basis: PriceBasis; empty?: string; taken?: string[]
  /** Offer every car's variants, this page's first */
  all?: boolean
}) {
  const car = useCar()
  const options = (of: CarInfo) => of.variants.map((v) => (
    <option key={v.id} value={v.id} disabled={taken.includes(v.id)}>
      {shortName(v)}, {rupees(price(v, basis))}
    </option>
  ))
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <select id={id} value={value} onChange={(e) => onChange(e.target.value)}>
        {empty && <option value="">{empty}</option>}
        {all
          ? [car, ...CARS.filter((c) => c !== car)].map((c) => <optgroup key={c.id} label={`${c.maker} ${c.name}`}>{options(c)}</optgroup>)
          : options(car)}
      </select>
    </div>
  )
}
