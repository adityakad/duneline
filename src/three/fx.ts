import {
  AdditiveBlending, BufferAttribute, BufferGeometry, CircleGeometry, Color, DoubleSide, Group, Mesh, Points,
  RingGeometry, ShaderMaterial, SphereGeometry, Vector3, type IUniform, type Object3D,
} from 'three'
import type { FeatureId } from '../data'
import type { Car, Moves } from './car'
import type { Look } from './looks'

type P = [number, number, number]
/** Looking from: angle round the car (0 = behind, 90 = its left, 180 = in front), height angle, distance */
export interface Shot { az: number; el: number; dist: number; at: P }

type Effect =
  | { kind: 'pulse' | 'bubble' | 'waves'; at: P[]; size?: number }
  | { kind: 'fan'; at: P; turn: number; spread: number; reach: number }
  | { kind: 'flow'; from: P; to: P; tint?: number }
  | { kind: 'glow'; parts: string[] }
  | { kind: 'wheels' }

export interface Show { shot: Shot; see?: boolean; move?: Partial<Moves>; fx: Effect[] }

const WHEELS: P[] = [[-1.33, 0.35, 0.92], [1.33, 0.35, 0.92], [-1.33, 0.35, -0.92], [1.33, 0.35, -0.92]]
/** Over the rear seats, looking down at the front */
const cabin = (at: P, dist = 3.3): Shot => ({ az: 13, el: 31, dist, at })
const DASH: P = [-0.62, 1.09, 0.03], DIAL: P = [-0.64, 1.085, -0.365], WHEEL: P = [-0.5, 0.97, -0.365]

