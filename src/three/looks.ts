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
  /** Where the number plates sit: how far along, how high, and how far the rear one leans. One on the bumper stays put when the tailgate opens. */
  plates: { front: [number, number]; rear: [number, number, number]; onBumper?: boolean }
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
  frames: 'silver' | 'satin' | 'grey' | 'black'
}
export type Finish = 'paint' | 'roof' | 'black' | 'chrome'

const DUSTER: Look = {
  folder: 'model/', front: -1.3285, rear: 1.3285, track: 0.785, hub: 0.35,
  plates: { front: [-2.1752, 0.625], rear: [2.0835, 0.983, -0.332] },
  wheels: ['tyre17', 'tyre18', 'wheel_steel17', 'wheel_alloy17', 'wheel_alloy18', 'wheel_facets18'],
  own: { wheel_alloy17: 'alloy_dark', wheel_alloy18: 'steel_black', wheel_facets18: 'rim' },
  dress: (v) => {
    const plain = v.trim === 'authentic', hybrid = v.engine === 'hyb'
    const wheels = String(v.features.wheels)
    return {
      parts: { rails: !plain, fog_lamps: !!v.features.fogLamps, motor: hybrid, battery: hybrid, cable: hybrid },
      wheels: [
        wheels.startsWith('18') ? 'tyre18' : 'tyre17',
        // the hybrids wear the same 18-inch wheel with its outer faces cut bright
        ...(wheels.includes('steel') ? ['wheel_steel17'] : wheels.startsWith('18') ? hybrid ? ['wheel_alloy18', 'wheel_facets18'] : ['wheel_alloy18'] : ['wheel_alloy17']),
      ],
      trim: 'roof', mirrors: 'roof', handles: 'paint', frames: plain ? 'black' : 'satin',
    }
  },
  plate: (v) => (v.engine === 'hyb' ? `${v.name.replace('Hybrid ', '')} HYBRID` : v.short).toUpperCase(),
  shows: {},
}

const VICTORIS: Look = {
  folder: 'model/victoris/', front: -1.3, rear: 1.3, track: 0.78, hub: 0.346,
  plates: { front: [-2.2052, 0.487], rear: [2.1115, 0.86, -0.262] },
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
    connected: { shot: { az: 48, el: 20, dist: 6, at: [1.1, 1.3, 0] }, fx: [{ kind: 'waves', at: [[1.28, 1.62, 0]], size: 0.9 }] },
    fogLamps: { shot: { az: 152, el: 8, dist: 4.0, at: [-2.0, 0.7, 0.3] }, fx: [{ kind: 'pulse', at: [[-2.01, 0.676, 0.722], [-2.01, 0.676, -0.722]], size: 0.18 }] },
    keyless: { shot: { az: 112, el: 10, dist: 4.4, at: [0, 0.9, 0.5] }, fx: [{ kind: 'waves', at: [[0.068, 0.972, 0.88]], size: 0.55 }, { kind: 'glow', parts: ['handles'] }] },
    powerSeats: { shot: { az: 232, el: 20, dist: 3.4, at: [0.1, 0.85, 0] }, see: true, fx: [{ kind: 'pulse', at: [[0, 0.6, -0.62]], size: 0.15 }] },
    headlamps: { shot: { az: 158, el: 8, dist: 4.6, at: [-2.0, 0.85, 0] }, move: { lamps: 3 }, fx: [{ kind: 'glow', parts: ['drl', 'lamp_cells', 'lamp_cover'] }] },
  },
}

