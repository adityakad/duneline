import {
  AdditiveBlending, CanvasTexture, Color, Group, Matrix4, Mesh, MeshBasicMaterial,
  MeshPhysicalMaterial, MeshStandardMaterial, Object3D, BoxGeometry, PlaneGeometry, RepeatWrapping, ShaderMaterial, SRGBColorSpace, type IUniform,
  Vector3, type Material, type Texture, type WebGLProgramParametersWithUniforms,
} from 'three'
import { ENGINES, type Variant } from '../data'
import type { Finish, Look } from './looks'

/** The paint shows the engine, matching the bars. It isn't one of the maker's colours. */
export const PAINT: Record<string, number> = { p10: 0xb8720c, p13: 0xa80e16, hyb: 0x0b7f7b, k15: 0xa80e16, k15c: 0xb8720c, m15h: 0x0b7f7b, s15: 0xb8720c, s15t: 0xa80e16, s15d: 0x2c3fa3, c15: 0xb8720c, c15t: 0xa80e16, c15d: 0x2c3fa3 }
export const GLOW: Record<string, number> = { p10: 0xffc05a, p13: 0xff6a6f, hyb: 0x5fe3da, k15: 0xff6a6f, k15c: 0xffc05a, m15h: 0x5fe3da, s15: 0xffc05a, s15t: 0xff6a6f, s15d: 0x8c9bff, c15: 0xffc05a, c15t: 0xff6a6f, c15d: 0x8c9bff }

/** Parts redrawn as glowing contour lines in the see-through view */
const SHELL = new Set([
  'body_paint', 'door_front', 'door_rear', 'fuel_flap', 'bonnet', 'cowl', 'roof_paint', 'cladding', 'frame_black', 'glass_side', 'glass_front', 'bumper_frame', 'gate_paint', 'gate_rim',
  'gate_band', 'gate_glass', 'spoiler', 'rails', 'mirror', 'mirror_l', 'mirror_lower', 'mirror_lower_l', 'rear_frame',
  'sunroof_front', 'sunroof_rear', 'lower_grille', 'tail_housing', 'under_panel', 'upper_bar',
  'spoiler_under', 'vents', 'fins', 'under_spoiler', 'mudflaps',
])

const LININGS: [string, Color, Color][] = [
  ['seat', new Color(0x2b2933), new Color(0xa294a8)],
  ['seat_mid', new Color(0x1b1922), new Color(0x5e5368)],
  ['dash', new Color(0x1d1b23), new Color(0x6d6279)],
]
const SOLID = new Set(['seat', 'seat_mid', 'accent', 'dash', 'drive', 'hybrid', 'gas', 'rubber', 'steel_black', 'alloy_dark', 'rim', 'machined', 'disc'])

/** Parts that change with the variant, so they need a material to themselves */
const OWN: Record<string, string> = {
  well_liner: 'well', roof_paint: 'roof', sunroof_front: 'sunglass', sunroof_rear: 'sunglass', spoiler: 'trim', mirror: 'mirrorcap', mirror_l: 'mirrorcap',
  bumper_frame: 'frames', rear_frame: 'frames', name_front: 'letters', name_rear: 'letters', wheel_alloy17: 'rim', wheel_cover17: 'rim', handles: 'handles',
}

/** How strongly the dusk shows in the car's surfaces */
export const REFLECT = 1.25

/** How metallic the paint is under its clear coat */
const METAL = 0.82

type Surface = 'plain' | 'paint' | 'gloss' | 'moulded' | 'leather' | 'cloth' | 'optic' | 'rubber' | 'turned'

/** Fine grain that no mesh could carry: it only shows from close up, and fades out before it can shimmer */
const GRAIN = /* glsl */ `
float gHash(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
float gNoise(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(gHash(i), gHash(i + vec3(1, 0, 0)), f.x), mix(gHash(i + vec3(0, 1, 0)), gHash(i + vec3(1, 1, 0)), f.x), f.y),
    mix(mix(gHash(i + vec3(0, 0, 1)), gHash(i + vec3(1, 0, 1)), f.x), mix(gHash(i + vec3(0, 1, 1)), gHash(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
vec3 gBump(vec3 n, vec3 at, float scale, float depth) {
  vec3 p = at * scale; float w = length(fwidth(p)); float k = 1.0 - smoothstep(0.35, 1.1, w); if (k <= 0.0) return n;
  float h = gNoise(p); vec3 g = vec3(gNoise(p + vec3(0.35, 0, 0)), gNoise(p + vec3(0, 0.35, 0)), gNoise(p + vec3(0, 0, 0.35))) - h;
  return normalize(n - g * depth * k); }`
