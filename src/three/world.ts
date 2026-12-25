import {
  AdditiveBlending, BackSide, BufferAttribute, BufferGeometry, Color, Mesh, Points, Scene, ShaderMaterial,
  SphereGeometry, Texture, Vector2, Vector3, type IUniform,
} from 'three'
import { DUNE_GLSL, SKY_GLSL, duneRaw, track } from './dune'

const OUT = /* glsl */ `
#include <tonemapping_fragment>
#include <colorspace_fragment>
`

export const SUN = new Vector3(0.90, 0.052, -0.42).normalize()

export interface WorldOptions {
  /** Driving across open dunes, or parked inside raked rings */
  drive: boolean
  dust: number
  shadow: Texture | null
  /** x, z and scale of each car's contact shadow */
  cars: Vector3[]
}

/** Ground, sky and dust. The car sits near the origin and the land moves under it. */
export class World {
  readonly scene = new Scene()
  readonly uniforms: Record<string, IUniform>
  offset = 0
  private pointerTarget = new Vector3(0, 0, 60)
  private wind = 0

  constructor(private o: WorldOptions) {
    this.uniforms = {
      uTime: { value: 0 },
      uOffset: { value: 0 },
      uSun: { value: SUN },
      uDrive: { value: o.drive ? 1 : 0 },
      uPointer: { value: new Vector3(0, 0, 60) },
      uGust: { value: new Vector2() },
      uWind: { value: 0 },
      uShadow: { value: o.shadow },
      uCars: { value: [0, 1, 2].map((i) => o.cars[i]?.clone() ?? new Vector3(0, 0, 0)) },
      uBeam: { value: o.drive ? 1 : 0.35 },
      uAccent: { value: new Color(0xffa45c) },
      uScale: { value: 1 },
    }
    this.scene.add(this.sky(), this.ground(), this.dust())
  }

  private sky() {
    const m = new ShaderMaterial({
      side: BackSide, depthWrite: false, depthTest: false, uniforms: this.uniforms,
      vertexShader: /* glsl */ `varying vec3 vDir; void main() { vDir = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.0); gl_Position = p.xyww; }`,
      fragmentShader: /* glsl */ `
        varying vec3 vDir; uniform float uTime; ${SKY_GLSL}
        float hash(vec3 p) { p = fract(p * 0.3183 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
        void main() {
          vec3 d = normalize(vDir);
          vec3 c = skyColor(d);
          // long thin streaks of high cloud, lit from below
          float s = max(dot(normalize(vec3(d.x, 0.0, d.z)), normalize(vec3(uSun.x, 0.0, uSun.z))), 0.0);
          float az = atan(d.z, d.x);
          float band = sin(d.y * 74.0 + sin(az * 3.0 + 1.0) * 2.2 + uTime * 0.012) * 0.5 + 0.5;
          float soft = sin(az * 7.0 + d.y * 30.0) * 0.5 + 0.5;
          c += vec3(0.62, 0.17, 0.10) * pow(band, 7.0) * soft * smoothstep(0.03, 0.09, d.y) * smoothstep(0.30, 0.12, d.y) * (0.10 + 0.42 * s * s);
          // the sun's disc
          float a = dot(d, uSun);
          c += vec3(4.6, 1.7, 0.42) * smoothstep(0.99895, 0.99918, a);
          // stars, only where the sky has gone dark
          vec3 g = d * 190.0; vec3 id = floor(g);
          float star = step(0.9968, hash(id)) * smoothstep(0.34, 0.0, length(fract(g) - 0.5));
          c += vec3(0.75, 0.8, 1.0) * star * smoothstep(0.16, 0.5, d.y) * (0.45 + 0.4 * sin(uTime * 1.4 + hash(id + 3.0) * 40.0));
          gl_FragColor = vec4(c, 1.0); ${OUT}
        }`,
    })
    const mesh = new Mesh(new SphereGeometry(1, 48, 32), m)
    mesh.frustumCulled = false
    mesh.renderOrder = -10
    return mesh
  }

