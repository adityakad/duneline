import { useCallback, useState } from 'react'
import { SOURCES, hybridOfferOpen, variantById, type PriceBasis, type Variant } from './data'
import { Compare } from './ui/Compare'
import { Explorer } from './ui/Explorer'
import { Hero } from './ui/Hero'
import { Offer } from './ui/Offer'
import { Upgrade } from './ui/Upgrade'
import { useNow } from './ui/hooks'

export function App() {
  const now = useNow()
  const [basis, setBasis] = useState<PriceBasis>('ex')
  const [picked, setPicked] = useState<Variant>(variantById('adventure-p13-manual')!)
  const [compare, setCompare] = useState<string[]>(['evolution-p13-dct', 'h-techno-hyb-auto'])
  const [from, setFrom] = useState('evolution-p13-manual')
  const [to, setTo] = useState('adventure-p13-manual')
  const toggleCompare = useCallback((id: string) => setCompare((c) => (c.includes(id) ? c.filter((x) => x !== id) : c.length < 3 ? [...c, id] : c)), [])
  const stepUp = (a: Variant, b: Variant) => {
    setFrom(a.id)
    setTo(b.id)
    const el = document.getElementById('upgrade')!
    el.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' })
    document.getElementById('up-from')!.focus({ preventScroll: true })
  }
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
        <Explorer {...{ basis, setBasis, picked, setPicked, compare, toggleCompare, offerOpen }} onStepUp={stepUp} />
        <Compare ids={compare} setIds={setCompare} basis={basis} setBasis={setBasis} />
        <Upgrade {...{ from, to, setFrom, setTo, basis, setBasis }} />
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
