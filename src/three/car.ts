import {
  AdditiveBlending, CanvasTexture, Color, Group, Matrix4, Mesh, MeshBasicMaterial,
  MeshPhysicalMaterial, MeshStandardMaterial, Object3D, PlaneGeometry, ShaderMaterial, SRGBColorSpace, type IUniform,
  Vector3, type Material, type Texture, type WebGLProgramParametersWithUniforms,
} from 'three'
import { ENGINES, type Variant } from '../data'
import type { Look } from './looks'

/** The paint shows the engine, matching the bars. It isn't one of the maker's colours. */
export const PAINT: Record<string, number> = { p10: 0xb8720c, p13: 0xa80e16, hyb: 0x0b7f7b, k15: 0xa80e16, k15c: 0xb8720c, m15h: 0x0b7f7b, s15: 0xb8720c, s15t: 0xa80e16, s15d: 0x2c3fa3 }
export const GLOW: Record<string, number> = { p10: 0xffc05a, p13: 0xff6a6f, hyb: 0x5fe3da, k15: 0xff6a6f, k15c: 0xffc05a, m15h: 0x5fe3da, s15: 0xffc05a, s15t: 0xff6a6f, s15d: 0x8c9bff }

/** Parts redrawn as glowing contour lines in the see-through view */
const SHELL = new Set([
  'body_paint', 'bonnet', 'cowl', 'roof_paint', 'cladding', 'frame_black', 'glass_side', 'glass_front', 'bumper_frame', 'gate_paint', 'gate_rim',
  'gate_band', 'gate_glass', 'spoiler', 'rails', 'mirror', 'mirror_l', 'mirror_lower', 'mirror_lower_l', 'rear_frame',
  'sunroof_front', 'sunroof_rear', 'lower_grille', 'tail_housing', 'under_panel', 'upper_bar',
  'spoiler_under', 'vents',
])

const LININGS: [string, Color, Color][] = [
  ['seat', new Color(0x2b2933), new Color(0xa294a8)],
  ['dash', new Color(0x1d1b23), new Color(0x8b7f98)],
]
const SOLID = new Set(['seat', 'dash', 'drive', 'hybrid', 'gas', 'rubber', 'steel_black', 'alloy_dark', 'rim', 'disc'])

/** Parts that change with the variant, so they need a material to themselves */
const OWN: Record<string, string> = {
  roof_paint: 'roof', sunroof_front: 'sunglass', sunroof_rear: 'sunglass', spoiler: 'trim', mirror: 'mirrorcap', mirror_l: 'mirrorcap',
  bumper_frame: 'frames', rear_frame: 'frames', name_front: 'letters', name_rear: 'letters', wheel_alloy17: 'rim', wheel_plain18: 'rim', wheel_cover17: 'rim', handles: 'handles',
}

/** How strongly the dusk shows in the car's surfaces */
export const REFLECT = 1.25

const damp = (a: number, b: number, k: number, dt: number) => b + (a - b) * Math.exp(-k * dt)

export interface Moves {
  gate: number
  roof: number
  mirrors: number
  wipers: number
  lamps: number
  see: number
}

export class Car {
  readonly root = new Group()
  readonly body = new Group()
  variant: Variant | null = null
  private mats: Record<string, Material> = {}
  private nodes: Record<string, Object3D> = {}
  private wheels: Group[] = []
  private uScan: IUniform<number> = { value: 2.6 }
  private uInv: IUniform<Matrix4> = { value: new Matrix4() }
  private uGlow: IUniform<Color> = { value: new Color(0xffa45c) }
  private uTime: IUniform<number> = { value: 0 }
  private contour: ShaderMaterial
  private contours: Mesh[] = []
  private now: Moves = { gate: 0, roof: 0, mirrors: 0, wipers: 0, lamps: 1, see: 1 }
  /** Where each moving part should end up */
  goal: Moves = { gate: 0, roof: 0, mirrors: 0, wipers: 0, lamps: 1, see: 0 }
  private scan = 2.6
  private pending: { v: Variant; dual: boolean } | null = null
  private dual = false
  private plate = document.createElement('canvas')
  private plateMap: CanvasTexture
  private touch: Mesh
  private dial: Mesh
  private third: Mesh
  private paintNow = new Color()
  private wiperClock = 0
  private roofAt = new Vector3()
  screens: Record<'touch' | 'dial', Mesh>