const SIERRA: Look = {
  folder: 'model/sierra/', front: -1.365, rear: 1.365, track: 0.795, hub: 0.358,
  plates: { front: [-2.1712, 0.586], rear: [2.1585, 0.558, 0], onBumper: true },
  wheels: ['tyre17', 'tyre18', 'tyre19', 'wheel_steel17', 'wheel_cover17', 'wheel_alloy17', 'wheel_facets17', 'wheel_alloy18', 'wheel_facets18', 'wheel_alloy19', 'wheel_facets19'],
  own: {
    wheel_alloy17: 'steel_black', wheel_alloy18: 'steel_black', wheel_alloy19: 'steel_black', wheel_facets17: 'rim', wheel_facets18: 'rim', wheel_facets19: 'rim',
    wheel_cover17: 'alloy', mirror: 'gloss', mirror_l: 'gloss',
    grille_teeth: 'plastic', // fades with the body in the see-through view
    // behind the painted front, the roof is black on every Sierra
    sunroof_rear: 'gloss',
  },
  dress: ({ trim, features: f }) => {
    const wheels = String(f.wheels), size = wheels.slice(0, 2)
    return {
      parts: { rails: trim !== 'smart-plus', fog_lamps: !!f.fogLamps },
      wheels: [`tyre${size}`, ...(wheels.includes('covers') ? ['wheel_cover17'] : wheels.includes('steel') ? ['wheel_steel17'] : [`wheel_alloy${size}`, `wheel_facets${size}`])],
      trim: 'paint', mirrors: 'black', handles: 'paint', frames: 'silver',
    }
  },
  plate: ({ name, engine, gearbox }) => `${name} ${engine === 's15d' ? 'DIESEL' : engine === 's15t' ? 'TURBO' : gearbox === 'dct' ? 'DCT' : 'PETROL'}`.toUpperCase(),
  shows: {
    rearCamera: { shot: { az: 28, el: 24, dist: 6.2, at: [1.9, 0.6, 0] }, fx: [{ kind: 'pulse', at: [[2.15, 0.70, 0]], size: 0.16 }, { kind: 'fan', at: [2.24, 0.5, 0], turn: 0, spread: 110, reach: 3.0 }] },
    cam360: { shot: { az: 130, el: 46, dist: 8.4, at: [0, 0.4, 0] }, fx: [{ kind: 'pulse', at: [[-2.17, 0.75, 0], [2.15, 0.70, 0], [-0.68, 1.10, 0.97], [-0.68, 1.10, -0.97]], size: 0.17 }, { kind: 'fan', at: [0, 0.06, 0], turn: 0, spread: 360, reach: 3.7 }] },
    connected: { shot: { az: 48, el: 20, dist: 6, at: [1.3, 1.35, 0] }, fx: [{ kind: 'waves', at: [[1.6, 1.71, 0]], size: 0.9 }] },
    fogLamps: { shot: { az: 152, el: 8, dist: 4.0, at: [-2.0, 0.65, 0.3] }, fx: [{ kind: 'pulse', at: [[-1.96, 0.592, 0.742], [-1.96, 0.592, -0.742]], size: 0.2 }] },
    keyless: { shot: { az: 112, el: 10, dist: 4.4, at: [0, 0.9, 0.5] }, fx: [{ kind: 'waves', at: [[-0.097, 0.982, 0.91]], size: 0.55 }, { kind: 'glow', parts: ['handles'] }] },
    headlamps: { shot: { az: 158, el: 8, dist: 4.6, at: [-2.0, 0.85, 0] }, move: { lamps: 3 }, fx: [{ kind: 'glow', parts: ['drl', 'lamp_cells', 'lamp_cover'] }] },
    powerSeats: { shot: { az: 232, el: 20, dist: 3.4, at: [0.1, 0.85, 0] }, see: true, fx: [{ kind: 'pulse', at: [[0, 0.6, -0.62]], size: 0.15 }] },
    sunroof: { shot: { az: 138, el: 40, dist: 5.4, at: [0.3, 1.3, 0] }, move: { roof: 1 }, fx: [{ kind: 'glow', parts: ['sunroof_front', 'sunroof_rear'] }] },
  },
}