/** How each listed feature is shown on the model. Positions are schematic, and shared unless a car's look overrides them. */
const SHOWS: Partial<Record<FeatureId, Show>> = {
  airbags: { shot: { az: 128, el: 22, dist: 4.9, at: [0, 0.95, 0] }, see: true, fx: [{ kind: 'bubble', at: [[-0.38, 1.02, -0.365], [-0.52, 1.0, 0.365], [0.02, 0.85, 0.62], [0.02, 0.85, -0.62], [0.35, 1.36, 0.6], [0.35, 1.36, -0.6]], size: 0.17 }] },
  esc: { shot: { az: 118, el: 18, dist: 6.2, at: [0, 0.6, 0] }, fx: [{ kind: 'wheels' }, { kind: 'pulse', at: [WHEELS[0], WHEELS[1]], size: 0.5 }] },
  rearSensors: { shot: { az: 30, el: 24, dist: 5.8, at: [1.9, 0.5, 0] }, fx: [{ kind: 'fan', at: [2.16, 0.55, 0.52], turn: 8, spread: 58, reach: 1.3 }, { kind: 'fan', at: [2.18, 0.55, 0], turn: 0, spread: 58, reach: 1.3 }, { kind: 'fan', at: [2.16, 0.55, -0.52], turn: -8, spread: 58, reach: 1.3 }] },
  awd: { shot: { az: 62, el: 26, dist: 6.4, at: [0.3, 0.4, 0] }, see: true, fx: [{ kind: 'glow', parts: ['drive_rear'] }, { kind: 'flow', from: [-1.15, 0.44, 0], to: [1.3, 0.4, 0] }, { kind: 'pulse', at: WHEELS, size: 0.36 }] },
  hillDescent: { shot: { az: 128, el: 14, dist: 6.4, at: [0, 0.55, 0] }, fx: [{ kind: 'pulse', at: WHEELS, size: 0.4 }] },
  driveModes: { shot: cabin([-0.3, 0.8, 0], 1.9), see: true, fx: [{ kind: 'pulse', at: [[-0.3, 0.79, 0]], size: 0.14 }] },
  hud: { shot: cabin([-0.8, 1.16, -0.365], 1.8), see: true, fx: [{ kind: 'pulse', at: [[-0.8, 1.16, -0.365]], size: 0.17 }] },
  rearAc: { shot: { az: 150, el: 34, dist: 3.4, at: [0.5, 0.85, 0] }, see: true, fx: [{ kind: 'flow', from: [0.18, 0.74, 0], to: [0.82, 1.0, 0] }] },
  tpms: { shot: { az: 100, el: 8, dist: 5.6, at: [0, 0.55, 0] }, fx: [{ kind: 'wheels' }] },
  rearCamera: { shot: { az: 28, el: 24, dist: 6.2, at: [1.9, 0.6, 0] }, fx: [{ kind: 'pulse', at: [[2.09, 1.075, 0]], size: 0.16 }, { kind: 'fan', at: [2.12, 0.5, 0], turn: 0, spread: 110, reach: 3.0 }] },
  blindSpot: { shot: { az: 62, el: 30, dist: 8.4, at: [0.9, 0.5, 0] }, fx: [{ kind: 'fan', at: [1.6, 0.55, 0.92], turn: -58, spread: 62, reach: 3.2 }, { kind: 'fan', at: [1.6, 0.55, -0.92], turn: 58, spread: 62, reach: 3.2 }] },
  blindView: { shot: { az: 58, el: 30, dist: 8.4, at: [0.3, 0.6, 0] }, fx: [{ kind: 'pulse', at: [[-0.6, 1.11, 0.98], [-0.6, 1.11, -0.98]], size: 0.17 }, { kind: 'fan', at: [-0.4, 0.55, 0.98], turn: -28, spread: 50, reach: 3.8 }, { kind: 'fan', at: [-0.4, 0.55, -0.98], turn: 28, spread: 50, reach: 3.8 }] },
  terrain: { shot: { az: 128, el: 14, dist: 6.4, at: [0, 0.55, 0] }, fx: [{ kind: 'wheels' }, { kind: 'pulse', at: WHEELS, size: 0.4 }] },
  passengerScreen: { shot: cabin([-0.62, 1.09, 0.33], 1.8), see: true, fx: [{ kind: 'pulse', at: [[-0.62, 1.09, 0.33]], size: 0.2 }] },
  frontSensors: { shot: { az: 156, el: 24, dist: 5.6, at: [-1.9, 0.5, 0] }, fx: [{ kind: 'fan', at: [-2.18, 0.5, 0.52], turn: 172, spread: 58, reach: 1.3 }, { kind: 'fan', at: [-2.2, 0.5, 0], turn: 180, spread: 58, reach: 1.3 }, { kind: 'fan', at: [-2.18, 0.5, -0.52], turn: 188, spread: 58, reach: 1.3 }] },
  adas: { shot: { az: 141, el: 28, dist: 8.2, at: [-1.9, 0.5, 0] }, fx: [{ kind: 'pulse', at: [[-0.52, 1.44, 0], [-2.16, 0.62, 0]], size: 0.18 }, { kind: 'fan', at: [-2.2, 0.45, 0], turn: 180, spread: 34, reach: 6.2 }] },
  cam360: { shot: { az: 130, el: 46, dist: 8.4, at: [0, 0.4, 0] }, fx: [{ kind: 'pulse', at: [[-2.14, 0.78, 0], [2.09, 1.075, 0], [-0.6, 1.11, 0.98], [-0.6, 1.11, -0.98]], size: 0.17 }, { kind: 'fan', at: [0, 0.06, 0], turn: 0, spread: 360, reach: 3.7 }] },
  cruise: { shot: cabin(WHEEL, 2.1), see: true, fx: [{ kind: 'glow', parts: ['steering'] }] },
  autoHold: { shot: { az: 58, el: 12, dist: 4.6, at: [1.2, 0.5, 0] }, fx: [{ kind: 'pulse', at: [WHEELS[1]], size: 0.45 }] },
  paddles: { shot: cabin(WHEEL, 1.7), see: true, fx: [{ kind: 'glow', parts: ['steering'] }, { kind: 'pulse', at: [[-0.56, 1.0, -0.26], [-0.56, 1.0, -0.47]], size: 0.09 }] },
  pushStart: { shot: cabin([-0.6, 0.98, -0.2], 1.8), see: true, fx: [{ kind: 'pulse', at: [[-0.6, 0.98, -0.17]], size: 0.11 }] },
  keyless: { shot: { az: 112, el: 10, dist: 4.4, at: [0, 0.9, 0.5] }, fx: [{ kind: 'waves', at: [[0, 0.945, 0.94]], size: 0.55 }, { kind: 'glow', parts: ['handles'] }] },
  driverDisplay: { shot: cabin(DIAL, 1.8), see: true, fx: [{ kind: 'pulse', at: [DIAL], size: 0.2 }] },
  touchscreen: { shot: cabin(DASH, 1.8), see: true, fx: [{ kind: 'pulse', at: [DASH], size: 0.2 }] },
  wirelessPhone: { shot: cabin(DASH, 2.0), see: true, fx: [{ kind: 'waves', at: [DASH], size: 0.42 }] },
  google: { shot: cabin(DASH, 1.8), see: true, fx: [{ kind: 'pulse', at: [DASH], size: 0.24 }, { kind: 'waves', at: [DASH], size: 0.3 }] },
  connected: { shot: { az: 48, el: 20, dist: 6, at: [1.2, 1.3, 0] }, fx: [{ kind: 'waves', at: [[1.45, 1.66, 0]], size: 0.9 }] },
  speakers: { shot: { az: 122, el: 24, dist: 4.8, at: [0.1, 0.9, 0] }, see: true, fx: [{ kind: 'waves', at: [[-0.72, 0.72, 0.72], [-0.72, 0.72, -0.72], [0.62, 0.72, 0.72], [0.62, 0.72, -0.72], [-0.78, 1.12, 0.58], [-0.78, 1.12, -0.58]], size: 0.26 }] },
  charger: { shot: { az: 1, el: 46, dist: 2.0, at: [-0.5, 0.8, 0] }, see: true, fx: [{ kind: 'waves', at: [[-0.56, 0.79, 0]], size: 0.24 }] },
  ac: { shot: cabin([-0.3, 1.0, 0], 2.8), see: true, fx: [{ kind: 'flow', from: [-0.62, 1.0, -0.4], to: [0.35, 1.02, -0.4] }, { kind: 'flow', from: [-0.62, 1.0, 0.4], to: [0.35, 1.02, 0.4] }] },
  sunroof: { shot: { az: 138, el: 40, dist: 5.4, at: [0.4, 1.3, 0] }, move: { roof: 1 }, fx: [{ kind: 'glow', parts: ['sunroof_front', 'sunroof_rear'] }] },
  ventSeats: { shot: { az: 128, el: 26, dist: 3.4, at: [0.1, 0.9, 0] }, see: true, fx: [{ kind: 'glow', parts: ['seats_front'] }, { kind: 'flow', from: [0.02, 0.62, -0.365], to: [0.02, 1.35, -0.365] }, { kind: 'flow', from: [0.02, 0.62, 0.365], to: [0.02, 1.35, 0.365] }] },
  powerSeats: { shot: { az: 122, el: 20, dist: 3.4, at: [0.1, 0.85, 0] }, see: true, fx: [{ kind: 'glow', parts: ['seats_front'] }, { kind: 'pulse', at: [[0, 0.6, -0.62], [0, 0.6, 0.62]], size: 0.13 }] },
  leatherette: { shot: { az: 126, el: 28, dist: 4.1, at: [0.4, 0.9, 0] }, see: true, fx: [{ kind: 'glow', parts: ['seats_front', 'seats_rear'] }] },
  ambient: { shot: cabin([-0.6, 0.95, 0], 2.5), see: true, fx: [{ kind: 'glow', parts: ['dash'] }] },
  acoustic: { shot: { az: 152, el: 22, dist: 4.8, at: [-0.5, 1.2, 0] }, fx: [{ kind: 'glow', parts: ['glass_front'] }] },
  tailgate: { shot: { az: 38, el: 14, dist: 6.4, at: [1.5, 1.05, 0] }, move: { gate: 1 }, fx: [{ kind: 'glow', parts: ['gate_paint'] }] },
  wheels: { shot: { az: 112, el: 6, dist: 4.3, at: [-1.1, 0.45, 0.6] }, fx: [{ kind: 'wheels' }] },
  headlamps: { shot: { az: 158, el: 8, dist: 4.6, at: [-2.0, 0.85, 0] }, move: { lamps: 3 }, fx: [{ kind: 'glow', parts: ['drl'] }] },
  fogLamps: { shot: { az: 152, el: 6, dist: 3.9, at: [-2.0, 0.55, 0.3] }, fx: [{ kind: 'pulse', at: [[-2.06, 0.445, 0.735], [-2.06, 0.445, -0.735]], size: 0.2 }] },
  mirrors: { shot: { az: 146, el: 14, dist: 4.5, at: [-0.6, 1.1, 0] }, move: { mirrors: 1 }, fx: [{ kind: 'glow', parts: ['mirror', 'mirror_l'] }] },
  wipers: { shot: { az: 154, el: 26, dist: 4.3, at: [-0.7, 1.25, 0] }, move: { wipers: 1 }, fx: [{ kind: 'glow', parts: ['wiper_a', 'wiper_b'] }] },
}

