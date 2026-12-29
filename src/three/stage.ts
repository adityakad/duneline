import {
  ACESFilmicToneMapping, DirectionalLight, HalfFloatType, HemisphereLight, MathUtils, PerspectiveCamera, Plane,
  PMREMGenerator, Raycaster, Scene, SRGBColorSpace, Texture, TextureLoader, Vector2, Vector3, WebGLRenderer,
  WebGLRenderTarget, Mesh, SphereGeometry, ShaderMaterial, BackSide, type Object3D, type WebGLRenderer as R,
} from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js'
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js'
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js'
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import { carOf, type CarInfo, type FeatureId, type Variant } from '../data'
import { Car, GLOW, REFLECT } from './car'
import { SKY_GLSL } from './dune'
import { Effects, showOf, type Shot } from './fx'
import { lookOf, type Look } from './looks'
import { SUN, World } from './world'

const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches
const small = () => Math.min(innerWidth, innerHeight) < 700 || matchMedia('(pointer: coarse)').matches

interface Assets { car: Object3D; shadow: Texture }

/** One graphics context for the whole page. Each view is drawn in turn and copied to its own canvas. */
class Studio {
  readonly renderer: R
  readonly env: Texture
  /** This page's own car */
  readonly assets: Promise<Assets>
  /** Models that have arrived, and those on their way */
  readonly models = new Map<Look, Object3D>()
  private coming = new Map<Look, Promise<Object3D>>()
  private gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
  private views = new Set<View>()
  private last = 0
  private slow = 0
  private fast = 0
  dpr: number
  bloom: boolean

  constructor(look: Look, private root: string) {
    this.renderer = new WebGLRenderer({ antialias: true, powerPreference: 'high-performance', alpha: false })
    this.renderer.toneMapping = ACESFilmicToneMapping
    this.renderer.toneMappingExposure = 0.70
    this.renderer.outputColorSpace = SRGBColorSpace
    this.renderer.autoClear = true
    this.dpr = Math.min(devicePixelRatio || 1, small() ? 1.5 : 1.75)
    this.bloom = !small()
    this.env = this.dusk()
    this.assets = Promise.all([
      this.model(look),
      new TextureLoader().loadAsync(`${root}${look.folder}shadow.png`),
    ]).then(([car, shadow]) => ({ car, shadow }))
    requestAnimationFrame(this.tick)
    document.addEventListener('visibilitychange', () => { this.last = 0 })
  }

  /** A car's model, fetched once. A failed fetch is forgotten, so the next ask tries again. */
  model(look: Look) {
    let p = this.coming.get(look)
    if (!p) {
      p = this.gltf.loadAsync(`${this.root}${look.folder}${small() ? 'car-lite' : 'car'}.glb`).then((g) => { this.models.set(look, g.scene); return g.scene })
      p.catch(() => this.coming.delete(look))
      this.coming.set(look, p)
    }
    return p
  }

