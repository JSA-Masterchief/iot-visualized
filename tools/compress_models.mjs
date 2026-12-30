// Compress site/components/<id>/model.glb in place with EXT_meshopt_compression (the viewer decodes it with
// three.js's MeshoptDecoder). Anchors (P__/C__ empties) keep their exact world positions; vertex data is quantized
// (positions to 14 bits of each mesh's own extent) and packed, typically 3-6x smaller. Already-compressed files are skipped, so it is safe to re-run.
//
//   node tools/compress_models.mjs              # every model
//   node tools/compress_models.mjs bme280 lm35  # just these
//   node tools/compress_models.mjs --verify ... # also check every node's world position against the original
//
// Needs (git-ignored, installed once):  cd .cache/node && npm i @gltf-transform/core@4.1.1 \
//   @gltf-transform/extensions@4.1.1 @gltf-transform/functions@4.1.1 meshoptimizer@0.22.0
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const req = createRequire(path.join(ROOT, '.cache', 'node', 'package.json'));
const { NodeIO, Logger } = req('@gltf-transform/core');
const { ALL_EXTENSIONS } = req('@gltf-transform/extensions');
const { dedup, meshopt } = req('@gltf-transform/functions');
const { MeshoptEncoder, MeshoptDecoder } = req('meshoptimizer');

await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });

const args = process.argv.slice(2), verify = args.includes('--verify');
const SITE = process.env.MODEL_DIR || path.join(ROOT, 'site', 'components');
const ids = args.filter(a => !a.startsWith('--'));
const list = ids.length ? ids : fs.readdirSync(SITE).filter(d => fs.existsSync(path.join(SITE, d, 'model.glb'))).sort();

// world position of every pin/part anchor (P__<pin>, C__<part>: the only nodes the site reads), for --verify.
// Mesh nodes may get a new transform (quantization moves the scale into the node) but render the same.
function snapshot(doc) {
  const out = {};
  for (const n of doc.getRoot().listNodes()) {
    if (!/^[PC]__/.test(n.getName())) continue;
    const m = n.getWorldMatrix();
    out[n.getName()] = [m[12], m[13], m[14]];
  }
  return out;
}

let before = 0, after = 0, done = 0, skipped = 0, bad = 0;
for (const id of list) {
  const file = path.join(SITE, id, 'model.glb');
  if (!fs.existsSync(file)) { console.log(`  ${id}: no model.glb`); bad++; continue; }
  const raw = fs.readFileSync(file);
  const doc = await io.readBinary(new Uint8Array(raw));
  doc.setLogger(new Logger(Logger.Verbosity.ERROR));
  if (doc.getRoot().listExtensionsUsed().some(e => e.extensionName === 'EXT_meshopt_compression')) { skipped++; continue; }
  const ref = verify ? snapshot(doc) : null;
  await doc.transform(dedup(), meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
  const bin = await io.writeBinary(doc);
  if (verify) {
    const back = snapshot(await io.readBinary(bin));
    for (const [name, p] of Object.entries(ref)) {
      const q = back[name];
      if (!q || Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) > 1e-4) {
        console.log(`  ${id}: node ${name} moved or vanished`); bad++;
      }
    }
  }
  fs.writeFileSync(file, bin);
  before += raw.length; after += bin.length; done++;
}
console.log(`compressed ${done}, already done ${skipped}, problems ${bad}; ${(before / 1e6).toFixed(1)} MB -> ${(after / 1e6).toFixed(1)} MB`);
process.exit(bad ? 1 : 0);