  constructor(source: Object3D, private env: Texture, readonly look: Look) {
    this.contour = this.makeContour()
    this.plate.width = 512
    this.plate.height = 112
    this.plateMap = new CanvasTexture(this.plate)
    this.plateMap.colorSpace = SRGBColorSpace
    this.build(source)
    const screen = (w: number, h: number) => new Mesh(new PlaneGeometry(w, h), new MeshBasicMaterial({ color: 0x3a2a55 }))
    this.touch = screen(0.224, 0.126)
    this.touch.position.set(-0.635, 1.095, 0.03)
    this.dial = screen(0.226, 0.085)
    this.dial.position.set(-0.655, 1.085, -0.365)
    // the passenger's own screen, on the cars that have one
    this.third = screen(0.224, 0.126)
    this.third.position.set(-0.635, 1.095, 0.33)
    this.third.visible = false
    for (const s of [this.touch, this.dial, this.third]) {
      s.rotation.y = Math.PI / 2
      s.material = new ShaderMaterial({
        uniforms: { uGlow: this.uGlow, uTime: this.uTime, uAspect: { value: s === this.dial ? 2.6 : 1.78 } },
        vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
        fragmentShader: /* glsl */ `varying vec2 vUv; uniform vec3 uGlow; uniform float uTime, uAspect;
          void main() { vec2 p = (vUv - 0.5) * vec2(uAspect, 1.0); float y = p.y * 9.0 + sin(p.x * 5.0 + uTime * 0.6) * 0.8;
          float l = smoothstep(0.16, 0.0, abs(fract(y) - 0.5)); vec3 c = mix(vec3(0.05, 0.035, 0.11), uGlow, l * 0.8 * smoothstep(-0.5, 0.4, -p.y));
          gl_FragColor = vec4(c * 1.4, 1.0); }`,
      })
      this.body.add(s)
    }
    this.screens = { touch: this.touch, dial: this.dial }
    this.root.add(this.body)
  }

  private patch(m: Material) {
    m.onBeforeCompile = (s: WebGLProgramParametersWithUniforms) => {
      s.uniforms.uScan = this.uScan
      s.uniforms.uInv = this.uInv
      s.uniforms.uGlow = this.uGlow
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nuniform mat4 uInv; varying vec3 vCar;')
        .replace('#include <project_vertex>', '#include <project_vertex>\nvCar = (uInv * modelMatrix * vec4(transformed, 1.0)).xyz;')
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nuniform float uScan; uniform vec3 uGlow; varying vec3 vCar;')
        .replace('#include <clipping_planes_fragment>', 'if (vCar.x > uScan) discard;\n#include <clipping_planes_fragment>')
        // keep the sun's glint from flooding the picture, without bleaching its colour
        .replace('#include <opaque_fragment>', 'vec3 lit = outgoingLight - totalEmissiveRadiance; outgoingLight = lit * min(1.0, 1.25 / max(max(lit.r, max(lit.g, lit.b)), 1e-4)) + totalEmissiveRadiance;\n#include <opaque_fragment>')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += uGlow * exp(-(uScan - vCar.x) * 26.0) * 3.2;')
    }
    m.customProgramCacheKey = () => 'scan'
    return m
  }

