import type { FeatureId, Variant } from '../data'
import type { Show } from './fx'

/** What sets one car's 3D model apart from another's. Lengths are in metres; -x is the front. */
export interface Look {
  /** Folder of model files, under public/ */
  folder: string
  front: number
  rear: number
  track: number
  hub: number
  /** Where the number plates sit: how far along, how high, and how far the rear one leans */
  plates: { front: [number, number]; rear: [number, number, number] }
  /** Each kind of wheel and tyre in the file; brakes are always shown */
  wheels: string[]
  /** What this variant has. Any part not named here is always shown. */
  dress: (v: Variant) => Dress
  plate: (v: Variant) => string
  /** Parts whose material differs from the usual one */
  own?: Record<string, string>
  /** Features that sit somewhere else than on the Duster */
  shows: Partial<Record<FeatureId, Show>>
}

export interface Dress {
  parts: Record<string, boolean>
  wheels: string[]
  /** Spoiler, mirrors and handles: painted, black, or the same as the roof */
  trim: Finish
  mirrors: Finish
  handles: Finish
  frames: 'silver' | 'grey' | 'black'
}
type Finish = 'paint' | 'roof' | 'black'

const DUSTER: Look = {
  folder: 'model/', front: -1.3285, rear: 1.3285, track: 0.785, hub: 0.35,
  plates: { front: [-2.1712, 0.627], rear: [2.0712, 0.985, -0.122] },
  wheels: ['tyre17', 'tyre18', 'wheel_steel17', 'wheel_alloy17', 'wheel_alloy18', 'wheel_plain18'],
  dress: (v) => {
    const plain = v.trim === 'authentic', hybrid = v.engine === 'hyb'
    const wheels = String(v.features.wheels)
    return {
      parts: { rails: !plain, fog_lamps: !!v.features.fogLamps, motor: hybrid, battery: hybrid, cable: hybrid },
      wheels: [
        wheels.startsWith('18') ? 'tyre18' : 'tyre17',
        wheels.includes('steel') ? 'wheel_steel17' : wheels === '18-inch alloy' ? 'wheel_alloy18' : wheels === '18-inch' ? 'wheel_plain18' : 'wheel_alloy17',
      ],
      trim: plain ? 'paint' : 'black', mirrors: 'roof', handles: 'paint', frames: plain ? 'black' : 'silver',
    }
  },
  plate: (v) => (v.engine === 'hyb' ? `${v.name.replace('Hybrid ', '')} HYBRID` : v.short).toUpperCase(),
  shows: {},
}

const VICTORIS: Look = {
  folder: 'model/victoris/', front: -1.3, rear: 1.3, track: 0.78, hub: 0.346,
  plates: { front: [-2.2172, 0.532], rear: [2.1295, 0.88, 0.07] },
  wheels: ['tyre17', 'wheel_cover17', 'wheel_alloy17', 'wheel_facets'],
  own: { wheel_alloy17: 'steel_black', wheel_facets: 'rim' },
  // from the feature list photographed by RushLane: covers on LXi and VXi, black alloys on ZXi, machined ones on ZXi+
  dress: ({ trim, engine, features: f }) => {
    const wheels = String(f.wheels), base = trim === 'lxi', led = String(f.headlamps).startsWith('LED'), hybrid = engine === 'm15h'
    return {
      parts: {
        rails: !base, light_bar: !base, fog_lamps: !!f.fogLamps, drl: led, rear_wiper: led,
        motor: hybrid, battery: hybrid, cable: hybrid, gas_tanks: engine === 'k15c', drive_rear: !!f.awd,
      },
      wheels: ['tyre17', ...(wheels.includes('steel') ? ['wheel_cover17'] : wheels.includes('machined') ? ['wheel_alloy17', 'wheel_facets'] : ['wheel_alloy17'])],
      trim: 'roof', mirrors: base ? 'black' : 'roof', handles: base ? 'black' : 'paint',
      frames: hybrid && trim !== 'vxi' ? 'grey' : 'silver',
    }
  },
  plate: ({ name, engine, gearbox, features }) => {
    const kind = engine === 'm15h' ? 'HYBRID' : engine === 'k15c' ? 'CNG' : features.awd ? 'AWD' : gearbox === 'auto' ? 'AUTO' : ''
    return `${name} ${kind}`.trim()
  },
  shows: {
    rearCamera: { shot: { az: 28, el: 24, dist: 6.2, at: [1.9, 0.6, 0] }, fx: [{ kind: 'pulse', at: [[2.17, 0.985, 0]], size: 0.16 }, { kind: 'fan', at: [2.2, 0.5, 0], turn: 0, spread: 110, reach: 3.0 }] },
    connected: { shot: { az: 48, el: 20, dist: 6, at: [1.1, 1.3, 0] }, fx: [{ kind: 'waves', at: [[1.26, 1.66, 0]], size: 0.9 }] },
    fogLamps: { shot: { az: 152, el: 8, dist: 4.0, at: [-2.0, 0.7, 0.3] }, fx: [{ kind: 'pulse', at: [[-2.06, 0.73, 0.742], [-2.06, 0.73, -0.742]], size: 0.18 }] },
    keyless: { shot: { az: 112, el: 10, dist: 4.4, at: [0, 0.9, 0.5] }, fx: [{ kind: 'waves', at: [[0.064, 0.968, 0.93]], size: 0.55 }, { kind: 'glow', parts: ['handles'] }] },
    powerSeats: { shot: { az: 232, el: 20, dist: 3.4, at: [0.1, 0.85, 0] }, see: true, fx: [{ kind: 'pulse', at: [[0, 0.6, -0.62]], size: 0.15 }] },
    headlamps: { shot: { az: 158, el: 8, dist: 4.6, at: [-2.0, 0.85, 0] }, move: { lamps: 3 }, fx: [{ kind: 'glow', parts: ['drl', 'lamp_cells', 'lamp_cover'] }] },
  },
}

const LOOKS: Record<string, Look | undefined> = { duster: DUSTER, victoris: VICTORIS }

export const lookOf = (id: string): Look => {
  const look = LOOKS[id]
  if (!look) throw new Error(`no 3D model for ${id}`)
  return look
}
