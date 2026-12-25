import { VARIANTS, variantById, rupees } from '../data'
import { Stage } from './Stage'

const CAR = [{ v: variantById('iconic-p13-dct')! }]
const low = Math.min(...VARIANTS.map((v) => v.ex)), high = Math.max(...VARIANTS.map((v) => v.ex))

export function Hero() {
  return (
    <section className="hero" aria-labelledby="title">
      <Stage mode="hero" cars={CAR} label="A 3D likeness of the Duster driving across dunes at dusk" className="hero-stage" />
      <div className="hero-copy">
        <h1 id="title"><span>Which</span> <span>Duster?</span></h1>
        <p>All {VARIANTS.length} variants of the new Renault Duster, priced for Bangalore from {rupees(low)} to {rupees(high)} <span className="keep">ex-showroom</span>.</p>
        <div className="actions">
          <a className="btn" href="#prices">See all prices</a>
          <a className="btn quiet" href="#compare">Compare variants</a>
        </div>
      </div>
      <p className="hero-note">Unofficial guide. Not made or approved by Renault.</p>
    </section>
  )
}
