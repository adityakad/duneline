import { CARS, rupees, variantById, type PriceBasis } from '../data'
import { useCar } from './car'
import { Dunes } from './Dunes'
import { Stage } from './Stage'

const DUSTER_CAR = [{ v: variantById(CARS[0], 'iconic-p13-dct')! }]

/** From this car's page to another's, keeping the price type */
const pageOf = (from: string, to: string, basis: PriceBasis) => `${from ? '../' : './'}${to}${basis === 'road' ? '?price=road' : ''}`

export function Hero({ basis }: { basis: PriceBasis }) {
  const car = useCar()
  const prices = car.variants.map((v) => v.ex)
  return (
    <section className="hero" aria-labelledby="title" data-car={car.id}>
      {car.model ? <Stage mode="hero" cars={DUSTER_CAR} label="A 3D likeness of the Duster driving across dunes at dusk" className="hero-stage" /> : <Dunes />}
      <div className="hero-copy">
        <nav className="cars" aria-label="Choose a car">
          {CARS.map((c) => <a key={c.id} href={pageOf(car.path, c.path, basis)} aria-current={c.id === car.id ? 'page' : undefined}>{c.maker} {c.name}</a>)}
        </nav>
        <h1 id="title"><span>Which</span> <span>{car.name}?</span></h1>
        <p>All {car.variants.length} variants of the {car.id === 'duster' && 'new '}{car.maker} {car.name}, priced for Bangalore from {rupees(Math.min(...prices))} to {rupees(Math.max(...prices))} <span className="keep">ex-showroom</span>.</p>
        <div className="actions">
          <a className="btn" href="#choose">Help me choose</a>
          <a className="btn quiet" href="#prices">See all prices</a>
        </div>
      </div>
      <p className="hero-note">Unofficial guide. Not made or approved by {car.maker === 'Maruti' ? 'Maruti Suzuki' : car.maker}.{!car.model && ' The 3D model comes later.'}</p>
    </section>
  )
}
