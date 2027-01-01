// What every car on the site has in common. Each car's facts live in their own file beside this one.

export type EngineId = 'p10' | 'p13' | 'hyb' | 'k15' | 'k15c' | 'm15h' | 's15' | 's15t' | 's15d' | 'c15' | 'c15t' | 'c15d' | 'g15' | 'g15t' | 'g15d'
export type GearboxId = 'manual' | 'dct' | 'auto'
export type PriceBasis = 'ex' | 'road'
export type Fuel = 'petrol' | 'diesel' | 'cng' | 'hybrid'

export interface Engine {
  id: EngineId
  name: string
  fuel: Fuel
  power: string
  /** The figure on its own, for working out differences, in the unit the sources use */
  hp: number
  unit: 'hp' | 'PS'
  /** null means the sources give no figure for the whole car */
  nm: number | null
}

export const GEARBOXES: Record<GearboxId, string> = {
  manual: 'Manual',
  dct: 'DCT',
  auto: 'Automatic',
}

export type FeatureGroup = 'Safety' | 'Driving' | 'Screens and sound' | 'Comfort' | 'Outside'
export const GROUPS: FeatureGroup[] = ['Safety', 'Driving', 'Screens and sound', 'Comfort', 'Outside']

/**
 * A feature is one row in the comparison. Most are simply listed or not listed.
 * Some hold a value that a higher trim replaces, such as wheels.
 */
export const FEATURES = {
  airbags: { group: 'Safety', label: 'Airbags' },
  esc: { group: 'Safety', label: 'Stability control' },
  tpms: { group: 'Safety', label: 'Tyre pressure monitor' },
  rearCamera: { group: 'Safety', label: 'Rear camera' },
  blindSpot: { group: 'Safety', label: 'Blind-spot warning' },
  blindView: { group: 'Safety', label: 'Blind-spot camera view' },
  frontSensors: { group: 'Safety', label: 'Front parking sensors' },
  adas: { group: 'Safety', label: 'Level 2 ADAS' },
  cam360: { group: 'Safety', label: '360-degree camera' },
  dashcam: { group: 'Safety', label: 'Dashcam' },
  rearSensors: { group: 'Safety', label: 'Rear parking sensors' },
  awd: { group: 'Driving', label: 'All-wheel drive' },
  hillDescent: { group: 'Driving', label: 'Hill-descent control' },
  driveModes: { group: 'Driving', label: 'Drive modes' },
  terrain: { group: 'Driving', label: 'Terrain modes' },
  cruise: { group: 'Driving', label: 'Cruise control' },
  autoHold: { group: 'Driving', label: 'Auto-hold parking brake' },
  paddles: { group: 'Driving', label: 'Paddle shifters' },
  pushStart: { group: 'Driving', label: 'Push-button start' },
  keyless: { group: 'Driving', label: 'Keyless entry' },
  driverDisplay: { group: 'Screens and sound', label: 'Driver display' },
  hud: { group: 'Screens and sound', label: 'Head-up display' },
  touchscreen: { group: 'Screens and sound', label: 'Touchscreen' },
  passengerScreen: { group: 'Screens and sound', label: 'Front passenger screen' },
  rearScreen: { group: 'Screens and sound', label: 'Rear entertainment screen' },
  wirelessPhone: { group: 'Screens and sound', label: 'Wireless CarPlay and Android Auto' },
  google: { group: 'Screens and sound', label: 'Google-enabled touchscreen' },
  connected: { group: 'Screens and sound', label: 'Connected car features' },
  speakers: { group: 'Screens and sound', label: 'Speakers' },
  charger: { group: 'Screens and sound', label: 'Wireless charger' },
  ac: { group: 'Comfort', label: 'Air conditioning' },
  rearAc: { group: 'Comfort', label: 'Rear AC vents' },
  sunroof: { group: 'Comfort', label: 'Panoramic sunroof' },
  ventSeats: { group: 'Comfort', label: 'Ventilated front seats' },
  powerSeats: { group: 'Comfort', label: 'Powered front seats' },
  leatherette: { group: 'Comfort', label: 'Leatherette seats' },
  ambient: { group: 'Comfort', label: 'Ambient lighting' },
  acoustic: { group: 'Comfort', label: 'Acoustic windshield' },
  tailgate: { group: 'Comfort', label: 'Powered tailgate' },
  wheels: { group: 'Outside', label: 'Wheels' },
  headlamps: { group: 'Outside', label: 'Headlamps' },
  fogLamps: { group: 'Outside', label: 'Fog lamps' },
  mirrors: { group: 'Outside', label: 'Auto-folding mirrors' },
  wipers: { group: 'Outside', label: 'Rain-sensing wipers' },
} satisfies Record<string, { group: FeatureGroup; label: string }>

export type FeatureId = keyof typeof FEATURES
export const FEATURE_IDS = Object.keys(FEATURES) as FeatureId[]

/** `true` = listed. A string = listed, with this value. */
export type FeatureValue = true | string
export type FeatureSet = Partial<Record<FeatureId, FeatureValue>>

export interface Variant {
  /** Unique across every car, because shared links hold it */
  id: string
  trim: string
  name: string
  /** Short enough for a dropdown and unique within its car */
  short: string
  engine: EngineId
  gearbox: GearboxId
  ex: number
  road: number
  /** Torque, where this gearbox gets a different figure from the engine's usual one */
  nm?: number
  /** What the car's special edition (see CarInfo.edition) costs over this variant */
  edition?: Record<PriceBasis, number>
  /** Extra ex-showroom cost of dual-tone paint */
  dualTone?: number
  /** Extra on-road cost of dual-tone paint, where a source gives one */
  dualToneRoad?: number
  features: FeatureSet
  /** What this trim adds over the one below it in the same line */
  adds: FeatureId[]
  /** The lowest trim of its line */
  first: boolean
  /** The sources say this variant does not get these */
  ruledOut: FeatureId[]
  /** The sources contradict each other about these */
  disputed: FeatureId[]
  /** Sold at an introductory price */
  intro?: boolean
  /** Something else a buyer of this one should know */
  note?: string
}

export interface CarInfo {
  id: string
  maker: string
  name: string
  /** Where its page is, from the site's root */
  path: string
  /** The variant its 3D likeness wears at the top of the page, or null until one is built. Never show another car in its place. */
  model: { hero: string; dual?: boolean } | null
  engines: EngineId[]
  gearboxes: GearboxId[]
  fuels: Fuel[]
  variants: Variant[]
  /** A special edition sold as an option on some variants: "Dark", and what it changes */
  edition?: { name: string; changes: string }
  /** The features on offer as must-haves, and how each reads in a sentence */
  wants: Partial<Record<FeatureId, string>>
  quick: { text: string; gear?: 'manual' | 'auto'; fuel?: Fuel; wants?: FeatureId[] }[]
  /** The budget slider's ends. The top end means any budget. */
  budget: Record<PriceBasis, [number, number]>
  start: { picked: string; compare: string[]; from: string; to: string }
  sources: readonly (readonly [string, string])[]
  /** Checked on, and what is expected to change */
  checked: string
  about: string[]
}
