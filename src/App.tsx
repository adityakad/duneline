import { useCallback, useEffect, useMemo, useState } from 'react'
import { flushSync } from 'react-dom'
import { SOURCES, hybridOfferOpen, variantById, type PriceBasis, type Variant } from './data'
import { Choose } from './ui/Choose'
import { Compare } from './ui/Compare'
import { Explorer } from './ui/Explorer'
import { Hero } from './ui/Hero'
import { Offer } from './ui/Offer'
import { Upgrade } from './ui/Upgrade'
import { useAddress, useNow } from './ui/hooks'
import { readChoices, sectionLink, type Choices, type FilterChoice, type Section } from './link'

export function App() {
  const now = useNow()
  const [start] = useState(() => readChoices(location.search))
  const [basis, setBasis] = useState<PriceBasis>(start.basis)
  const [filters, setFilters] = useState<FilterChoice>({ budget: start.budget, engines: start.engines, gearboxes: start.gearboxes })
  const [picked, setPicked] = useState<Variant>(variantById(start.picked)!)
  const [compare, setCompare] = useState<string[]>(start.compare)
  const [from, setFrom] = useState(start.from)
  const [to, setTo] = useState(start.to)
  const [answers, setAnswers] = useState(start.answers)
  const choices = useMemo<Choices>(() => ({ basis, ...filters, picked: picked.id, compare, from, to, answers }), [basis, filters, picked, compare, from, to, answers])
  useAddress(choices)
  const link = (s: Section) => sectionLink(s, choices, location.origin + location.pathname)
  // the sections aren't there yet when the browser first looks for the one in the link
  useEffect(() => { document.getElementById(location.hash.slice(1))?.scrollIntoView({ behavior: 'instant' }) }, [])
  const toggleCompare = useCallback((id: string) => setCompare((c) => (c.includes(id) ? c.filter((x) => x !== id) : c.length < 3 ? [...c, id] : c)), [])
  // moves the page and the keyboard focus together, once the change is on the page and has its final height
  const goTo = (section: Section, focus: string, change: () => void) => {
    flushSync(change)
    document.getElementById(section)!.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' })
    document.getElementById(focus)!.focus({ preventScroll: true })
  }
  const stepUp = (a: Variant, b: Variant) => goTo('upgrade', 'up-from', () => { setFrom(a.id); setTo(b.id) })
  const compareThese = (ids: string[]) => goTo('compare', 'slot-0', () => setCompare(ids))
  const show = (v: Variant) => goTo('prices', 'picked-name', () => {
    setPicked(v)
    setFilters({ budget: null, engines: [], gearboxes: [] }) // a filter could be hiding it
  })
  const offerOpen = hybridOfferOpen(now)

  return (
    <>
      <a className="skip" href="#prices">Skip to prices</a>
      <header className="top">
        <a href="#title" className="mark">Duneline</a>
        <nav aria-label="Sections"><a href="#prices">Prices</a><a href="#compare">Compare</a><a href="#upgrade">Upgrade</a></nav>
      </header>
      <main>
        <Hero />
        <Offer now={now} />
        <Choose {...{ answers, setAnswers, basis, setBasis, offerOpen }} onCompare={compareThese} onShow={show} link={link('choose')} />
        <Explorer {...{ basis, setBasis, filters, setFilters, picked, setPicked, compare, toggleCompare, offerOpen }} onStepUp={stepUp} link={link('prices')} />
        <Compare ids={compare} setIds={setCompare} basis={basis} setBasis={setBasis} link={link('compare')} />
        <Upgrade {...{ from, to, setFrom, setTo, basis, setBasis }} link={link('upgrade')} />
      </main>
      <footer className="foot">
        <p className="lead">Prices checked on 24 Dec 2026. On-road prices are estimates; confirm with a dealer. Renault has announced increases of up to 3.5% from January 2027.</p>
        <div className="cols">
          <div>
            <h2>Sources</h2>
            <ul>{SOURCES.map(([name, url]) => <li key={url}><a href={url} target="_blank" rel="noreferrer">{name}</a></li>)}</ul>
          </div>
          <div>
            <h2>About this site</h2>
            <p>This is an unofficial guide. It isn’t made, approved or sponsored by Renault. Renault and Duster are names that belong to their owner.</p>
            <p>The 3D car is a hand-built likeness, not an official model. Its paint shows the engine and isn’t a Renault colour. Small details may differ from the car you see at a dealer, so go by the feature lists. The parts you see inside are a simple diagram.</p>
          </div>
        </div>
      </footer>
    </>
  )
}
