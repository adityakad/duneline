// The dune shape, written once for the graphics card and once for the processor.
// They must match, because the car's wheels follow the same ground the eye sees.

export const DUNE_GLSL = /* glsl */ `
float ridge(float t) { return max(1.0 - abs(sin(t)), 0.0001); }
float duneRaw(vec2 p) {
  float w = sin(p.y * 0.043 + 1.3) * 1.7 + sin(p.x * 0.031 + p.y * 0.019) * 1.3;
  float a = pow(ridge(p.x * 0.052 + w * 0.55), 1.5);
  float b = pow(ridge(p.y * 0.071 + p.x * 0.027 + w * 0.4 + 2.0), 1.7);
  float c = sin(p.x * 0.19 + p.y * 0.12) * 0.5 + 0.5;
  return a * 4.2 + b * 2.9 + c * 0.35;
}
float track(float x) { return sin(x * 0.42) * 0.055 + sin(x * 0.97 + 1.0) * 0.028; }
`

const ridge = (t: number) => Math.max(1 - Math.abs(Math.sin(t)), 0.0001)
export function duneRaw(x: number, y: number) {
  const w = Math.sin(y * 0.043 + 1.3) * 1.7 + Math.sin(x * 0.031 + y * 0.019) * 1.3
  const a = Math.pow(ridge(x * 0.052 + w * 0.55), 1.5)
  const b = Math.pow(ridge(y * 0.071 + x * 0.027 + w * 0.4 + 2), 1.7)
  const c = Math.sin(x * 0.19 + y * 0.12) * 0.5 + 0.5
  return a * 4.2 + b * 2.9 + c * 0.35
}
export const track = (x: number) => Math.sin(x * 0.42) * 0.055 + Math.sin(x * 0.97 + 1) * 0.028

export const SKY_GLSL = /* glsl */ `
uniform vec3 uSun;
vec3 skyColor(vec3 d) {
  float h = max(d.y, 0.0);
  float s = max(dot(normalize(vec3(d.x, 0.0001, d.z)), normalize(vec3(uSun.x, 0.0, uSun.z))), 0.0);
  vec3 zenith = vec3(0.010, 0.010, 0.040);
  vec3 mid = mix(vec3(0.050, 0.030, 0.110), vec3(0.150, 0.036, 0.110), s);
  vec3 low = mix(vec3(0.130, 0.060, 0.150), vec3(0.960, 0.250, 0.075), pow(s, 2.2));
  vec3 c = mix(low, mid, smoothstep(0.0, 0.15, h));
  c = mix(c, zenith, smoothstep(0.07, 0.40, h));
  float a = max(dot(d, uSun), 0.0);
  return c + vec3(1.0, 0.42, 0.13) * (pow(a, 14.0) * 0.13 + pow(a, 120.0) * 0.40);
}
`
