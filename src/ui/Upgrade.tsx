import { useEffect, useState } from 'react'
import { ENGINES, FEATURES, shortName, upgrade, variantById, drivetrain, type FeatureId, type PriceBasis } from '../data'
import { BASIS, BasisToggle, Chip, Rupees, VariantSelect, featureName } from './bits'
import { useCar } from './car'
import { Share } from './Share'
import { Stage } from './Stage'

const signed = (n: number, unit: string) => `${n > 0 ? '+' : '−'}${Math.abs(n)} ${unit}`

export function Upgrade({ from, to, setFrom, setTo, basis, setBasis, link }: {
  link: string
  from: string; to: string; setFrom: (id: string) => void; setTo: (id: string) => void; basis: PriceBasis; setBasis: (b: PriceBasis) => void
}) {
  const car = useCar()
  const a = variantById(car, from)!, b = variantById(car, to)!
  const u = upgrade(a, b, basis)
  const [focus, setFocus] = useState<FeatureId | null>(null)
  useEffect(() => setFocus(null), [from, to])
  const chip = (id: FeatureId, text: string) => (
    <Chip key={id} text={text} on={focus === id} onPick={() => setFocus(focus === id ? null : id)} />
  )
  const engine = [
    a.engine !== b.engine || a.gearbox !== b.gearbox ? `${drivetrain(a)} becomes ${drivetrain(b)}` : null,
    u.hp ? signed(u.hp, ENGINES[b.engine].unit) : null,
    a.engine === b.engine && !u.nm ? null : u.nm === null ? 'Torque change not listed' : signed(u.nm, 'Nm'),
  ].filter(Boolean)
  const nothing = !u.gains.length && !u.unconfirmed.length && !u.dropped.length && !u.changes.length && !engine.length

  return (
    <section id="upgrade" className="upgrade" aria-labelledby="upgrade-title">
      <header className="head">
        <h2 id="upgrade-title">
          {u.diff > 0 ? <>What does <Rupees value={u.diff} /> more get me?</> : u.diff < 0 ? <>What do I give up for <Rupees value={-u.diff} /> less?</> : 'Same price. What changes?'}
        </h2>
        <p>Choose any two variants.{car.model && ' Tap a feature to see it on the car.'}</p>
      </header>
      <div className="slots">
        <VariantSelect id="up-from" label="From" value={from} onChange={setFrom} basis={basis} taken={[to]} />
        <VariantSelect id="up-to" label="To" value={to} onChange={setTo} basis={basis} taken={[from]} />
        <button type="button" className="swap" onClick={() => { setFrom(to); setTo(from) }}>Swap</button>
        <BasisToggle value={basis} onChange={setBasis} name="basis-upgrade" />
        <Share url={link} text={`${shortName(a)} to ${shortName(b)}: what changes on the ${car.name}`}>Share this upgrade</Share>
      </div>
      <div className="answer" data-flat={!car.model || undefined}>
        <div className="verdict">
          <p className="route"><strong>{shortName(a)}</strong> to <strong>{shortName(b)}</strong>, {BASIS[basis]}</p>
          {engine.length > 0 && <><h3>Engine and gearbox</h3><ul className="plain">{engine.map((e) => <li key={e}>{e}</li>)}</ul></>}
          {u.gains.length > 0 && <><h3>You gain</h3><ul className="chips">{u.gains.map((id) => chip(id, featureName(b, id)))}</ul></>}
          {u.unconfirmed.length > 0 && <>
            <h3>Listed for {shortName(b)} only</h3>
            <ul className="chips">{u.unconfirmed.map((id) => chip(id, featureName(b, id)))}</ul>
            <p className="fine">{u.unconfirmed.some((id) => a.disputed.includes(id)) ? `Our sources are silent or contradict each other on whether ${shortName(a)} has these.` : `Our sources don’t say whether ${shortName(a)} has these.`}</p>
          </>}
          {u.changes.length > 0 && <><h3>You swap</h3><ul className="chips">{u.changes.map((c) => chip(c.id, `${FEATURES[c.id].label}: ${c.from} to ${c.to}`))}</ul></>}
          {u.dropped.length > 0 && <>
            <h3>Not on the {shortName(b)} list</h3>
            <ul className="plain">{u.dropped.map((d) => <li key={d.id}>{featureName(a, d.id)}<span>{d.ruledOut ? 'not available' : b.disputed.includes(d.id) ? 'sources differ' : 'not listed'}</span></li>)}</ul>
            {u.dropped.some((d) => !d.ruledOut && !b.disputed.includes(d.id)) && <p className="fine">“Not listed” means our sources don’t mention it. Ask the dealer before you rule it out.</p>}
          </>}
          {nothing && <p>Nothing else differs in the listed features.</p>}
        </div>
        {car.model && <Stage mode="single" cars={[{ v: b }]} focus={focus} className="upgrade-stage" label={`3D likeness of the ${shortName(b)}. Drag, or use the arrow keys, to turn it.`}>
          <div className="tag"><strong>{b.name}</strong><span>{drivetrain(b)}</span></div>
        </Stage>}
      </div>
    </section>
  )
}
