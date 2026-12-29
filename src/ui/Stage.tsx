import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react'
import type { FeatureId, Variant } from '../data'
import { useCar } from './car'
import type { Mode, View } from '../three/stage'

export interface StageCar { v: Variant; dual?: boolean; marks?: FeatureId[] }

/** A 3D picture. The heavy code loads only once the page is idle, and a still picture stands in where 3D can't run. */
export function Stage({ mode, cars, focus = null, see = false, label, className = '', children }: {
  mode: Mode; cars: StageCar[]; focus?: FeatureId | null; see?: boolean; label: string; className?: string; children?: ReactNode
}) {
  const car = useCar()
  // the other cars' pages sit one folder down from the shared files
  const root = car.path ? '../' : './'
  const canvas = useRef<HTMLCanvasElement>(null)
  const view = useRef<View | null>(null)
  const [state, setState] = useState<'wait' | 'live' | 'off'>('wait')
  const key = cars.map((c) => `${c.v.id}${c.dual ? '+' : ''}${c.marks?.join() ?? ''}`).join('|')
  const latest = useRef({ cars, focus, see })
  latest.current = { cars, focus, see }

  useEffect(() => {
    let gone = false
    const el = canvas.current!
    const fail = () => setState('off')
    el.addEventListener('failed', fail)
    const go = () => import('../three/stage').then(({ getStudio, View }) => {
      if (gone) return
      const studio = getStudio(car, root)
      if (!studio) return fail()
      const v = (view.current = new View(studio, el, mode, () => setState('live')))
      v.setCars(latest.current.cars)
      if (latest.current.see) v.seeThrough(true)
      if (latest.current.focus) v.focus(latest.current.focus)
    }).catch(fail)
    const idle = 'requestIdleCallback' in window ? requestIdleCallback(go, { timeout: 1200 }) : setTimeout(go, 200)
    return () => {
      gone = true
      if ('cancelIdleCallback' in window) cancelIdleCallback(idle as number)
      el.removeEventListener('failed', fail)
      view.current?.dispose()
      view.current = null
    }
  }, [mode, car, root])

  useEffect(() => { view.current?.setCars(latest.current.cars) }, [key])
  useEffect(() => { view.current?.focus(focus) }, [focus])
  useEffect(() => { view.current?.seeThrough(see) }, [see])

  const turn = useCallback((az: number, el = 0) => view.current?.turn(az, el), [])
  const movable = mode !== 'hero'
  return (
    <div className={`stage ${className}`} data-state={state} data-mode={mode}>
      <canvas
        ref={canvas} role="img" aria-label={label} tabIndex={movable && state === 'live' ? 0 : undefined}
        onKeyDown={movable ? (e) => {
          const step: Record<string, [number, number]> = { ArrowLeft: [20, 0], ArrowRight: [-20, 0], ArrowUp: [0, 8], ArrowDown: [0, -8] }
          if (step[e.key]) { e.preventDefault(); turn(...step[e.key]) }
        } : undefined}
      />
      {state === 'off' && (mode === 'hero'
        ? <picture><source media="(max-aspect-ratio: 1/1)" srcSet={`${root}poster${car.path && `-${car.id}`}-tall.webp`} /><img className="poster" src={`${root}poster${car.path && `-${car.id}`}.webp`} alt="" /></picture>
        : <p className="no3d">The 3D picture couldn’t load. It needs WebGL and a working connection. Prices and features still work.</p>)}
      {movable && state === 'live' && (
        <div className="turners">
          <button type="button" aria-label="Turn left" onClick={() => turn(45)}>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5 3 10l5 5M3 10h10a7 7 0 0 1 7 7v2" /></svg>
          </button>
          <button type="button" aria-label="Turn right" onClick={() => turn(-45)}>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m16 5 5 5-5 5M21 10H11a7 7 0 0 0-7 7v2" /></svg>
          </button>
        </div>
      )}
      {children}
    </div>
  )
}