export const showOf = (look: Look, id: FeatureId | null): Show | undefined => (id ? look.shows[id] ?? SHOWS[id] : undefined)

const TAIL = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n'
const BILLBOARD = /* glsl */ `varying vec2 vP; uniform float uSize;
  void main() { vP = position.xy; vec4 c = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0); c.xy += position.xy * uSize; c.z += 0.12; gl_Position = projectionMatrix * c; }`

/** Everything lit up on one car. Clear it and fill it again when the focus changes. */
export class Effects {
  readonly group = new Group()
  private uniforms: Record<string, IUniform> = { uTime: { value: 0 }, uFade: { value: 0 }, uTint: { value: new Color(0xffc27a) } }
  private glows: Mesh[] = []
  private want = 0

  constructor(private car: Car) {
    car.body.add(this.group)
  }

  private mat(vertex: string, fragment: string, extra: Record<string, IUniform> = {}, over = true) {
    return new ShaderMaterial({
      uniforms: { ...this.uniforms, ...extra }, transparent: true, depthWrite: false, depthTest: !over, side: DoubleSide,
      blending: AdditiveBlending, vertexShader: vertex, fragmentShader: `uniform float uTime, uFade; uniform vec3 uTint;\n${fragment}`,
    })
  }

  private put(m: Object3D, at: P) {
    m.position.set(...at)
    m.renderOrder = 8
    this.group.add(m)
  }

