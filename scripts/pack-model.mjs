// Step 3: shrink the exported car for the web, and make a lighter copy for phones.
//   node scripts/pack-model.mjs
import { copyFileSync, mkdirSync, statSync, readFileSync, writeFileSync } from 'node:fs'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { dedup, prune, weld, simplify, reorder, quantize, meshopt } from '@gltf-transform/functions'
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

for (const [file, ratio] of [['car.glb', 1], ['car-lite.glb', 0.42]]) {
  const doc = await io.read(`${from}/car.glb`)
  const steps = [prune(), quantize({ quantizePosition: 14, quantizeNormal: 8, quantizeColor: 8 }), weld(), dedup()]
  if (ratio < 1) steps.push(simplify({ simplifier: MeshoptSimplifier, ratio, error: 0.004, lockBorder: false }))
  steps.push(meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeNormal: 8, quantizeColor: 8 }))
  await doc.transform(...steps)
  await io.write(`${to}/${file}`, doc)
  const verts = doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((n, p) => n + p.getAttribute('POSITION').getCount(), 0)
  console.log(file, verts, 'points', Math.round(count(doc)), 'triangles', (statSync(`${to}/${file}`).size / 1024).toFixed(0), 'KB')
}

// the soft shadow under the car
copyFileSync(`${from}/shadow.png`, `${to}/shadow.png`)