  private ground() {
    // Rings that get wider with distance, so detail sits where the camera is
    const RINGS = 190, SPOKES = 220
    const pos = new Float32Array((RINGS + 1) * (SPOKES + 1) * 3)
    const index = new Uint32Array(RINGS * SPOKES * 6)
    let n = 0
    for (let r = 0; r <= RINGS; r++) {
      const t = r / RINGS
      const d = 34 * (Math.exp(t * 2.15) - 1) / (Math.exp(2.15) - 1) * (1 + 6 * t * t * t * t)
      for (let s = 0; s <= SPOKES; s++) {
        const a = (s / SPOKES) * Math.PI * 2
        pos[n++] = Math.cos(a) * d
        pos[n++] = 0
        pos[n++] = Math.sin(a) * d
      }
    }
    n = 0
    for (let r = 0; r < RINGS; r++) for (let s = 0; s < SPOKES; s++) {
      const a = r * (SPOKES + 1) + s, b = a + SPOKES + 1
      index.set([a, a + 1, b, b, a + 1, b + 1], n)
      n += 6
    }
    const g = new BufferGeometry()
    g.setAttribute('position', new BufferAttribute(pos, 3))
    g.setIndex(new BufferAttribute(index, 1))
    const m = new ShaderMaterial({
      uniforms: this.uniforms,
      vertexShader: /* glsl */ `
        uniform float uOffset, uDrive, uTime; uniform vec3 uPointer;
        varying vec3 vWorld; varying vec3 vNormal2; varying float vRise;
        ${DUNE_GLSL}
        float land(vec2 p) {
          float far = mix(smoothstep(5.0, 34.0, length(p)), smoothstep(4.2, 26.0, abs(p.y + sin(p.x * 0.03) * 2.0) + max(0.0, abs(p.x) - 60.0) * 0.2), uDrive);
          float h = duneRaw(p + vec2(uOffset, 0.0)) * far * mix(0.72, 1.0, uDrive) - far * 0.9;
          h += track(p.x + uOffset) * (1.0 - far) * uDrive;
          // the sand swells and ripples under the pointer
          float d = length(p - uPointer.xz);
          h += exp(-d * d * 0.16) * 0.42 * smoothstep(2.4, 5.0, length(p * vec2(0.8, 1.3))) + sin(d * 3.0 - uTime * 3.2) * exp(-d * 0.55) * 0.045 * smoothstep(2.4, 4.5, length(p * vec2(0.8, 1.3)));
          return h;
        }
        void main() {
          vec3 p = position; p.y = land(p.xz);
          float e = 0.10 + length(p.xz) * 0.012;
          float hx = land(p.xz + vec2(e, 0.0)), hz = land(p.xz + vec2(0.0, e));
          vNormal2 = normalize(vec3(p.y - hx, e, p.y - hz));
          vRise = p.y; vWorld = p;
          gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0);
        }`,
      fragmentShader: /* glsl */ `
        uniform float uOffset, uDrive, uTime, uBeam; uniform vec3 uPointer, uAccent; uniform vec3 uCars[3]; uniform sampler2D uShadow;
        varying vec3 vWorld; varying vec3 vNormal2; varying float vRise;
        ${SKY_GLSL}
        float lines(float v, float weight) {
          float w = fwidth(v);
          float g = abs(fract(v - 0.5) - 0.5);
          return (1.0 - smoothstep(w * weight, w * (weight + 1.1), g)) * (1.0 - smoothstep(0.22, 0.62, w));
        }
        float contact(vec2 p, vec3 car, float stretch) {
          if (car.z < 0.01) return 1.0;
          vec2 q = p - car.xy;
          vec2 uv = vec2(q.x / 6.0 + 0.5, -q.y / 4.0 + 0.5);
          if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) return 1.0;
          return mix(1.0, texture2D(uShadow, uv).r, car.z);
        }
        float longShadow(vec2 p, vec3 car) {
          // the low sun throws the car's shadow towards the viewer
          if (car.z < 0.01) return 1.0;
          vec2 q = p - car.xy; vec2 s = -normalize(uSun.xz);
          float along = dot(q, s), across = dot(q, vec2(-s.y, s.x));
          float width = 1.75 + along * 0.02;
          float body = smoothstep(width + 0.25 + along * 0.05, width - 0.35, abs(across));
          return 1.0 - body * smoothstep(-0.4, 1.0, along) * smoothstep(17.0, 3.0, along) * 0.62 * car.z;
        }
        void main() {
          vec3 n = normalize(vNormal2);
          float dist = length(vWorld - cameraPosition);
          vec3 view = (vWorld - cameraPosition) / dist;
          float sun = max(dot(n, normalize(uSun + vec3(0.0, 0.10, 0.0))), 0.0);
          float back = pow(max(dot(view, normalize(uSun + vec3(0.0, 0.05, 0.0))), 0.0), 3.0);
          vec3 shade = vec3(0.030, 0.017, 0.062);
          vec3 lit = vec3(0.86, 0.235, 0.085);
          vec3 c = shade + lit * pow(sun, 1.25) * 0.95 + vec3(0.34, 0.085, 0.060) * back * 0.30;
          c += vec3(0.050, 0.030, 0.100) * max(n.y, 0.0) * 0.55;

          vec2 p = vWorld.xz;
          vec2 moving = p + vec2(uOffset, 0.0);
          vec2 look = normalize(vec2(0.80, -0.60));
          float drift = dot(moving, look) + sin(dot(moving, vec2(look.y, -look.x)) * 0.35) * 0.35;
          float rake = length(p * vec2(0.86, 1.18)) + sin(atan(p.y, p.x) * 3.0) * 0.12;
          float v = mix(rake * 3.1, drift * 1.55, uDrive);
          float near = exp(-pow(length(p - uPointer.xz), 2.0) * 0.045);
          float l = lines(v, 0.35 + near * 0.9);
          vec3 lineColor = mix(vec3(0.62, 0.15, 0.22), vec3(1.0, 0.50, 0.20), clamp(vRise * 0.22 + 0.42 + sun, 0.0, 1.0));
          lineColor = mix(lineColor, vec3(1.0, 0.74, 0.44), near * 0.8);
          c += lineColor * l * (0.30 + 0.55 * sun + near * 1.15 + back * 0.35) * smoothstep(120.0, 12.0, dist) * mix(smoothstep(17.0, 8.0, length(p)), 1.0, uDrive);
          // finer wind ripples between the lines, close up
          c *= 1.0 + 0.10 * sin(v * 6.283 * 5.0) * (1.0 - smoothstep(0.05, 0.16, fwidth(v))) ;

          float ao = 1.0, ls = 1.0;
          for (int i = 0; i < 3; i++) { ao *= contact(p, uCars[i], 1.0); ls *= longShadow(p, uCars[i]); }
          c *= ls * mix(0.10, 1.0, ao * ao);

          // headlamps on the sand ahead
          vec2 b = p - vec2(-2.2, 0.0); float ahead = max(-b.x, 0.0); // never negative, or exp() overflows far behind the car
          float beam = b.y / (0.85 + ahead * 0.16);
          float pool = exp(-beam * beam) * smoothstep(0.0, 0.9, ahead) * exp(-ahead * 0.42);
          c += vec3(1.0, 0.44, 0.24) * pool * uBeam * 0.42 * (0.55 + l * 0.8) * step(0.01, uCars[0].z);

          float haze = 1.0 - exp(-pow(dist * 0.0125, 1.5));
          c = mix(c, skyColor(normalize(vec3(view.x, 0.012, view.z))), clamp(haze, 0.0, 1.0));
          gl_FragColor = vec4(c, 1.0); ${OUT}
        }`,
    })
    const mesh = new Mesh(g, m)
    mesh.frustumCulled = false
    return mesh
  }

