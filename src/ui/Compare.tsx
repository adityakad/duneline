import { useMemo, useState } from 'react'
import {
  DISPUTED, ENGINES, FEATURES, FEATURE_IDS, GEARBOXES, GROUPS, NOT_LISTED, featureText, price, rupees, shortName, variantById,
  type FeatureId, type PriceBasis, type Variant,
} from '../data'
import { BasisToggle, Rupees, VariantSelect } from './bits'
import { useCar } from './car'
import { Share } from './Share'
import { Stage } from './Stage'

interface Row { key: string; label: string; cells: string[]; differs: boolean }

export function Compare({ ids, setIds, basis, setBasis, link }: { link: string; ids: string[]; setIds: (ids: string[]) => void; basis: PriceBasis; setBasis: (b: PriceBasis) => void }) {
  const [only, setOnly] = useState(false)
  const car = useCar()
  const cars = ids.map((id) => variantById(car, id)!)
  const cheapest = Math.min(...cars.map((v) => price(v, basis)))

  // a feature no variant of this car is known to have has no row
  const known = useMemo(() => FEATURE_IDS.filter((id) => car.variants.some((v) => v.features[id])), [car])
  const groups = useMemo(() => {
    const row = (key: string, label: string, f: (v: Variant) => string): Row => {
      const cells = cars.map(f)
      return { key, label, cells, differs: new Set(cells).size > 1 }
    }
    return [
      { name: 'Engine and gearbox', rows: [
        row('engine', 'Engine', (v) => ENGINES[v.engine].name),
        row('gearbox', 'Gearbox', (v) => GEARBOXES[v.gearbox]),
        row('power', 'Power', (v) => ENGINES[v.engine].power),
        row('torque', 'Torque', (v) => (ENGINES[v.engine].nm ? `${ENGINES[v.engine].nm} Nm` : NOT_LISTED)),
      ] },
      ...GROUPS.map((g) => ({ name: g as string, rows: known.filter((id) => FEATURES[id].group === g).map((id) => row(id, FEATURES[id].label, (v) => featureText(v, id))) })),
      { name: 'Paint', rows: [row('dual', 'Dual-tone paint', (v) => (v.dualTone === undefined ? NOT_LISTED : v.dualTone ? `Option, +${rupees(v.dualTone)} ex-showroom` : 'Option, no extra cost'))] },
    ]
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ids.join()])

  const count = groups.flatMap((g) => g.rows).filter((r) => r.differs).length
  // on each car, light up what it has and another one here doesn't
  const marks = (v: Variant): FeatureId[] => cars.length < 2 ? [] : FEATURE_IDS.filter((id) => v.features[id] && cars.some((o) => o.features[id] !== v.features[id]))
  const set = (i: number, id: string) => setIds(id ? Object.assign([...ids], { [i]: id }) : ids.filter((_, k) => k !== i))
  const cols = { '--cols': Math.max(1, ids.length) } as React.CSSProperties

  return (
    <section id="compare" className="compare" aria-labelledby="compare-title">
      <header className="head">
        <h2 id="compare-title">Side by side</h2>
        <p>Compare up to three.{car.model && ' The lights on each car mark what differs.'}</p>
      </header>
      <div className="slots">
        {[0, 1, 2].map((i) => i <= ids.length && (
          <VariantSelect key={i} id={`slot-${i}`} label={`Car ${i + 1}`} value={ids[i] ?? ''} basis={basis} taken={ids.filter((_, k) => k !== i)}
            empty={i < ids.length ? (ids.length > 1 ? 'Remove this car' : undefined) : 'Add a variant'} onChange={(id) => set(i, id)} />
        ))}
        <BasisToggle value={basis} onChange={setBasis} name="basis-compare" />
        {cars.length > 0 && <Share url={link} text={cars.length > 1 ? `${cars.map(shortName).join(' vs ')}: ${car.name} variants compared` : `${shortName(cars[0])}: ${car.name} price and features`}>{cars.length > 1 ? 'Share this comparison' : 'Share this car'}</Share>}
      </div>
      {cars.length > 0 && <>
        {car.model && <Stage mode="line" className="compare-stage" cars={cars.map((v) => ({ v, marks: marks(v) }))} label={`3D likenesses of ${cars.map(shortName).join(', ')}, side by side`}>
          <div className="names-over" aria-hidden="true" style={cols}>{cars.map((v) => <strong key={v.id}>{shortName(v)}</strong>)}</div>
        </Stage>}
        <div className="table" role="table" aria-label="Comparison" style={cols}>
          <div className="row names" role="row">
            <span role="columnheader" className="corner">
              <label className="check"><input type="checkbox" checked={only} disabled={cars.length < 2} onChange={(e) => setOnly(e.target.checked)} /> Only differences{cars.length > 1 && ` (${count})`}</label>
            </span>
            {cars.map((v) => <strong key={v.id} role="columnheader" data-engine={v.engine}>{shortName(v)}</strong>)}
          </div>
          <div className="row prices" role="row" data-diff={new Set(cars.map((v) => price(v, basis))).size > 1 || undefined}>
            <span role="rowheader">{basis === 'ex' ? 'Ex-showroom price' : 'On-road price, Bangalore'}</span>
            {cars.map((v) => {
              const gap = price(v, basis) - cheapest
              return <span role="cell" key={v.id}><Rupees value={price(v, basis)} /><small>{cars.length < 2 ? '' : gap ? `${rupees(gap)} more` : 'Lowest here'}</small></span>
            })}
          </div>
          {groups.map((g) => {
            const rows = only ? g.rows.filter((r) => r.differs) : g.rows
            if (!rows.length) return null
            return (
              <div role="rowgroup" key={g.name} className="group">
                <div role="row" className="row title"><div role="columnheader"><h3>{g.name}</h3></div></div>
                {rows.map((r) => (
                  <div role="row" className="row" key={r.key} data-diff={r.differs || undefined}>
                    <span role="rowheader">{r.label}</span>
                    {r.cells.map((c, i) => <span role="cell" key={cars[i].id} data-empty={c === NOT_LISTED || c === DISPUTED || c === 'No' || undefined}>{c}</span>)}
                  </div>
                ))}
              </div>
            )
          })}
        </div>
      </>}
    </section>
  )
}
