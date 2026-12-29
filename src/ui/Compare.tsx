import { useMemo, useState } from 'react'
import {
  CARS, DISPUTED, ENGINES, FEATURES, FEATURE_IDS, GEARBOXES, GROUPS, NOT_LISTED, carOf, closest, featureText, findVariant, fullName, price, rupees, shortName, torqueOf,
  type FeatureId, type PriceBasis, type Variant,
} from '../data'
import { BasisToggle, Rupees, VariantSelect } from './bits'
import { pageOf, useCar } from './car'
import { Share } from './Share'
import { Stage } from './Stage'

interface Row { key: string; label: string; cells: string[]; differs: boolean }

export function Compare({ offerOpen, ids, setIds, basis, setBasis, link }: { offerOpen: boolean; link: string; ids: string[]; setIds: (ids: string[]) => void; basis: PriceBasis; setBasis: (b: PriceBasis) => void }) {
  const [only, setOnly] = useState(false)
  const car = useCar()
  const cars = ids.map((id) => findVariant(id)!)
  // once another car is here, every name says which car it belongs to
  const guests = CARS.filter((c) => c !== car && cars.some((v) => carOf(v) === c))
  const mixed = guests.length > 0
  const name = mixed ? fullName : shortName
  const title = (v: Variant) => mixed ? <><small>{carOf(v).name}</small> {shortName(v)}</> : shortName(v)
  // no picture unless every car in it has its own model
  const drawn = !!car.model && cars.every((v) => carOf(v).model)
  const cheapest = Math.min(...cars.map((v) => price(v, basis)))

  const groups = useMemo(() => {
    // a feature that none of these models is known to have, in any variant, has no row
    const models = cars.map(carOf)
    const known = FEATURE_IDS.filter((id) => models.some((c) => c.variants.some((v) => v.features[id])))
    const row = (key: string, label: string, f: (v: Variant) => string): Row => {
      const cells = cars.map(f)
      // "No" beside "Not listed" isn't a difference: no car here is known to have it
      return { key, label, cells, differs: new Set(cells).size > 1 && cells.some((c) => c !== 'No' && c !== NOT_LISTED) }
    }
    return [
      { name: 'Engine and gearbox', rows: [
        row('engine', 'Engine', (v) => ENGINES[v.engine].name),
        row('gearbox', 'Gearbox', (v) => GEARBOXES[v.gearbox]),
        row('power', 'Power', (v) => ENGINES[v.engine].power),
        row('torque', 'Torque', (v) => (torqueOf(v) ? `${torqueOf(v)} Nm` : NOT_LISTED)),
      ] },
      ...GROUPS.map((g) => ({ name: g as string, rows: known.filter((id) => FEATURES[id].group === g).map((id) => row(id, FEATURES[id].label, (v) => featureText(v, id))) })),
      { name: 'Paint', rows: [
        ...(models.some((c) => c.variants.some((v) => v.dualTone !== undefined)) ? [row('dual', 'Dual-tone paint', (v) => (v.dualTone === undefined ? NOT_LISTED : v.dualTone ? `Option, +${rupees(v.dualTone)} ex-showroom` : 'Option, no extra cost'))] : []),
        ...(models.some((c) => c.edition) ? [row('edition', `${[...new Set(models.flatMap((c) => c.edition?.name ?? []))].join(' or ')} edition`, (v) => (v.edition ? `Option, +${rupees(v.edition.ex)} ex-showroom` : carOf(v).edition ? 'No' : NOT_LISTED))] : []),
      ] },
    ]
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ids.join()])

  const count = groups.flatMap((g) => g.rows).filter((r) => r.differs).length
  // on each car, light up what it has and another one here doesn't
  const marks = (v: Variant): FeatureId[] => cars.length < 2 ? [] : FEATURE_IDS.filter((id) => v.features[id] && cars.some((o) => o.features[id] !== v.features[id]))
  const add = cars.length > 0 && cars.length < 3 ? CARS.filter((c) => !cars.some((v) => carOf(v) === c)).map((c) => ({ c, v: closest(cars[0], c, basis) })) : []
  const intro = cars.filter((v) => v.intro)
  const set = (i: number, id: string) => setIds(id ? Object.assign([...ids], { [i]: id }) : ids.filter((_, k) => k !== i))
  const cols = { '--cols': Math.max(1, ids.length) } as React.CSSProperties

  return (
    <section id="compare" className="compare" aria-labelledby="compare-title">
      <header className="head">
        <h2 id="compare-title">Side by side</h2>
        <p>Compare up to three{CARS.length > 1 && ', from any car here'}.{drawn && ' The lights on each car mark what differs.'}</p>
      </header>
      <div className="slots">
        {[0, 1, 2].map((i) => i <= ids.length && (
          <VariantSelect all key={i} id={`slot-${i}`} label={`Car ${i + 1}${mixed && cars[i] ? `: ${carOf(cars[i]).name}` : ''}`} value={ids[i] ?? ''} basis={basis} taken={ids.filter((_, k) => k !== i)}
            empty={i < ids.length ? (ids.length > 1 ? 'Remove this car' : undefined) : 'Add a variant'} onChange={(id) => set(i, id)} />
        ))}
        <BasisToggle value={basis} onChange={setBasis} name="basis-compare" />
        {cars.length > 0 && <Share url={link} text={cars.length > 1 ? `${cars.map(name).join(' vs ')}: ${mixed ? '' : `${car.name} variants `}compared` : `${shortName(cars[0])}: ${carOf(cars[0]).name} price and features`}>{cars.length > 1 ? 'Share this comparison' : 'Share this car'}</Share>}
      </div>
      {add.map(({ c, v }) => (
        <p className="beside" key={c.id}>
          <button type="button" className="btn quiet" onClick={() => { setIds([...ids, v.id]); document.getElementById(`slot-${ids.length}`)?.focus({ preventScroll: true }) }}>Add the closest {c.name}</button>
          <span>{shortName(v)}, {rupees(price(v, basis))}. Closest to the {name(cars[0])} on fuel and gearbox, then price.</span>
        </p>
      ))}
      {cars.length > 0 && <>
        {drawn && <Stage mode="line" className="compare-stage" cars={cars.map((v) => ({ v, marks: marks(v) }))} label={`3D likenesses of ${cars.map(name).join(', ')}, side by side`}>
          <div className="names-over" aria-hidden="true" style={cols}>{cars.map((v) => <strong key={v.id}>{title(v)}</strong>)}</div>
        </Stage>}
        <div className="table" role="table" aria-label="Comparison" style={cols}>
          <div className="row names" role="row">
            <span role="columnheader" className="corner">
              <label className="check"><input type="checkbox" checked={only} disabled={cars.length < 2} onChange={(e) => setOnly(e.target.checked)} /> Only differences{cars.length > 1 && ` (${count})`}</label>
            </span>
            {cars.map((v) => <strong key={v.id} role="columnheader" data-engine={v.engine}>{title(v)}</strong>)}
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
        {mixed && <div className="notes">
          <h3>Before you decide between cars</h3>
          <ul>
            <li>“Not listed” means our sources don’t mention it, not that the car lacks it. Each maker’s lists cover different things, so ask the dealer about anything that matters to you.</li>
            {new Set(cars.map((v) => ENGINES[v.engine].unit)).size > 1 && <li>Power is shown as each source gives it: hp for some cars, PS for others. The two units are within about 1.5% of each other.</li>}
            {cars.some((v) => v.disputed.length > 0) && <li>“Sources differ” means the sources we checked contradict each other, so ask a dealer before you count on that feature.</li>}
            {intro.length > 0 && <li>{intro.map(fullName).join(' and ')}: {offerOpen ? 'introductory price, for deliveries until 31 Dec 2026.' : 'introductory price, offer ended 31 Dec 2026.'}</li>}
            {guests.map((c) => <li key={c.id}>{c.name}: {c.checked} <a href={pageOf(car, c, basis)}>See its sources and all {c.variants.length} variants</a></li>)}
          </ul>
        </div>}
      </>}
    </section>
  )
}
