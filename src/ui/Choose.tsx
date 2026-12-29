import { useMemo, useRef, type Dispatch, type SetStateAction } from 'react'
import { FUELS, GEARS, MAX_WANTS, NO_ANSWERS, answered, choose, type Answers } from '../choose'
import { FEATURES, drivetrain, price, shortName, type FeatureId, type PriceBasis, type Variant } from '../data'
import { BASIS, BasisToggle, BudgetSlider, Rupees, Toggle } from './bits'
import { useCar } from './car'
import { Share } from './Share'
import { Stage } from './Stage'

const andNames = (cars: Variant[]) => cars.map(shortName).join(', ').replace(/, ([^,]*)$/, ' and $1')

export function Choose({ answers, setAnswers, basis, setBasis, onCompare, onShow, offerOpen, link }: {
  answers: Answers; setAnswers: Dispatch<SetStateAction<Answers>>; basis: PriceBasis; setBasis: (b: PriceBasis) => void
  onCompare: (ids: string[]) => void; onShow: (v: Variant) => void; offerOpen: boolean; link: string
}) {
  const car = useCar()
  const wantIds = Object.keys(car.wants) as FeatureId[]
  const quick = car.quick.map(({ text, ...a }): [string, Answers] => [text, { ...NO_ANSWERS, ...a }])
  const change = (a: Partial<Answers>) => setAnswers((now) => ({ ...now, ...a }))
  const { budget, gear, fuel, wants } = answers
  const full = wants.length >= MAX_WANTS
  const toggle = (id: FeatureId) => setAnswers((now) => {
    const on = now.wants.includes(id)
    if (!on && now.wants.length >= MAX_WANTS) return now
    return { ...now, wants: wantIds.filter((w) => (w === id ? !on : now.wants.includes(w))) }
  })
  // the button pressed is about to go, so move the focus to what replaces it
  const take = (a: Answers) => { setAnswers(a); heading.current?.focus() }
  const { count, matches, ways, ask } = useMemo(() => choose(car, answers, basis), [car, answers, basis])
  const started = answered(answers)
  const heading = useRef<HTMLHeadingElement>(null)
  const cols = { '--cols': matches.length } as React.CSSProperties
  const title = !started ? 'Your matches will appear here' : !count ? 'Nothing fits all of that' : count > matches.length ? `${matches.length} picks from the ${count} that fit` : count === 1 ? 'One variant fits' : `${count} variants fit`

  return (
    <section id="choose" className="choose" aria-labelledby="choose-title">
      <header className="head">
        <h2 id="choose-title">Help me choose</h2>
        <p>Answer what matters to you and skip the rest.</p>
      </header>
      <div className="quiz">
        <div className="questions">
          <div className="ask-budget">
            <BudgetSlider id="choose-budget" budget={budget} onChange={(n) => change({ budget: n })} basis={basis} />
            <BasisToggle value={basis} onChange={setBasis} name="basis-choose" />
          </div>
          <Toggle name="choose-gear" legend="Gearbox" value={gear ?? 'any'} onChange={(g) => change({ gear: g === 'any' ? null : g })}
            options={[['any', 'Either'], ['manual', GEARS.manual], ['auto', GEARS.auto]] as const} />
          <Toggle name="choose-fuel" legend="Engine" value={fuel ?? 'any'} onChange={(f) => change({ fuel: f === 'any' ? null : f })}
            options={[['any', car.fuels.length > 2 ? 'Any' : 'Either'], ...car.fuels.map((f) => [f, FUELS[f]] as const)]} />
          <fieldset className="pills">
            <legend>Must-haves, up to three</legend>
            {wantIds.map((id) => (
              <button key={id} type="button" className="pill" aria-pressed={wants.includes(id)} disabled={full && !wants.includes(id)} onClick={() => toggle(id)}>{FEATURES[id].label}</button>
            ))}
          </fieldset>
          {started && <p className="tally"><a className="jump" href="#matches">{count ? 'See your matches' : 'See what would fit'}</a><button type="button" className="link" onClick={() => { setAnswers(NO_ANSWERS); document.getElementById('choose-budget')!.focus() }}>Start again</button></p>}
        </div>

        <div className="results" id="matches">
          <div role="status"><h3 ref={heading} tabIndex={-1}>{title}</h3></div>
          {!started && <>
            <p>All {car.variants.length} variants are still in the running. Answer a question, or start with one of these.</p>
            <ul className="ways">
              {quick.map(([text, a]) => (
                <li key={text}><button type="button" onClick={() => take(a)}><b>{text}</b><span>from the {shortName(choose(car, a, basis).matches[0].v)}</span></button></li>
              ))}
            </ul>
          </>}
          {started && matches.length > 0 && <>
            {car.model && <Stage mode="line" className="choose-stage" cars={matches.map(({ v }) => ({ v, marks: wants }))} label={`3D likenesses of ${andNames(matches.map((m) => m.v))}${wants.length ? ', with your must-haves lit up' : ''}`} />}
            <ul className="matches" style={cols}>
              {matches.map(({ v, reason, room }) => (
                <li key={v.id} data-engine={v.engine}>
                  <h4>{v.name}</h4>
                  <p className="what">{drivetrain(v)}</p>
                  <p className="sum"><Rupees value={price(v, basis)} /> <small>{BASIS[basis]}</small></p>
                  <p>{reason}.{room && ` ${room}.`}</p>
                  {v.intro && <p className="fine">{offerOpen ? 'Introductory price, for deliveries until 31 Dec 2026.' : 'Introductory price, offer ended 31 Dec 2026.'}</p>}
                  <button type="button" className="link" onClick={() => onShow(v)}>See everything on it<span className="sr">: {shortName(v)}</span></button>
                </li>
              ))}
            </ul>
            <div className="then">
              {matches.length > 1 && <button type="button" className="btn" onClick={() => onCompare(matches.map((m) => m.v.id))}>Compare {matches.length === 2 ? 'both' : 'all three'} side by side</button>}
              <Share url={link} text={`My ${car.name} shortlist: ${andNames(matches.map((m) => m.v))}`}>Share these matches</Share>
            </div>
          </>}
          {started && ways.length > 0 && <>
            <p>These are the smallest changes that would bring one in.</p>
            <ul className="ways">
              {ways.map((w) => (
                <li key={w.text}><button type="button" onClick={() => take(w.answers)}><b>{w.text}</b><span>for the {shortName(w.v)}</span></button></li>
              ))}
            </ul>
          </>}
          {started && ask && (
            <p className="fine note">Also ask a dealer about the {andNames(ask.cars)}. {ask.cars.length > 1 ? 'They suit' : 'It suits'} your other answers, but our sources {ask.disputed ? 'contradict each other about' : 'don’t mention'} {ask.missing}.</p>
          )}
        </div>
      </div>
    </section>
  )
}