  private dust() {
    const n = this.o.dust
    const seed = new Float32Array(n * 4)
    for (let i = 0; i < n * 4; i++) seed[i] = Math.random()
    const g = new BufferGeometry()
    g.setAttribute('position', new BufferAttribute(new Float32Array(n * 3), 3))
    g.setAttribute('seed', new BufferAttribute(seed, 4))
    const m = new ShaderMaterial({
      uniforms: this.uniforms, transparent: true, depthWrite: false, blending: AdditiveBlending,
      vertexShader: /* glsl */ `
        attribute vec4 seed; uniform float uTime, uOffset, uDrive, uWind, uScale; uniform vec3 uPointer; uniform vec2 uGust; varying float vA;
        void main() {
          vec3 size = vec3(34.0, 5.2, 26.0);
          float speed = 0.35 + seed.w * 0.9;
          vec3 p = seed.xyz * size;
          p.x += uWind * speed + uOffset * -1.0 * uDrive;
          p.y += sin(uTime * (0.25 + seed.w * 0.5) + seed.x * 40.0) * 0.35;
          p.z += sin(uTime * 0.21 + seed.y * 30.0) * 0.8;
          p = mod(p, size) - vec3(size.x * 0.5, 0.15, size.z * 0.5);
          p.y = pow(max(p.y, 0.0) / size.y, 1.7) * size.y;
          // pushed aside and spun by the pointer
          vec3 q = p - vec3(uPointer.x, 0.8, uPointer.z); float d = length(q * vec3(1.0, 0.7, 1.0));
          float push = exp(-d * d * 0.10);
          p += normalize(q + 0.001) * push * 1.5 + vec3(-q.z, 0.35, q.x) * push * 0.35;
          p.xz += uGust * exp(-d * d * 0.03) * (0.6 + seed.w);
          vec4 mv = viewMatrix * vec4(p, 1.0);
          gl_Position = projectionMatrix * mv;
          float big = step(0.965, seed.w);
          gl_PointSize = uScale * (1.1 + seed.w * 2.2 + big * 16.0) * 9.0 / max(-mv.z, 0.6);
          vA = (0.50 - big * 0.44) * smoothstep(0.4, 2.5, -mv.z) * smoothstep(22.0, 9.0, -mv.z) * (0.45 + 0.55 * sin(uTime * 0.8 + seed.x * 60.0) * 0.5 + push * 1.3);
        }`,
      fragmentShader: /* glsl */ `varying float vA; void main() { float r = length(gl_PointCoord - 0.5); float a = smoothstep(0.5, 0.0, r); gl_FragColor = vec4(vec3(1.0, 0.56, 0.27) * a * a * vA, 1.0); ${OUT} }`,
    })
    const pts = new Points(g, m)
    pts.frustumCulled = false
    pts.renderOrder = 5
    return pts
  }