  private add(e: Effect) {
    if (e.kind === 'pulse' || e.kind === 'waves') {
      const many = e.kind === 'waves'
      const m = this.mat(BILLBOARD, /* glsl */ `varying vec2 vP; void main() { float r = length(vP); if (r > 1.0) discard; float a;
        ${many ? 'float w = fract(r * 2.4 - uTime * 0.75); a = smoothstep(0.80, 0.93, w) * smoothstep(1.0, 0.95, w) * (1.0 - r) * 1.5 + smoothstep(0.10, 0.02, r);'
          : 'float t = fract(uTime * 0.55); a = smoothstep(0.17, 0.05, r) * 1.3 + smoothstep(0.05, 0.0, abs(r - 0.34)) * 0.8 + smoothstep(0.045, 0.0, abs(r - (0.34 + t * 0.6))) * (1.0 - t) * 0.7;'}
        gl_FragColor = vec4(uTint * a * uFade * 1.5, 1.0); ${TAIL} }`, { uSize: { value: e.size ?? 0.2 } })
      for (const at of e.at) this.put(new Mesh(new CircleGeometry(1, 40), m), at)
    } else if (e.kind === 'bubble') {
      const m = this.mat(/* glsl */ `varying vec3 vN, vV; uniform float uTime, uFade; void main() { vec3 p = position * (0.55 + 0.45 * uFade) * (1.0 + sin(uTime * 2.0 + position.y * 9.0) * 0.02); vec4 v = modelViewMatrix * vec4(p, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-v.xyz); gl_Position = projectionMatrix * v; }`,
        /* glsl */ `varying vec3 vN, vV; void main() { float f = pow(1.0 - abs(dot(vN, vV)), 2.0); gl_FragColor = vec4(uTint * (f * 0.95 + 0.10) * uFade, 1.0); ${TAIL} }`)
      for (const at of e.at) {
        const b = new Mesh(new SphereGeometry(e.size ?? 0.2, 28, 20), m)
        b.scale.set(0.75, 1, 1)
        this.put(b, at)
      }
    } else if (e.kind === 'fan') {
      const full = e.spread >= 360
      const start = full ? 0 : (-e.spread / 2) * (Math.PI / 180)
      const g = new RingGeometry(0.05, e.reach, 72, 1, start, e.spread * (Math.PI / 180))
      const m = this.mat('varying vec2 vP; void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
        /* glsl */ `varying vec2 vP; uniform float uReach, uHalf; void main() { float r = length(vP) / uReach; float w = fract(r * 4.5 - uTime * 0.6);
          float line = smoothstep(0.82, 0.94, w) * smoothstep(1.0, 0.96, w); float side = uHalf > 3.1 ? 0.0 : smoothstep(0.035, 0.0, uHalf - abs(atan(vP.y, vP.x)));
          float a = (0.13 + line * 0.85 + side * 0.6) * pow(1.0 - r, 0.8); gl_FragColor = vec4(uTint * a * uFade, 1.0); ${TAIL} }`,
        { uReach: { value: e.reach }, uHalf: { value: full ? 4 : (e.spread / 2) * (Math.PI / 180) } }, false)
      const f = new Mesh(g, m)
      f.rotation.set(-Math.PI / 2, 0, (e.turn * Math.PI) / 180)
      this.put(f, e.at)
    } else if (e.kind === 'flow') {
      const n = 90, seed = new Float32Array(n * 3)
      for (let i = 0; i < n * 3; i++) seed[i] = Math.random()
      const g = new BufferGeometry()
      g.setAttribute('position', new BufferAttribute(new Float32Array(n * 3), 3))
      g.setAttribute('seed', new BufferAttribute(seed, 3))
      const m = this.mat(/* glsl */ `attribute vec3 seed; uniform vec3 uFrom, uTo; uniform float uTime; varying float vA;
        void main() { float t = fract(seed.x + uTime * (0.35 + seed.y * 0.25)); vec3 d = uTo - uFrom; vec3 s = normalize(abs(d.y) > abs(d.x) ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0)); vec3 k = normalize(cross(d, s));
        vec3 p = uFrom + d * t + (s * (seed.y - 0.5) + k * (seed.z - 0.5)) * (0.10 + t * 0.24) + s * sin(t * 7.0 + seed.z * 9.0) * 0.03;
        vA = sin(t * 3.1416); vec4 v = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * v; gl_PointSize = 15.0 / -v.z * (1.0 + seed.z); }`,
        /* glsl */ `varying float vA; void main() { float a = smoothstep(0.5, 0.1, length(gl_PointCoord - 0.5)); gl_FragColor = vec4(uTint * a * vA * uFade * 1.3, 1.0); ${TAIL} }`,
        { uFrom: { value: new Vector3(...e.from) }, uTo: { value: new Vector3(...e.to) } })
      const p = new Points(g, m)
      p.frustumCulled = false
      this.put(p, [0, 0, 0])
    } else {
      const m = this.mat(/* glsl */ `varying vec3 vN, vV; varying float vY; void main() { vec4 v = modelViewMatrix * vec4(position, 1.0); v.z += 0.004; vN = normalize(normalMatrix * normal); vV = normalize(-v.xyz); vY = (modelMatrix * vec4(position, 1.0)).y; gl_Position = projectionMatrix * v; }`,
        /* glsl */ `varying vec3 vN, vV; varying float vY; void main() { float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 1.6); float s = smoothstep(0.75, 1.0, sin(vY * 7.0 - uTime * 2.6)); gl_FragColor = vec4(uTint * (0.10 + f * 0.62 + s * 0.26) * uFade * 0.75, 1.0); ${TAIL} }`, {}, false)
      const cover = (t: Object3D | undefined) => {
        if (!(t as Mesh)?.isMesh) return
        const c = new Mesh((t as Mesh).geometry, m)
        c.renderOrder = 7
        t!.add(c)
        this.glows.push(c)
      }
      if (e.kind === 'wheels') this.car.eachWheel((w) => w.traverse((o) => { if (/^(wheel|tyre)/.test(o.name) && o.visible) cover(o) }))
      else if (e.kind === 'glow') e.parts.forEach((p) => cover(this.car.node(p)))
    }
  }