const SURFACES: Record<Surface, string> = {
  plain: '', gloss: '',
  // metal flakes glint, and the colour deepens where the panel turns away
  paint: `{ vec3 fp = floor(vCar * 1100.0); float fk = 1.0 - smoothstep(0.4, 1.4, length(fwidth(vCar * 1100.0)));
    normal = normalize(normal + (vec3(gHash(fp), gHash(fp + 7.0), gHash(fp + 13.0)) - 0.5) * 0.10 * fk);
    diffuseColor.rgb *= mix(0.50, 1.12, pow(abs(dot(nonPerturbedNormal, normalize(vViewPosition))), 0.7)); }`,
  moulded: 'normal = gBump(normal, vCar, 900.0, 0.42);',
  leather: 'normal = gBump(normal, vCar, 520.0, 0.38);',
  cloth: `{ vec3 cp = vCar * 420.0; float ck = 1.0 - smoothstep(0.5, 1.6, length(fwidth(cp)));
    diffuseColor.rgb *= 1.0 - 0.55 * ck * smoothstep(0.42, 0.20, length(vec2(fract(cp.z + floor(cp.x) * 0.5), fract(cp.x)) - 0.5)); }`,
  // lamps are made of small cut lenses, bright in the middle of each
  optic: `{ vec2 op = vec2(vCar.z - vCar.x * 0.6, vCar.y) * 95.0; vec2 oq = fract(op) - 0.5; float ok = 1.0 - smoothstep(0.3, 1.0, length(fwidth(op)));
    normal = normalize(normal + vec3(oq.x, oq.y, 0.0) * 0.55 * ok); totalEmissiveRadiance *= mix(1.0, 1.22 - 1.7 * dot(oq, oq), ok); }`,
  // raised lettering and fine rings on the outer wall
  rubber: `{ float r = length(vOwn.xy), a = atan(vOwn.y, -vOwn.x);
    vec2 uv = vec2(-a / 6.28318, (r - 0.2875) / 0.0165);
    float wall = smoothstep(0.093, 0.099, abs(vOwn.z)) * step(vOwn.z, 0.0);
    float ink = uv.y > 0.0 && uv.y < 1.0 ? texture2D(uWord, uv).r : 0.0;
    float ringK = 1.0 - smoothstep(0.0008, 0.003, fwidth(r));
    float rings = smoothstep(0.5, 0.9, sin(r * 2100.0)) * (smoothstep(0.004, 0.0, abs(r - 0.274)) + smoothstep(0.004, 0.0, abs(r - 0.316)));
    normal = gBump(normal, vOwn, 700.0, 0.25);
    diffuseColor.rgb += (ink * 0.055 + rings * ringK * 0.02) * wall; roughnessFactor -= ink * wall * 0.28; }`,
  // brake discs are turned on a lathe
  turned: 'normal = normalize(normal + normalize(vOwn) * sin(length(vOwn.xy) * 2600.0) * 0.10);',
}

const damp = (a: number, b: number, k: number, dt: number) => b + (a - b) * Math.exp(-k * dt)

export interface Moves {
  gate: number
  roof: number
  mirrors: number
  wipers: number
  lamps: number
  see: number
}