  /** Where the pointer touches the sand */
  setPointer(p: Vector3 | null) {
    if (p) this.pointerTarget.copy(p)
    else this.pointerTarget.set(0, 0, 60)
  }

  setCars(cars: Vector3[]) {
    const list = this.uniforms.uCars.value as Vector3[]
    list.forEach((v, i) => (cars[i] ? v.copy(cars[i]) : v.set(0, 0, 0)))
  }

  /** Height of the track under the car */
  heightAt(x: number) {
    return this.o.drive ? track(x + this.offset) - 0.0 : 0
  }

  static far(x: number, z: number) {
    return duneRaw(x, z)
  }

  update(dt: number, time: number, speed: number) {
    const u = this.uniforms
    // Forward is -x, so the land slides towards +x
    this.offset -= speed * dt
    this.wind += dt * 1.1
    u.uTime.value = time
    u.uOffset.value = this.offset
    u.uWind.value = this.wind
    const p = u.uPointer.value as Vector3
    const before = p.clone()
    p.lerp(this.pointerTarget, 1 - Math.exp(-dt * 7))
    const gust = u.uGust.value as Vector2
    if (dt > 0 && before.distanceTo(p) < 6) {
      gust.x += (p.x - before.x) * 0.9
      gust.y += (p.z - before.z) * 0.9
    }
    gust.multiplyScalar(Math.exp(-dt * 1.6)).clampLength(0, 2.6)
  }
}