  clear() {
    for (const o of [...this.group.children] as Mesh[]) {
      o.removeFromParent()
      o.geometry.dispose()
      ;(o.material as ShaderMaterial).dispose()
    }
    // these borrow the car's own geometry, so only the material goes
    for (const o of this.glows) {
      o.removeFromParent()
      ;(o.material as ShaderMaterial).dispose()
    }
    this.glows = []
    this.want = 0
    this.uniforms.uFade.value = 0
  }

  focus(id: FeatureId | null, tint: number) {
    this.clear()
    const show = showOf(this.car.look, id)
    const see = show?.see ?? false
    Object.assign(this.car.goal, { gate: 0, roof: 0, mirrors: 0, wipers: 0, lamps: 1 }, show?.move)
    if (!show) return see
    this.uniforms.uTint.value.set(tint).lerp(new Color(0xffd9a8), 0.35)
    show.fx.forEach((e) => this.add(e))
    this.want = 1
    return see
  }

  /** Small lights on several features at once */
  mark(ids: FeatureId[], tint: number) {
    this.clear()
    this.uniforms.uTint.value.set(tint).lerp(new Color(0xffe2bd), 0.3)
    const spots: P[] = []
    for (const id of ids) {
      if (id === 'wheels') { spots.push(WHEELS[0], WHEELS[1]); continue }
      const show = showOf(this.car.look, id)
      if (!show) continue
      const [e] = show.fx
      if ('at' in e && Array.isArray(e.at[0])) spots.push((e.at as P[])[0])
      else spots.push(show.shot.at)
    }
    if (spots.length) this.add({ kind: 'pulse', at: spots, size: 0.17 })
    this.want = 1
  }

  update(dt: number, time: number, instant: boolean) {
    this.uniforms.uTime.value = time
    const f = this.uniforms.uFade
    f.value = instant ? this.want : f.value + (this.want - f.value) * (1 - Math.exp(-dt * 4))
    return Math.abs(f.value - this.want) > 0.01
  }
}
