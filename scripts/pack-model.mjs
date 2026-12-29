// Step 3: shrink the exported car for the web, and make a lighter copy for phones.
//   node scripts/pack-model.mjs
import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'
import { dedup, prune, weld, reorder, quantize } from '@gltf-transform/functions'
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from 'meshoptimizer'

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready, MeshoptSimplifier.ready])
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder })

const count = (doc) => doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives())
  .reduce((n, p) => n + (p.getIndices()?.getCount() ?? 0) / 3, 0)

// CAR=victoris packs the Victoris; each car after the Duster has its own folder
const car = process.env.CAR ?? 'duster'
const from = car === 'duster' ? 'blender/.cache' : `blender/.cache/${car}`
const to = car === 'duster' ? 'public/model' : `public/model/${car}`
mkdirSync(to, { recursive: true })

// The shiny panels and trim arrive dense, and are thinned here to the triangle counts set in assemble.py.
// A change of shading counts as a large error: slivers across a bend would break up the reflections.
const goals = JSON.parse(readFileSync(`${from}/budget.json`, 'utf8'))

const thin = (ratio) => (doc) => {
  for (const node of doc.getRoot().listNodes()) for (const p of node.getMesh()?.listPrimitives() ?? []) {
    const index = p.getIndices(), at = p.getAttribute('POSITION'), facing = p.getAttribute('NORMAL'), shade = p.getAttribute('COLOR_0')
    if (!index || !facing) continue
    const now = index.getCount() / 3
    const goal = Math.min(now, goals[node.getName().replace(/_l$/, '')] ?? now) * ratio
    if (goal >= now) continue
    const n = at.getCount(), extra = new Float32Array(n * 4), v = []
    for (let i = 0; i < n; i++) {
      facing.getElement(i, v); extra.set(v.slice(0, 3), i * 4)
      extra[i * 4 + 3] = shade ? shade.getElement(i, v)[0] : 1
    }
    const [less] = MeshoptSimplifier.simplifyWithAttributes(new Uint32Array(index.getArray()), new Float32Array(at.getArray()), 3, extra, 4, [0.6, 0.6, 0.6, 0.05], null, Math.round(goal) * 3, 0.05)
    index.setArray(less)
  }
}

for (const [file, ratio] of [['car.glb', 1], ['car-lite.glb', 0.42]]) {
  const doc = await io.read(`${from}/car.glb`)
  await doc.transform(prune(), weld(), dedup(), thin(ratio), prune(), reorder({ encoder: MeshoptEncoder, target: 'size' }),
    // normals keep 12 bits: at 8, reflections in the paint break up into ragged steps
    quantize({ quantizePosition: 14, quantizeNormal: 12, quantizeColor: 8 }))
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE })
  await io.write(`${to}/${file}`, doc)
  const verts = doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((n, p) => n + p.getAttribute('POSITION').getCount(), 0)
  console.log(file, verts, 'points', Math.round(count(doc)), 'triangles', (statSync(`${to}/${file}`).size / 1024).toFixed(0), 'KB')
}

// the soft shadow under the car
copyFileSync(`${from}/shadow.png`, `${to}/shadow.png`)
