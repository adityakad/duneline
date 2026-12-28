import { useEffect, useMemo, useState } from 'react'
import {
  ENGINES, GEARBOXES, VARIANTS, byPrice, drivetrain, filterVariants, price, rupees, shortName, FEATURE_IDS, DUAL_TONE_EX, BUDGET_RANGE,
  type EngineId, type FeatureId, type GearboxId, type PriceBasis, type Variant,
} from '../data'
import { BASIS, BasisToggle, Rupees, featureName } from './bits'
import { useSeen } from './hooks'
import { Share } from './Share'
import { Stage } from './Stage'
import type { FilterChoice } from '../link'

const toggle = <T,>(list: T[], x: T) => (list.includes(x) ? list.filter((y) => y !== x) : [...list, x])

export function Explorer({ basis, setBasis, filters, setFilters, picked, setPicked, compare, toggleCompare, onStepUp, offerOpen, link }: {
  filters: FilterChoice; setFilters: (f: FilterChoice) => void; link: string
  basis: PriceBasis; setBasis: (b: PriceBasis) => void; picked: Variant; setPicked: (v: Variant) => void
  compare: string[]; toggleCompare: (id: string) => void; onStepUp: (from: Variant, to: Variant) => void; offerOpen: boolean
}) {
  const { budget, engines, gearboxes } = filters
  const change = (f: Partial<FilterChoice>) => setFilters({ ...filters, ...f })
  const [focus, setFocus] = useState<FeatureId | null>(null)
  const [see, setSee] = useState(false)
  const [dual, setDual] = useState(false)
  const [ladder, seen] = useSeen<HTMLOListElement>()

  const [min, max] = BUDGET_RANGE[basis]
  const limit = budget === null ? max : Math.min(max, Math.max(min, budget))
  const shown = useMemo(() => filterVariants({
    budget: budget === null ? Infinity : limit,
    engines: engines.length ? engines : (Object.keys(ENGINES) as EngineId[]),
    gearboxes: gearboxes.length ? gearboxes : (Object.keys(GEARBOXES) as GearboxId[]),
  }, basis), [basis, budget, limit, engines, gearboxes])
  const ids = new Set(shown.map((v) => v.id))
  const top = Math.max(...shown.map((v) => price(v, basis)), 1)
  const filtered = budget !== null || engines.length > 0 || gearboxes.length > 0
  const clear = () => setFilters({ budget: null, engines: [], gearboxes: [] })
  const rows = useMemo(() => [...VARIANTS].sort(byPrice(basis)), [basis])
  const pick = (v: Variant) => { setPicked(v); setFocus(null); if (!v.dualTone) setDual(false) }
  // if a filter hides the car on show, bring out the best one that still fits
  useEffect(() => {
    if (shown.length && !shown.some((v) => v.id === picked.id)) pick(shown.reduce((a, b) => (price(b, basis) > price(a, basis) ? b : a)))
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [shown])
  const next = rows[rows.findIndex((v) => v.id === picked.id) + 1]
  const rest = FEATURE_IDS.filter((id) => picked.features[id] && !picked.adds.includes(id))
  const chip = (id: FeatureId) => (
    <li key={id}>
      <button type="button" className="chip" aria-pressed={focus === id} onClick={() => setFocus(focus === id ? null : id)}>{featureName(picked, id)}</button>
    </li>
  )

  return (
    <section id="prices" className="explorer" aria-labelledby="prices-title">
      <header className="head">
        <h2 id="prices-title">Every price, cheapest first</h2>
        <p>Pick a variant to see it on the car. Bar colour shows the engine.</p>
      </header>

      <div className="filters">
        <BasisToggle value={basis} onChange={setBasis} name="basis" />
        <div className="slider">
          <label htmlFor="budget">Budget, {BASIS[basis]} <output htmlFor="budget">{budget === null ? 'any' : `up to ${rupees(limit)}`}</output></label>
          <input
            id="budget" type="range" min={min} max={max} step={10000} value={limit}
            aria-valuetext={budget === null ? 'Any budget' : `Up to ${rupees(limit)}`}
            style={{ '--fill': `${((limit - min) / (max - min)) * 100}%` } as React.CSSProperties}
            onChange={(e) => { const n = Number(e.target.value); change({ budget: n >= max ? null : n }) }}
          />
        </div>
        <fieldset className="pills">
          <legend>Engine</legend>
          {(Object.keys(ENGINES) as EngineId[]).map((id) => (
            <button key={id} type="button" className="pill" data-engine={id} aria-pressed={engines.includes(id)} onClick={() => change({ engines: toggle(engines, id) })}>{ENGINES[id].name}</button>
          ))}
        </fieldset>
        <fieldset className="pills">
          <legend>Gearbox</legend>
          {(Object.keys(GEARBOXES) as GearboxId[]).map((id) => (
            <button key={id} type="button" className="pill" aria-pressed={gearboxes.includes(id)} onClick={() => change({ gearboxes: toggle(gearboxes, id) })}>{GEARBOXES[id]}</button>
          ))}
        </fieldset>
        <p className="tally"><span role="status">{shown.length} of {VARIANTS.length} variants</span>{filtered && <button type="button" className="link" onClick={clear}>Clear filters</button>}</p>
        <p className="tally">{compare.length ? <a href="#compare">Compare {compare.length} chosen</a> : 'None chosen to compare'}{compare.length >= 3 && ' (three at most)'}</p>
        <Share url={link} text={`${shortName(picked)}: Duster price and features`}>Share this view</Share>
      </div>

      <div className="deck">
        <Stage
          mode="single" cars={[{ v: picked, dual }]} focus={focus} see={see} className="deck-stage"
          label={`3D likeness of the ${shortName(picked)}. Drag, or use the arrow keys, to turn it.`}
        >
          <div className="tag">
            <strong>{picked.name}</strong>
            <span>{drivetrain(picked)}</span>
          </div>
          <div className="switches">
            <button type="button" aria-pressed={see} onClick={() => { setSee(!see); setFocus(null) }}>See inside</button>
            {picked.dualTone && <button type="button" aria-pressed={dual} onClick={() => setDual(!dual)}>Dual-tone</button>}
          </div>
        </Stage>

        <ol className="ladder" ref={ladder} aria-label={`Variants by ${BASIS[basis]} price`}>
          {rows.map((v, i) => {
            const on = ids.has(v.id), p = price(v, basis), inCompare = compare.includes(v.id)
            return (
              <li key={v.id} data-out={!on || undefined} inert={!on} style={{ '--i': i } as React.CSSProperties}>
                <div className="rung" data-picked={v.id === picked.id || undefined}>
                  <button type="button" className="pick" aria-pressed={v.id === picked.id} onClick={() => pick(v)}>
                    <span className="who"><b>{v.name}</b> <span>{drivetrain(v)}</span></span>
                    <span className="cost"><Rupees value={on ? p : 0} active={seen} /></span>
                    <span className="bar" aria-hidden="true"><i data-engine={v.engine} style={{ transform: `scaleX(${seen && on ? p / top : 0})` }} /></span>
                    {v.engine === 'hyb' && <span className="intro">{offerOpen ? 'Introductory price' : 'Introductory price, offer ended 31 Dec 2026'}</span>}
                  </button>
                  <button
                    type="button" className="add" data-on={inCompare || undefined} disabled={!inCompare && compare.length >= 3}
                    aria-label={inCompare ? `Added ${shortName(v)}. Remove from comparison` : `Compare ${shortName(v)}`}
                    title={!inCompare && compare.length >= 3 ? 'You can compare three at a time' : undefined}
                    onClick={() => toggleCompare(v.id)}
                  >{inCompare ? 'Added' : 'Compare'}</button>
                </div>
              </li>
            )
          })}
          {shown.length === 0 && (
            <li className="none"><p>Nothing matches these filters.</p><button type="button" className="btn quiet" onClick={clear}>Clear filters</button></li>
          )}
        </ol>

        <div className="detail">
          <h3>{shortName(picked)}</h3>
          <dl className="facts">
            <div><dt>Ex-showroom</dt><dd><Rupees value={picked.ex} /></dd></div>
            <div><dt>On-road, Bangalore</dt><dd><Rupees value={picked.road} /></dd></div>
            <div><dt>Power</dt><dd>{ENGINES[picked.engine].power}</dd></div>
            <div><dt>Torque</dt><dd>{ENGINES[picked.engine].nm ? `${ENGINES[picked.engine].nm} Nm` : 'Not listed'}</dd></div>
          </dl>
          <h4>{picked.trim === 'authentic' || picked.trim === 'h-evolution' ? 'What you get' : 'New at this trim'}</h4>
          <ul className="chips">{picked.adds.map(chip)}</ul>
          {rest.length > 0 && (
            <details key={picked.trim}><summary>Also listed, from lower trims ({rest.length})</summary><ul className="chips">{rest.map(chip)}</ul></details>
          )}
          {picked.dualTone && (
            <p className="fine">Dual-tone paint adds {rupees(DUAL_TONE_EX)} ex-showroom. Its on-road cost is not listed.{picked.trim === 'iconic' && ' The Iconic Launch Edition costs the same as the dual-tone Iconic.'}</p>
          )}
          {next && (
            <button type="button" className="btn" onClick={() => onStepUp(picked, next)}>What does {rupees(price(next, basis) - price(picked, basis))} more get me?</button>
          )}
        </div>
      </div>
    </section>
  )
}