const CRETA: Look = {
  folder: 'model/creta/', front: -1.305, rear: 1.305, track: 0.776, hub: 0.34,
  plates: { front: [-2.2192, 0.56], rear: [2.0732, 0.897, -0.2] },
  wheels: ['tyre16', 'tyre17', 'tyre18', 'wheel_cover16', 'wheel_alloy17', 'wheel_facets17', 'wheel_alloy18', 'wheel_facets18'],
  own: {
    wheel_alloy17: 'steel_black', wheel_alloy18: 'steel_black', wheel_facets17: 'machined', wheel_facets18: 'machined', wheel_cover16: 'alloy',
    grille_bright: 'grille', roof_arc: 'frames', sill_trim: 'frames',
  },
  // from RushLane's photos of the E, SX and King: the E has wheel covers, dark grille bars, and no rails, aerial fin or rear wiper
  dress: ({ trim, features: f }) => {
    const wheels = String(f.wheels), size = wheels.slice(0, 2), plain = ['e', 'ex', 'ex-o'].includes(trim), led = String(f.headlamps).startsWith('LED'), bare = trim === 'e'
    return {
      parts: { rails: !plain, drl: led, sill_trim: !bare, grille_bright: !plain, fin: !bare, rear_wiper: !bare, mirror_lamp: !bare, mirror_lamp_l: !bare },
      wheels: [`tyre${size}`, ...(wheels.includes('covers') ? ['wheel_cover16'] : [`wheel_alloy${size}`, `wheel_facets${size}`])],
      trim: 'roof', mirrors: 'paint', handles: plain ? 'paint' : 'chrome', frames: trim === 'king-lounge' ? 'black' : 'silver',
    }
  },
  plate: ({ name, engine, gearbox }) => `${name} ${engine === 'c15d' ? 'DIESEL' : engine === 'c15t' ? 'TURBO' : gearbox === 'auto' ? 'IVT' : 'PETROL'}`.toUpperCase(),
  shows: {
    rearCamera: { shot: { az: 28, el: 24, dist: 6.2, at: [1.9, 0.6, 0] }, fx: [{ kind: 'pulse', at: [[2.10, 0.985, 0]], size: 0.16 }, { kind: 'fan', at: [2.2, 0.5, 0], turn: 0, spread: 110, reach: 3.0 }] },
    cam360: { shot: { az: 130, el: 46, dist: 8.4, at: [0, 0.4, 0] }, fx: [{ kind: 'pulse', at: [[-2.18, 0.75, 0], [2.10, 0.985, 0], [-0.62, 1.12, 0.97], [-0.62, 1.12, -0.97]], size: 0.17 }, { kind: 'fan', at: [0, 0.06, 0], turn: 0, spread: 360, reach: 3.7 }] },
    connected: { shot: { az: 48, el: 20, dist: 6, at: [1.1, 1.3, 0] }, fx: [{ kind: 'waves', at: [[1.4, 1.64, 0]], size: 0.9 }] },
    keyless: { shot: { az: 112, el: 10, dist: 4.4, at: [0, 0.9, 0.5] }, fx: [{ kind: 'waves', at: [[0.055, 0.993, 0.88]], size: 0.55 }, { kind: 'glow', parts: ['handles'] }] },
    // the headlamps are the squares in the bumper; the strip above them is the daytime light
    headlamps: { shot: { az: 158, el: 8, dist: 4.6, at: [-2.0, 0.75, 0] }, move: { lamps: 3 }, fx: [{ kind: 'glow', parts: ['fog_lamps'] }, { kind: 'pulse', at: [[-2.02, 0.69, 0.72], [-2.02, 0.69, -0.72]], size: 0.2 }] },
    dashcam: { shot: { az: 156, el: 20, dist: 4.4, at: [-0.7, 1.2, 0] }, fx: [{ kind: 'pulse', at: [[-0.47, 1.43, 0]], size: 0.15 }, { kind: 'fan', at: [-0.6, 1.3, 0], turn: 180, spread: 70, reach: 2.6 }] },
    // our sources don't say where the rear screen is mounted, so this shows the seats it's for
    rearScreen: { shot: { az: 126, el: 28, dist: 4.1, at: [0.6, 0.9, 0] }, see: true, fx: [{ kind: 'glow', parts: ['seats_rear'] }] },
    powerSeats: { shot: { az: 232, el: 20, dist: 3.4, at: [0.1, 0.85, 0] }, see: true, fx: [{ kind: 'pulse', at: [[0, 0.6, -0.62]], size: 0.15 }] },
  },
}

const LOOKS: Record<string, Look | undefined> = { duster: DUSTER, victoris: VICTORIS, sierra: SIERRA, creta: CRETA }

export const lookOf = (id: string): Look => {
  const look = LOOKS[id]
  if (!look) throw new Error(`no 3D model for ${id}`)
  return look
}