  /** What the car reflects: the same dusk, with a photographer's soft boxes hung round it. Their bright edges are what draws the shape of the body. */
  private dusk() {
    const scene = new Scene()
    scene.add(new Mesh(new SphereGeometry(10, 64, 48), new ShaderMaterial({
      side: BackSide, uniforms: { uSun: { value: SUN } },
      vertexShader: 'varying vec3 vD; void main() { vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: /* glsl */ `varying vec3 vD; ${SKY_GLSL}
        // a flat panel of light: c points at its middle, t runs along it, half its size is given in h
        float panel(vec3 d, vec3 c, vec3 t, vec2 h, float soft) {
          c = normalize(c); t = normalize(t - c * dot(t, c)); float k = dot(d, c); if (k < 0.05) return 0.0;
          vec2 p = abs(vec2(dot(d, t), dot(d, cross(c, t))) / k);
          return smoothstep(h.x + soft, h.x - soft, p.x) * smoothstep(h.y + soft, h.y - soft, p.y);
        }
        void main() { vec3 d = normalize(vD);
        vec3 c = d.y > 0.0 ? skyColor(d) * 1.35 + vec3(0.20, 0.09, 0.11) * exp(-d.y * 9.0) : mix(skyColor(vec3(d.x, 0.01, d.z)) * 0.16, vec3(0.020, 0.010, 0.022), min(-d.y * 4.0, 1.0));
        vec3 x = vec3(1.0, 0.0, 0.0), z = vec3(0.0, 0.0, 1.0);
        c += vec3(1.00, 0.82, 0.72) * 0.55 * panel(d, vec3(0.10, 1.0, 0.16), x, vec2(1.9, 0.20), 0.10);      // long strip overhead
        c += vec3(1.00, 0.80, 0.70) * 2.1 * panel(d, vec3(-0.10, 0.50, 1.0), x, vec2(1.7, 0.17), 0.10);     // near side
        c += vec3(1.00, 0.72, 0.66) * 0.42 * panel(d, vec3(-0.25, 0.22, 1.0), x, vec2(1.9, 0.34), 0.16);    // its spill, lower down
        c += vec3(0.95, 0.70, 0.82) * 2.0 * panel(d, vec3(0.0, 0.50, -1.0), x, vec2(1.7, 0.15), 0.10);      // far side
        c += vec3(0.95, 0.62, 0.70) * 0.42 * panel(d, vec3(0.0, 0.22, -1.0), x, vec2(1.9, 0.34), 0.16);
        c += vec3(1.00, 0.80, 0.70) * 0.6 * panel(d, vec3(-1.0, 0.55, 0.10), z, vec2(1.1, 0.16), 0.10);     // ahead
        c += vec3(1.00, 0.76, 0.72) * 0.7 * panel(d, vec3(1.0, 0.60, 0.05), z, vec2(1.0, 0.15), 0.10);      // behind
        gl_FragColor = vec4(c, 1.0); }`,
    })))
    const pm = new PMREMGenerator(this.renderer)
    const t = pm.fromScene(scene, 0, 0.1, 100, { size: small() ? 256 : 512 }).texture
    pm.dispose()
    return t
  }

  add(v: View) { this.views.add(v) }
  remove(v: View) { this.views.delete(v) }

  private tick = (ms: number) => {
    requestAnimationFrame(this.tick)
    if (document.hidden) return
    const raw = this.last ? (ms - this.last) / 1000 : 1 / 60
    this.last = ms
    const dt = Math.min(raw, 1 / 20)
    let drew = false
    for (const v of this.views) if (v.frame(dt, ms / 1000)) drew = true
    if (drew && !still()) this.pace(raw)
  }

  /** Trade sharpness for smoothness if this device is struggling */
  private pace(dt: number) {
    if (dt > 0.3) return
    if (dt > 1 / 38) { this.slow++; this.fast = 0 } else { this.fast++; if (this.fast > 90) this.slow = 0 }
    if (this.slow > 50) {
      this.slow = 0
      if (this.bloom && this.dpr <= 1.25) this.bloom = false
      else if (this.dpr > 0.85) this.dpr = Math.max(0.85, this.dpr - 0.25)
      this.views.forEach((v) => v.touch())
    }
  }

  draw(scene: Scene, camera: PerspectiveCamera, w: number, h: number, out: CanvasRenderingContext2D, composer: () => EffectComposer) {
    const r = this.renderer, c = r.domElement
    if (c.width < w || c.height < h) r.setSize(Math.max(c.width, w), Math.max(c.height, h), false)
    r.setViewport(0, 0, w, h)
    r.setScissor(0, 0, w, h)
    r.setScissorTest(true)
    if (this.bloom) composer().render(0)
    else { r.setRenderTarget(null); r.render(scene, camera) }
    r.setScissorTest(false)
    out.drawImage(c, 0, c.height - h, w, h, 0, 0, w, h)
  }
}

let studio: Studio | null | undefined
/** The page's own car is loaded first; others follow when a comparison needs them */
export function getStudio(car: CarInfo, root: string) {
  if (studio !== undefined) return studio
  try { studio = new Studio(lookOf(car.id), root) } catch { studio = null }
  if (import.meta.env.DEV) Object.assign(window, { studio })
  return studio
}

interface Shown { v: Variant; dual?: boolean; marks?: FeatureId[] }
const look = (s: Shown) => lookOf(carOf(s.v).id)

export type Mode = 'hero' | 'single' | 'line'

const LINE_AZ = 163
const HERO: Shot = { az: 150, el: 4.4, dist: 8.4, at: [0.1, 0.95, 0] }
const REST: Shot = { az: 143, el: 11, dist: 6.6, at: [0, 0.72, 0] }

/** One picture on the page: a world, one to three cars and a camera */
export class View {
  readonly scene = new Scene()
  readonly camera = new PerspectiveCamera(32, 1, 0.1, 420)
  private world!: World
  private cars: Car[] = []
  private fx: Effects[] = []
  private ctx: CanvasRenderingContext2D
  private composer: EffectComposer | null = null
  private bloom: UnrealBloomPass | null = null
  private w = 0
  private h = 0
  private seen = false
  private ready = false
  private dirty = 3
  private time = 0
  private shot: Shot
  private cur = { az: 0, el: 0, dist: 0, x: 0, y: 0, z: 0 }
  private drag: { x: number; y: number; az: number; el: number; id: number } | null = null
  private user = { az: 0, el: 0 }
  private see = false
  private focusId: FeatureId | null = null
  private ray = new Raycaster()
  private floor = new Plane(new Vector3(0, 1, 0), 0)
  private seenIO: IntersectionObserver
  private sizeIO: ResizeObserver
  private speed = 0
  private pointer = new Vector2()
  private off: (() => void)[] = []
  private list: Shown[] = []
  private gone = false

  constructor(private studio: Studio, private canvas: HTMLCanvasElement, private mode: Mode, private onReady?: () => void) {
    this.ctx = canvas.getContext('2d', { alpha: false })!
    this.shot = mode === 'hero' ? HERO : REST
    this.snapCamera()
    this.seenIO = new IntersectionObserver(([e]) => { this.seen = e.isIntersecting; this.touch() }, { rootMargin: '80px' })
    this.seenIO.observe(canvas)
    this.sizeIO = new ResizeObserver(() => this.touch())
    this.sizeIO.observe(canvas)
    this.listen()
    studio.assets.then((a) => this.begin(a), () => canvas.dispatchEvent(new CustomEvent('failed')))
    studio.add(this)
  }

  private begin({ shadow }: Assets) {
    if (this.world || this.gone) return
    this.world = new World({ drive: this.mode === 'hero', dust: this.mode === 'hero' ? (small() ? 1100 : 4200) : small() ? 260 : 800, shadow, cars: [new Vector3(0, 0, 1)] })
    this.scene.add(...this.world.scene.children)
    this.scene.environment = this.studio.env
    this.scene.environmentIntensity = REFLECT
    const sun = new DirectionalLight(0xff9a55, 0.6)
    sun.position.copy(SUN).multiplyScalar(20).setY(4.5)
    const key = new DirectionalLight(0xf2d6c2, 1.5)
    key.position.set(-7, 6, 9)
    this.scene.add(sun, key, new HemisphereLight(0x4a3f8a, 0x40160c, 0.55))
    if (this.mode === 'line') this.camera.fov = 26
    this.ready = true
    this.waiting.forEach((f) => f())
    this.waiting = []
    this.touch()
    this.onReady?.()
  }

  private waiting: (() => void)[] = []
  private when(f: () => void) { this.ready ? f() : this.waiting.push(f) }

  /** Show these variants, left to right */
  setCars(list: Shown[]) {
    this.list = list
    this.when(() => {
      const missing = [...new Set(list.map(look))].filter((l) => !this.studio.models.has(l))
      if (!missing.length) return this.place(list)
      // the cars already here stay until the new one arrives, unless the choice has changed again by then
      const current = () => !this.gone && this.list === list
      Promise.all(missing.map((l) => this.studio.model(l))).then(
        () => { if (current()) this.place(list) },
        () => { if (current()) this.canvas.dispatchEvent(new CustomEvent('failed')) },
      )
    })
  }

  private place(list: Shown[]) {
    this.onReady?.() // the picture is back, if an earlier model had failed to load
    const first = this.cars.length === 0
    while (this.cars.length > list.length) {
      this.discard(this.cars.length - 1)
      this.cars.pop()
      this.fx.pop()
    }
    list.forEach((s, i) => {
      const l = look(s)
      if (this.cars[i]?.look === l) return
      if (this.cars[i]) this.discard(i)
      const c = (this.cars[i] = new Car(this.studio.models.get(l)!, this.studio.env, l))
      this.fx[i] = new Effects(c)
      this.scene.add(c.root)
      if (!still()) c.arrive()
    })
    const gap = 3.1, turn = MathUtils.degToRad(LINE_AZ)
    list.forEach(({ v, dual, marks }, i) => {
      const c = this.cars[i]
      c.become(v, !!dual, still())
      if (this.mode === 'line') {
        const k = i - (list.length - 1) / 2
        // each car stands to the right of the last, as the camera sees it
        c.root.position.set(k * gap * Math.sin(turn), 0, k * gap * -Math.cos(turn))
        this.fx[i].mark(marks ?? [], GLOW[v.engine])
      }
    })
    this.world.setCars(this.cars.map((c) => new Vector3(c.root.position.x, c.root.position.z, 1)))
    if (this.mode === 'line') {
      this.shot = { az: LINE_AZ, el: 11, dist: 8, at: [0, 0.62, 0] }
      this.fitLine()
      if (first) this.snapCamera()
    }
    this.touch()
  }

  private discard(i: number) {
    this.fx[i].clear()
    this.cars[i].root.removeFromParent()
    this.cars[i].dispose()
  }

  private fitLine() {
    const n = Math.max(1, this.cars.length)
    const width = 3.5 + (n - 1) * 3.1
    const half = Math.tan(MathUtils.degToRad(this.camera.fov / 2)) * Math.max(this.camera.aspect, 0.2)
    this.shot = { ...this.shot, dist: Math.max(8.2, width / 2 / half + 2.0) }
  }

  /** Light up one feature and move the camera to it */
  focus(id: FeatureId | null) {
    this.when(() => {
      this.focusId = id
      const c = this.cars[0]
      if (!c) return
      const see = this.fx[0].focus(id, c.variant ? GLOW[c.variant.engine] : 0xffc27a)
      c.goal.see = this.see || see ? 1 : 0
      this.shot = showOf(c.look, id)?.shot ?? (this.mode === 'hero' ? HERO : REST)
      this.user = { az: 0, el: 0 }
      this.touch()
    })
  }

  seeThrough(on: boolean) {
    this.see = on
    this.when(() => {
      const c = this.cars[0]
      if (c) c.goal.see = on || showOf(c.look, this.focusId)?.see ? 1 : 0
      this.touch()
    })
  }

  /** Turn the camera round the car, in degrees */
  turn(az: number, el = 0) {
    this.user.az += az
    this.user.el = MathUtils.clamp(this.user.el + el, -14, 45)
    this.touch()
  }

  touch() { this.dirty = 4 }

  private listen() {
    const c = this.canvas
    const on = <K extends keyof HTMLElementEventMap>(t: HTMLElement | Window, k: K, f: (e: HTMLElementEventMap[K]) => void, o?: AddEventListenerOptions) => {
      t.addEventListener(k, f as EventListener, o)
      this.off.push(() => t.removeEventListener(k, f as EventListener, o))
    }
    const area: HTMLElement = this.mode === 'hero' ? (c.closest('section') as HTMLElement) ?? c : c
    on(area, 'pointermove', (e) => {
      const b = c.getBoundingClientRect()
      this.pointer.set(((e.clientX - b.left) / b.width) * 2 - 1, -((e.clientY - b.top) / b.height) * 2 + 1)
      if (this.drag && e.pointerId === this.drag.id) {
        this.user.az = this.drag.az + (e.clientX - this.drag.x) * 0.35
        if (e.pointerType === 'mouse') this.user.el = MathUtils.clamp(this.drag.el + (e.clientY - this.drag.y) * 0.18, -14, 45)
      }
      if (!this.ready || still()) { if (this.drag) this.touch(); return }
      this.ray.setFromCamera(this.pointer, this.camera)
      const hit = this.ray.ray.intersectPlane(this.floor, new Vector3())
      this.world.setPointer(hit && hit.length() < 45 ? hit : null)
    }, { passive: true })
    on(area, 'pointerleave', () => { this.world?.setPointer(null); this.pointer.set(0, 0) })
    if (this.mode === 'hero') return
    on(c, 'pointerdown', (e) => {
      this.drag = { x: e.clientX, y: e.clientY, az: this.user.az, el: this.user.el, id: e.pointerId }
      try { c.setPointerCapture(e.pointerId) } catch { /* already gone */ }
    })
    const end = () => { this.drag = null }
    on(c, 'pointerup', end)
    on(c, 'pointercancel', end)
  }

  private snapCamera() {
    const s = this.shot
    Object.assign(this.cur, { az: s.az, el: s.el, dist: s.dist, x: s.at[0], y: s.at[1], z: s.at[2] })
  }

  private moveCamera(dt: number, instant: boolean) {
    const s = this.shot, c = this.cur
    const k = instant ? 1 : 1 - Math.exp(-dt * (this.drag ? 14 : 3.4))
    const aspect = this.w / Math.max(this.h, 1)
    // narrow screens stand further back so the car still fits
    const back = this.mode === 'line' ? 1 : aspect < 1.25 ? Math.min(2.1, 1.25 / aspect) ** 0.85 : 1
    const drift = instant || this.mode === 'line' ? 0 : this.mode === 'hero' ? this.pointer.x * 5 + Math.sin(this.time * 0.11) * 4 : Math.sin(this.time * 0.22) * (this.focusId ? 3 : 9)
    const lift = instant ? 0 : this.mode === 'hero' ? this.pointer.y * -1.0 : 0
    const want = { az: s.az + this.user.az + drift, el: MathUtils.clamp(s.el + this.user.el + lift, 1.2, 68), dist: s.dist * back, x: s.at[0], y: s.at[1], z: s.at[2] }
    let gap = 0
    for (const key of Object.keys(c) as (keyof typeof c)[]) {
      const d = want[key] - c[key]
      gap = Math.max(gap, Math.abs(d))
      c[key] += d * k
    }
    const az = MathUtils.degToRad(c.az), el = MathUtils.degToRad(c.el)
    this.camera.position.set(c.x + c.dist * Math.cos(el) * Math.cos(az), Math.max(0.35, c.y + c.dist * Math.sin(el)), c.z + c.dist * Math.cos(el) * Math.sin(az))
    this.camera.lookAt(c.x, c.y, c.z)
    return gap > 0.01
  }

  private resize() {
    const w = Math.max(2, Math.round(this.canvas.clientWidth * this.studio.dpr)), h = Math.max(2, Math.round(this.canvas.clientHeight * this.studio.dpr))
    if (w === this.w && h === this.h) return
    this.w = w
    this.h = h
    this.canvas.width = w
    this.canvas.height = h
    this.camera.aspect = w / h
    this.camera.clearViewOffset()
    if (this.mode === 'hero') {
      // leave room for the headline: car to the right on wide screens, low down on tall ones
      if (w / h > 1.1) this.camera.setViewOffset(w, h, -w * 0.17, -h * 0.135, w, h)
      else this.camera.setViewOffset(w, h, 0, -h * 0.20, w, h)
    }
    this.camera.updateProjectionMatrix()
    if (this.mode === 'line') { this.fitLine(); this.snapCamera() }
    if (this.world) this.world.uniforms.uScale.value = h / 620
    this.composer?.setSize(w, h)
    this.bloom?.setSize(w / 2, h / 2)
    this.dirty = 4
  }

  private getComposer = () => {
    if (this.composer) return this.composer
    const r = this.studio.renderer
    const target = new WebGLRenderTarget(this.w, this.h, { type: HalfFloatType, samples: 4 })
    const c = new EffectComposer(r, target)
    c.setPixelRatio(1)
    c.setSize(this.w, this.h)
    c.addPass(new RenderPass(this.scene, this.camera))
    this.bloom = new UnrealBloomPass(new Vector2(this.w / 2, this.h / 2), 0.20, 0.5, 1.05)
    this.bloom.setSize(this.w / 2, this.h / 2)
    c.addPass(this.bloom)
    c.addPass(new OutputPass())
    return (this.composer = c)
  }

  /** Draws if there is anything to draw. Returns whether it did. */
  frame(dt: number, _now: number) {
    if (!this.seen || !this.ready || !this.cars.length) return false
    const instant = still()
    if (instant && this.dirty <= 0) return false
    this.resize()
    this.time += instant ? 0 : dt
    const hero = this.mode === 'hero'
    this.speed += ((hero && !instant ? 7.5 : 0) - this.speed) * (1 - Math.exp(-dt * 1.2))
    if (instant) this.world.update(0, 6, 0)
    else this.world.update(dt, this.time, this.speed)
    for (const [i, c] of this.cars.entries()) {
      if (hero) {
        c.spinWheels((this.speed * dt) / 0.35)
        c.ride((x) => this.world.heightAt(x), this.time)
      }
      c.update(dt, this.time, instant)
      this.fx[i].update(dt, instant ? 0.8 : this.time, instant)
    }
    this.moveCamera(dt, instant)
    this.studio.draw(this.scene, this.camera, this.w, this.h, this.ctx, this.getComposer)
    this.dirty--
    return true
  }

  dispose() {
    this.gone = true
    this.studio.remove(this)
    this.seenIO.disconnect()
    this.sizeIO.disconnect()
    this.off.forEach((f) => f())
    this.fx.forEach((f) => f.clear())
    this.cars.forEach((c) => c.dispose())
    this.composer?.dispose()
  }
}