  private makeContour() {
    return new ShaderMaterial({
      uniforms: { uScan: this.uScan, uInv: this.uInv, uGlow: this.uGlow, uTime: this.uTime },
      transparent: true, depthWrite: false, blending: AdditiveBlending,
      vertexShader: /* glsl */ `uniform mat4 uInv; varying float vFar; varying vec3 vCar, vN, vV;
        void main() { vec4 w = modelMatrix * vec4(position, 1.0); vCar = (uInv * w).xyz; vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz); vFar = distance(cameraPosition, w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: /* glsl */ `uniform float uScan, uTime; uniform vec3 uGlow; varying float vFar; varying vec3 vCar, vN, vV;
        void main() {
          if (vCar.x < uScan) discard;
          float v = vCar.y * 17.0 + sin(vCar.x * 2.2 + uTime * 0.5) * 0.30;
          float w = fwidth(v);
          float line = (1.0 - smoothstep(w * 0.55, w * 1.7, abs(fract(v) - 0.5))) * (1.0 - smoothstep(0.35, 0.95, w));
          float rim = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 2.6);
          float edge = exp(-(vCar.x - uScan) * 9.0);
          float a = line * 0.30 + rim * 0.10 + edge * 0.85 * (0.3 + line);
          a *= smoothstep(1.2, 3.4, vFar);
          vec3 c = mix(uGlow, vec3(1.0, 0.86, 0.66), line * 0.18);
          gl_FragColor = vec4(c * a, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    })
  }

  private material(name: string): Material {
    if (this.mats[name]) return this.mats[name]
    // what you look in at stays solid when the shell turns to lines
    const keep = (m: Material) => (SOLID.has(name) ? m : this.patch(m))
    const std = (color: number, metalness: number, roughness: number, more: object = {}) =>
      keep(new MeshStandardMaterial({ color, metalness, roughness, vertexColors: true, ...more }))
    const phys = (color: number, metalness: number, roughness: number, more: object = {}) =>
      this.patch(new MeshPhysicalMaterial({ color, metalness, roughness, vertexColors: true, clearcoat: 1, clearcoatRoughness: 0.05, ...more }))
    const lamp = (color: number, k: number) => std(0x111111, 0, 0.4, { emissive: color, emissiveIntensity: k })
    const make: Record<string, () => Material> = {
      paint: () => phys(PAINT.p13, 0.6, 0.34, { envMapIntensity: 0.75 }),
      roof: () => phys(PAINT.p13, 0.6, 0.34, { envMapIntensity: 0.75 }),
      mirrorcap: () => phys(PAINT.p13, 0.6, 0.34, { envMapIntensity: 0.75 }),
      trim: () => phys(PAINT.p13, 0.6, 0.34, { envMapIntensity: 0.75 }),
      handles: () => phys(PAINT.p13, 0.6, 0.34, { envMapIntensity: 0.75 }),
      rail: () => std(0xb4b6bc, 0.85, 0.34),
      frames: () => std(0xb4b6bc, 0.85, 0.34),
      plastic: () => std(0x1a1a1d, 0, 0.66),
      gloss: () => phys(0x060608, 0, 0.16, { envMapIntensity: 0.5 }),
      letters: () => std(0xe4e2e4, 0.5, 0.35, { emissive: 0xffe9d2, emissiveIntensity: 0.16 }),
      silver: () => std(0xb4b6bc, 0.85, 0.34),
      glass: () => phys(0x0b0c12, 0, 0.04, { transparent: true, opacity: 0.55, envMapIntensity: 0.9 }),
      lens: () => phys(0xdfe8f5, 0, 0.03, { transparent: true, opacity: 0.09, envMapIntensity: 0.8, depthWrite: false }),
      sunglass: () => phys(0x05060a, 0, 0.05, { envMapIntensity: 0.8 }),
      lamp: () => lamp(0xfff0d8, 5),
      cells: () => std(0xc9ced6, 0.8, 0.2, { emissive: 0xffe9c8, emissiveIntensity: 0.7 }),
      fog: () => std(0xd8c7a6, 0.3, 0.25, { emissive: 0xffc877, emissiveIntensity: 2.2 }),
      red: () => lamp(0xff1a12, 3.2),
      white: () => lamp(0xdfe6f2, 0.6),
      plate: () => std(0xd9d6cc, 0, 0.6),
      rubber: () => std(0x121213, 0, 0.82),
      steel_black: () => std(0x17171a, 0.35, 0.42),
      rim: () => std(0xb9bcc4, 0.95, 0.26),
      alloy: () => std(0xb9bcc4, 0.95, 0.26),
      alloy_dark: () => std(0x4a484e, 0.95, 0.24),
      disc: () => std(0x84868c, 0.95, 0.35),
      lining: () => std(0x141318, 0, 0.92),
      seat: () => std(0x3b3546, 0, 0.72, { emissive: 0x3a2452, emissiveIntensity: 0 }),
      dash: () => std(0x1d1b23, 0, 0.6, { emissive: 0x3a2452, emissiveIntensity: 0 }),
      drive: () => std(0x9a9ca6, 0.75, 0.38, { emissive: 0xff8b3d, emissiveIntensity: 0 }),
      hybrid: () => std(0x1c9c95, 0.3, 0.4, { emissive: 0x2ff0e0, emissiveIntensity: 0 }),
      gas: () => std(0xb9801c, 0.3, 0.4, { emissive: 0xffb03a, emissiveIntensity: 0 }),
      seam: () => std(0x020203, 0, 0.9),
    }
    const m = (make[name] ?? make.plastic)() as MeshStandardMaterial
    // a material's own reflection strength only counts when it carries the reflections itself
    m.envMap = this.env
    m.envMapIntensity *= REFLECT
    return (this.mats[name] = m)
  }

  private build(source: Object3D) {
    const copy = source.clone(true)
    const parts: Record<string, Mesh> = {}
    copy.traverse((o) => {
      if (o.name) this.nodes[o.name] = o
      const m = o as Mesh
      if (!m.isMesh) return
      parts[m.name] = m
      const mat = (m.material as Material).name
      m.material = this.material(this.look.own?.[m.name] ?? OWN[m.name] ?? mat)
    })
    // the left mirror's pivot shares its name with the mirror cap, so the file numbers it
    this.nodes.mirror_left = parts.mirror_l.parent!
    for (const name of Object.keys(parts)) {
      if (!SHELL.has(name)) continue
      const c = new Mesh(parts[name].geometry, this.contour)
      c.renderOrder = 3
      parts[name].add(c)
      this.contours.push(c)
    }
    this.roofAt.copy(parts.sunroof_front.position)
    if (parts.glass_side) for (const g of ['glass_side', 'glass_front', 'gate_glass', 'lamp_cover']) if (parts[g]) parts[g].renderOrder = 2

    // Wheels: one of each kind in the file, four on the car
    const { front: ahead, rear: behind, track, hub, plates } = this.look
    const kinds = [...this.look.wheels, 'brake', 'caliper']
    for (const k of kinds) parts[k]?.removeFromParent()
    for (const x of [ahead, behind]) for (const side of [1, -1]) {
      const corner = new Group(), spin = new Group()
      corner.position.set(x, hub, track * side)
      // the file's wheel faces -z; turn it round for the other side
      corner.rotation.y = side > 0 ? Math.PI : 0
      for (const k of kinds) {
        const m = new Mesh(parts[k].geometry, parts[k].material)
        m.name = k
        m.quaternion.copy(parts[k].quaternion)
        m.scale.copy(parts[k].scale)
        m.position.copy(parts[k].position)
        ;(k === 'caliper' ? corner : spin).add(m)
      }
      spin.name = 'spin'
      corner.add(spin)
      corner.userData.side = side
      this.wheels.push(corner)
      this.root.add(corner)
    }

    // The plates name the variant
    const plateMat = new MeshStandardMaterial({ map: this.plateMap, roughness: 0.6, emissive: 0xffffff, emissiveMap: this.plateMap, emissiveIntensity: 0.16 })
    this.patch(plateMat)
    const front = new Mesh(new PlaneGeometry(0.486, 0.106), plateMat)
    front.position.set(...plates.front, 0)
    front.rotation.y = -Math.PI / 2
    this.body.add(front)
    const gate = this.nodes.tailgate
    const back = new Mesh(front.geometry, plateMat)
    const on = plates.onBumper ? this.body : gate
    back.position.set(plates.rear[0] - on.position.x, plates.rear[1] - on.position.y, 0)
    back.rotation.set(0, Math.PI / 2, 0)
    back.rotation.order = 'YXZ'
    back.rotation.x = plates.rear[2]
    on.add(back)
    this.body.add(copy)
  }

  /** Dress the car as a variant straight away */
  wear(v: Variant, dual = false) {
    this.variant = v
    this.dual = dual
    const f = v.features
    const show = (n: string, on: boolean) => { if (this.nodes[n]) this.nodes[n].visible = on }
    const dress = this.look.dress(v)
    for (const [part, on] of Object.entries(dress.parts)) show(part, on)
    for (const w of this.wheels) w.traverse((o) => { if (/^(tyre|wheel)/.test(o.name)) o.visible = dress.wheels.includes(o.name) })

    this.paintNow.set(PAINT[v.engine])
    this.uGlow.value.set(GLOW[v.engine])
    const paint = this.mats.paint as MeshPhysicalMaterial
    paint.color.copy(this.paintNow)
    const dark = new Color(0x08080a)
    const set = (n: string, c: Color, metal: number) => {
      const m = this.mats[n] as MeshPhysicalMaterial | undefined
      if (!m) return // not every car has every painted part
      m.color.copy(c)
      m.metalness = metal
    }
    const finish = (n: string, as: 'paint' | 'roof' | 'black') => {
      const black = as === 'black' || (as === 'roof' && dual)
      set(n, black ? dark : this.paintNow, black ? 0 : 0.6)
    }
    finish('roof', 'roof')
    finish('mirrorcap', dress.mirrors)
    finish('trim', dress.trim)
    finish('handles', dress.handles)
    const frames = this.material('frames') as MeshStandardMaterial, bare = dress.frames === 'black'
    frames.color.set({ silver: 0xb4b6bc, grey: 0x5c5e64, black: 0x1a1a1d }[dress.frames])
    frames.metalness = bare ? 0 : 0.85
    frames.roughness = bare ? 0.66 : 0.34
    const sun = this.mats.sunglass as MeshPhysicalMaterial
    sun.color.copy(f.sunroof ? new Color(0x05060a) : dual ? dark : this.paintNow)
    sun.metalness = f.sunroof ? 0 : 0.6
    this.touch.visible = !!f.touchscreen
    this.third.visible = !!f.passengerScreen
    this.dial.scale.set(f.driverDisplay === '10.25-inch' ? 1 : 0.69, 1, 1)
    this.drawPlate(v)
  }

  private drawPlate(v: Variant) {
    const g = this.plate.getContext('2d')!
    g.fillStyle = '#e9e4d6'
    g.fillRect(0, 0, 512, 112)
    g.fillStyle = '#15122b'
    g.textAlign = 'center'
    g.textBaseline = 'middle'
    const text = this.look.plate(v)
    let size = 64
    do { g.font = `700 ${size}px "Instrument Sans Variable", sans-serif`; size -= 2 } while (g.measureText(text).width > 470)
    g.fillText(text, 256, 60)
    this.plateMap.needsUpdate = true
  }

  /** Change variant by dissolving into contour lines and back */
  become(v: Variant, dual: boolean, instant: boolean) {
    if (this.variant?.id === v.id && this.dual === dual && !this.pending) return
    if (instant || !this.variant) {
      this.wear(v, dual)
      this.pending = null
      return
    }
    this.pending = { v, dual }
  }

  /** Start as pure lines, then fill in */
  arrive() {
    this.scan = -2.6
  }

  get inside() {
    return this.now.see
  }

  spinWheels(turn: number) {
    for (const w of this.wheels) {
      const spin = w.getObjectByName('spin')!
      spin.rotation.z += turn * (w.userData.side > 0 ? -1 : 1)
    }
  }

  /** Lift each wheel to the ground under it, and tilt the body to match */
  ride(heightAt: (x: number) => number, sway: number) {
    const { front, rear, hub } = this.look
    const f = heightAt(front), r = heightAt(rear)
    for (const w of this.wheels) w.position.y = hub + (w.position.x < 0 ? f : r)
    this.body.position.y = (f + r) / 2 + Math.sin(sway * 5.1) * 0.004
    this.body.rotation.z = Math.atan2(r - f, rear - front) * 0.9
    this.body.rotation.x = Math.sin(sway * 1.7) * 0.006
  }

  /** Moves every part towards its goal. Returns true while something is still changing. */
  update(dt: number, time: number, instant: boolean) {
    const target = this.pending ? -2.6 : this.goal.see ? -2.6 : 2.6
    if (instant) {
      if (this.pending) this.wear(this.pending.v, this.pending.dual)
      this.pending = null
      this.scan = this.goal.see ? -2.6 : 2.6
    } else {
      const speed = this.pending ? 9.5 : 5.2
      const step = speed * dt
      this.scan += Math.max(-step, Math.min(step, target - this.scan))
      if (this.pending && this.scan <= -2.58) {
        this.wear(this.pending.v, this.pending.dual)
        this.pending = null
      }
    }
    this.uScan.value = this.scan
    this.uTime.value = time
    let moving = Math.abs(target - this.scan) > 0.01
    for (const k of Object.keys(this.now) as (keyof Moves)[]) {
      const v = instant ? this.goal[k] : damp(this.now[k], this.goal[k], k === 'gate' || k === 'roof' ? 2.6 : 5, dt)
      if (Math.abs(v - this.goal[k]) > 0.002) moving = true
      this.now[k] = v
    }
    const n = this.nodes
    if (n.tailgate) n.tailgate.rotation.z = this.now.gate * 1.25
    if (n.sunroof_front) {
      const t = this.now.roof
      n.sunroof_front.position.copy(this.roofAt)
      n.sunroof_front.position.x += t * 0.50
      n.sunroof_front.position.y += Math.min(t * 5, 1) * 0.026 + t * 0.014
    }
    if (n.mirror_r) n.mirror_r.rotation.y = this.now.mirrors * 1.05
    if (n.mirror_left) n.mirror_left.rotation.y = -this.now.mirrors * 1.05
    if (this.goal.wipers || this.wiperClock > 0) {
      this.wiperClock = instant ? 0 : (this.wiperClock + dt * 2.6) % (Math.PI * 2)
      if (!this.goal.wipers && this.wiperClock < 0.08) this.wiperClock = 0
      const a = (1 - Math.cos(this.wiperClock)) * 0.5
      for (const k of ['wiper_a_pivot', 'wiper_b_pivot']) if (n[k]) n[k].rotation.set(0, 0, 0)
      for (const k of ['wiper_a_pivot', 'wiper_b_pivot']) if (n[k]) n[k].rotateOnAxis(WINDSCREEN_NORMAL, a * 1.35)
    }
    const lamp = this.mats.lamp as MeshStandardMaterial
    lamp.emissiveIntensity = 2.5 + this.now.lamps * 3.5
    const open = Math.max(0, Math.min(1, (2.2 - this.scan) / 3))
    for (const [name, dark, light] of LININGS) {
      const m = this.mats[name] as MeshStandardMaterial
      m.color.lerpColors(dark, light, open)
      m.emissiveIntensity = open * 0.22
    }
    ;(this.mats.drive as MeshStandardMaterial).emissiveIntensity = open * 0.28
    if (this.mats.gas) (this.mats.gas as MeshStandardMaterial).emissiveIntensity = open * 0.5
    if (this.mats.hybrid) (this.mats.hybrid as MeshStandardMaterial).emissiveIntensity = open * 0.75
    for (const c of this.contours) c.visible = this.scan < 2.55
    this.root.updateMatrixWorld()
    this.uInv.value.copy(this.root.matrixWorld).invert()
    return moving
  }

  node(name: string) {
    return this.nodes[name]
  }

  eachWheel(fn: (corner: Group) => void) {
    this.wheels.forEach(fn)
  }

  get engineName() {
    return this.variant ? ENGINES[this.variant.engine].name : ''
  }

  dispose() {
    Object.values(this.mats).forEach((m) => m.dispose())
    this.contour.dispose()
    this.plateMap.dispose()
  }
}

const WINDSCREEN_NORMAL = new Vector3(-0.53, 0.85, 0).normalize()