/** The lettering on the tyres: this site's name, not a tyre maker's */
let word: CanvasTexture | undefined
function sidewall() {
  if (word) return word
  const c = document.createElement('canvas')
  c.width = 2048
  c.height = 32
  const g = c.getContext('2d')!
  g.fillStyle = '#000'
  g.fillRect(0, 0, 2048, 32)
  g.fillStyle = '#fff'
  g.font = '700 32px "Anybody Variable", "Instrument Sans Variable", sans-serif'
  g.textBaseline = 'middle'
  g.textAlign = 'center'
  g.letterSpacing = '5px'
  for (const x of [512, 1536]) g.fillText('DUNELINE', x, 18)
  word = new CanvasTexture(c)
  word.wrapS = RepeatWrapping
  word.anisotropy = 8
  return word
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
  private uWord: IUniform<Texture> = { value: sidewall() }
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
      // each screen sits in a thin black frame
      const frame = new Mesh(new BoxGeometry(...(s === this.dial ? [0.240, 0.099, 0.012] as const : [0.238, 0.140, 0.012] as const)), new MeshStandardMaterial({ color: 0x08080a, roughness: 0.25 }))
      frame.position.z = -0.0075
      s.add(frame)
      this.body.add(s)
    }
    this.screens = { touch: this.touch, dial: this.dial }
    this.root.add(this.body)
  }

  /** Adds the sweep that dissolves the car, and the fine grain each surface has up close */
  private patch(m: Material, surface: Surface = 'plain', sweep = true) {
    m.onBeforeCompile = (s: WebGLProgramParametersWithUniforms) => {
      s.uniforms.uScan = this.uScan
      s.uniforms.uInv = this.uInv
      s.uniforms.uGlow = this.uGlow
      s.uniforms.uWord = this.uWord
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nuniform mat4 uInv; varying vec3 vCar, vOwn;')
        .replace('#include <project_vertex>', '#include <project_vertex>\nvCar = (uInv * modelMatrix * vec4(transformed, 1.0)).xyz; vOwn = transformed * length(modelMatrix[0].xyz);')
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', `#include <common>\nuniform float uScan; uniform vec3 uGlow; uniform sampler2D uWord; varying vec3 vCar, vOwn;\n${GRAIN}`)
        // keep the sun's glint from flooding the picture, without bleaching its colour
        .replace('#include <opaque_fragment>', 'vec3 lit = outgoingLight - totalEmissiveRadiance; float top = max(max(lit.r, max(lit.g, lit.b)), 1e-4); outgoingLight = lit * (min(top, 1.0) + max(top - 1.0, 0.0) / (1.0 + max(top - 1.0, 0.0) * 0.8)) / top + totalEmissiveRadiance;\n#include <opaque_fragment>')
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${SURFACES[surface]}`)
      if (surface === 'paint') s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoatF0 = vec3(0.055);')
      if (!sweep) return
      s.fragmentShader = s.fragmentShader
        .replace('#include <clipping_planes_fragment>', 'if (vCar.x > uScan) discard;\n#include <clipping_planes_fragment>')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += uGlow * exp(-(uScan - vCar.x) * 26.0) * 3.2;')
    }
    m.customProgramCacheKey = () => `${surface}${sweep}`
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
    const std = (color: number, metalness: number, roughness: number, more: object = {}, surface: Surface = 'plain') =>
      this.patch(new MeshStandardMaterial({ color, metalness, roughness, vertexColors: true, ...more }), surface, !SOLID.has(name))
    const phys = (color: number, metalness: number, roughness: number, more: object = {}, surface: Surface = 'gloss') =>
      this.patch(new MeshPhysicalMaterial({ color, metalness, roughness, vertexColors: true, clearcoat: 1, clearcoatRoughness: 0.03, ...more }), surface)
    const lamp = (color: number, k: number) => std(0x111111, 0, 0.3, { emissive: color, emissiveIntensity: k }, 'optic')
    const coat = () => phys(PAINT.p13, METAL, 0.27, {}, 'paint')
    const satin = () => std(0x9b9ea5, 0.85, 0.36)
    const make: Record<string, () => Material> = {
      paint: coat, roof: coat, mirrorcap: coat, trim: coat, handles: coat,
      rail: satin, frames: satin, silver: satin,
      grille: () => std(0x8a8d94, 0.9, 0.24),
      plastic: () => std(0x2b2b2e, 0, 0.56, {}, 'moulded'),
      gloss: () => phys(0x060608, 0, 0.16, { envMapIntensity: 0.8 }),
      letters: () => std(0xe4e2e4, 0.6, 0.28, { emissive: 0xffe9d2, emissiveIntensity: 0.10 }),
      glass: () => phys(0x07080c, 0, 0.03, { transparent: true, opacity: 0.62, envMapIntensity: 0.8 }),
      lens: () => phys(0xdfe8f5, 0, 0.03, { transparent: true, opacity: 0.09, envMapIntensity: 0.9, depthWrite: false }),
      sunglass: () => phys(0x05060a, 0, 0.05),
      lamp: () => lamp(0xfff0d8, 5),
      cells: () => std(0xc9ced6, 0.9, 0.12, { emissive: 0xffe9c8, emissiveIntensity: 0.35 }, 'optic'),
      fog: () => std(0xd8c7a6, 0.3, 0.2, { emissive: 0xffc877, emissiveIntensity: 1.3 }, 'optic'),
      red: () => lamp(0xff1a12, 2.4),
      white: () => lamp(0xdfe6f2, 0.6),
      plate: () => std(0xd9d6cc, 0, 0.6),
      rubber: () => std(0x161617, 0, 0.74, {}, 'rubber'),
      steel_black: () => std(0x1d1d20, 0.5, 0.34),
      rim: () => std(0xcfd2d8, 1, 0.20),
      machined: () => std(0xdcdee3, 0.6, 0.30),
      alloy: () => std(0xcfd2d8, 1, 0.20),
      alloy_dark: () => std(0x5b5a60, 1, 0.24),
      disc: () => std(0x9a9ca2, 1, 0.30, {}, 'turned'),
      lining: () => std(0x141318, 0, 0.92),
      seat: () => std(0x3b3546, 0, 0.62, { emissive: 0x3a2452, emissiveIntensity: 0 }, 'leather'),
      seat_mid: () => std(0x1b1922, 0, 0.8, { emissive: 0x3a2452, emissiveIntensity: 0 }, 'cloth'),
      accent: () => std(0xb9bbc2, 1, 0.28),
      mask: () => std(0x050507, 0, 0.45),
      dash: () => std(0x1d1b23, 0, 0.6, { emissive: 0x3a2452, emissiveIntensity: 0 }, 'leather'),
      drive: () => std(0x9a9ca6, 0.75, 0.38, { emissive: 0xff8b3d, emissiveIntensity: 0 }),
      hybrid: () => std(0x1c9c95, 0.3, 0.4, { emissive: 0x2ff0e0, emissiveIntensity: 0 }),
      gas: () => std(0xb9801c, 0.3, 0.4, { emissive: 0xffb03a, emissiveIntensity: 0 }),
      seam: () => std(0x020203, 0, 0.9),
      // the wheel wells: deep shade, whichever way the light falls
      well: () => phys(0x070709, 0, 1, { clearcoat: 0, specularIntensity: 0.15, envMapIntensity: 0.3 }, 'plain'),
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
    const kinds = [...this.look.wheels, 'brake', 'caliper', 'wheel_nuts'].filter((k) => parts[k])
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
    for (const w of this.wheels) w.traverse((o) => { if (/^(tyre|wheel)/.test(o.name)) o.visible = dress.wheels.includes(o.name) || (o.name === 'wheel_nuts' && dress.wheels.some((n) => /alloy/.test(n))) })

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
    const finish = (n: string, as: Finish) => {
      const black = as === 'black' || (as === 'roof' && dual)
      set(n, as === 'chrome' ? new Color(0xc9ccd2) : black ? dark : this.paintNow, as === 'chrome' ? 1 : black ? 0 : METAL)
    }
    finish('roof', 'roof')
    finish('mirrorcap', dress.mirrors)
    finish('trim', dress.trim)
    finish('handles', dress.handles)
    const frames = this.material('frames') as MeshStandardMaterial, bare = dress.frames === 'black'
    frames.color.set({ silver: 0x9b9ea5, satin: 0x74757a, grey: 0x5c5e64, black: 0x1a1a1d }[dress.frames])
    frames.metalness = bare ? 0 : 0.85
    frames.roughness = bare ? 0.58 : 0.36
    const sun = this.mats.sunglass as MeshPhysicalMaterial
    sun.color.copy(f.sunroof ? new Color(0x05060a) : dual ? dark : this.paintNow)
    sun.metalness = f.sunroof ? 0 : METAL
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
    lamp.emissiveIntensity = 1.4 + this.now.lamps * 1.8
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

