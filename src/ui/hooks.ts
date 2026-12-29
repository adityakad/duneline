import { useEffect, useRef, useState } from 'react'
import { writeChoices, type Choices } from '../link'
import { useCar } from './car'

export function useStill() {
  const [still, set] = useState(() => matchMedia('(prefers-reduced-motion: reduce)').matches)
  useEffect(() => {
    const q = matchMedia('(prefers-reduced-motion: reduce)')
    const f = () => set(q.matches)
    q.addEventListener('change', f)
    return () => q.removeEventListener('change', f)
  }, [])
  return still
}

/** Runs a number up (or down) to its new value */
export function useCount(value: number, active = true, ms = 800) {
  const still = useStill()
  const [shown, set] = useState(still ? value : 0)
  const from = useRef(shown)
  useEffect(() => {
    if (!active) return
    if (still) { from.current = value; set(value); return }
    const start = from.current, t0 = performance.now()
    let id = 0
    const step = (t: number) => {
      const p = Math.min(1, (t - t0) / ms)
      const v = start + (value - start) * (1 - Math.pow(1 - p, 4))
      from.current = p === 1 ? value : v
      set(from.current)
      if (p < 1) id = requestAnimationFrame(step)
    }
    id = requestAnimationFrame(step)
    return () => cancelAnimationFrame(id)
  }, [value, active, still, ms])
  return shown
}

/** True once the element has come into view */
export function useSeen<T extends Element>() {
  const ref = useRef<T>(null)
  const [seen, set] = useState(false)
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { set(true); io.disconnect() } }, { threshold: 0.08 })
    if (ref.current) io.observe(ref.current)
    return () => io.disconnect()
  }, [])
  return [ref, seen] as const
}

/** Keeps the address bar in step with the choices on the page */
export function useAddress(choices: Choices) {
  const car = useCar()
  useEffect(() => {
    const write = () => {
      const search = writeChoices(car, choices, location.search)
      if (search !== location.search) history.replaceState(history.state, '', location.pathname + search + location.hash)
    }
    // browsers limit how often the address may change, and the budget slider moves fast
    const id = setTimeout(write, 250)
    // going back to an earlier section brings back its older address, but the choices stay
    addEventListener('popstate', write)
    return () => { clearTimeout(id); removeEventListener('popstate', write) }
  }, [car, choices])
}

/** The current time, ticking every second. In development, ?now=2027-01-01T00:00 pretends it's another day. */
export function useNow() {
  const shift = useRef<number | null>(null)
  if (shift.current === null) {
    const fake = import.meta.env.DEV ? new URLSearchParams(location.search).get('now') : null
    shift.current = fake ? Date.parse(fake) - Date.now() : 0
  }
  const [now, set] = useState(() => Date.now() + shift.current!)
  useEffect(() => {
    const id = setInterval(() => set(Date.now() + shift.current!), 1000)
    return () => clearInterval(id)
  }, [])
  return now
}
