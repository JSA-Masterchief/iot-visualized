// The Circuit Builder's 3D stage: parts you can drag across a floor, pins you can pick, wires drawn with the same
// look as the project pages (wirekit.js). It owns no circuit data: builder.js passes the circuit in with sync()
// and hears back through the `on` callbacks.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';   // models are EXT_meshopt_compression (tools/compress_models.mjs)
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makePinFinder, drawWire, disposeWire } from './wirekit.js';
import { buildCustomModel } from './custom-part.js';
import { BB_KINDS, isBreadboardId, layout as bbLayout } from './breadboard.js';

const INSERT = 2.5;                 // mm a plugged pin goes into a breadboard

// The breadboard model: a cream block with a centre channel, holes, rail stripes and row/column labels, drawn from breadboard.js's layout
function bbModel(id) {
  const K = BB_KINDS[id], L = bbLayout(id), g = new THREE.Group(), H = K.h;
  const cream = new THREE.MeshStandardMaterial({ color: '#e6e1d0', roughness: 0.6, metalness: 0 });
  const box = (w, h, d, x, y, z, mat = cream) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y + h / 2, z); g.add(m); return m; };
  box(K.len, H, K.wid / 2 - 1.5, 0, 0, -(K.wid / 4 + 0.75));
  box(K.len, H, K.wid / 2 - 1.5, 0, 0, K.wid / 4 + 0.75);
  box(K.len, H - 2, 3, 0, 0, 0, new THREE.MeshStandardMaterial({ color: '#cfc9b6', roughness: 0.7 }));
  // decal on the top face
  const S = 8, cv = document.createElement('canvas'); cv.width = Math.ceil(K.len * S); cv.height = Math.ceil(K.wid * S);
  const c = cv.getContext('2d'), X = x => (x + K.len / 2) * S, Z = z => (z + K.wid / 2) * S;
  c.lineCap = 'round';
  const stripe = (z, col) => { c.strokeStyle = col; c.lineWidth = 0.45 * S; c.beginPath(); c.moveTo(X(-K.len / 2 + 3), Z(z)); c.lineTo(X(K.len / 2 - 3), Z(z)); c.stroke(); };
  stripe(-23.6, '#c8423a'); stripe(-17.1, '#3d6fb8'); stripe(17.1, '#3d6fb8'); stripe(23.6, '#c8423a');
  for (const [hid, [x, z]] of L.holes) { c.fillStyle = '#17171c'; c.fillRect(X(x) - 0.8 * S, Z(z) - 0.8 * S, 1.6 * S, 1.6 * S); }
  c.fillStyle = '#8b8472'; c.font = `bold ${2.3 * S}px sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle';
  for (let col = 1; col <= K.cols; col++) if (col === 1 || col % 5 === 0) {
    const x = (col - (K.cols + 1) / 2) * 2.54; c.fillText(String(col), X(x), Z(-16.3)); c.fillText(String(col), X(x), Z(16.3));
  }
  'abcde'.split('').forEach((r, i) => { c.fillText(r, X(-K.len / 2 + 3.2), Z(-13.97 + i * 2.54)); c.fillText('fghij'[i], X(-K.len / 2 + 3.2), Z(3.81 + i * 2.54)); });
  c.font = `bold ${3 * S}px sans-serif`;
  for (const [name, z] of L.rails) { c.fillStyle = name.endsWith('+') ? '#c8423a' : '#3d6fb8'; c.fillText(name.endsWith('+') ? '+' : '−', X(-K.len / 2 + 3.2), Z(z)); }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const top = new THREE.Mesh(new THREE.PlaneGeometry(K.len, K.wid), new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -2 }));
  top.rotation.x = -Math.PI / 2; top.position.y = H + 0.02; g.add(top);
  return { group: g, w: K.len, d: K.wid, h: H, L };
}

const RAD = 0.6;                    // wire radius in mm
const LIFT = RAD * 11 + 0.3;        // a part with a wire on a downward pin sits this high so the housing clears the floor
const KIND_COLOR = {
  power: '#c9a45c', gnd: '#8d897e', gpio: '#8fb8a8', analog: '#9fc6e0', input: '#7aa2d6', strap: '#d98b4f', flash: '#c9644c',
  uart: '#b59bd6', ctl: '#ece7dd', sig_in: '#8fb8a8', sig_out: '#e2c387', io: '#9fd0b8', nc: '#5d5a52', lead: '#b9b2a6',
  anode: '#e2876b', cathode: '#7d8aa0', hole: '#e2c387',
};
const protoCache = new Map();
const loadGLB = (url) => {
  if (!protoCache.has(url)) protoCache.set(url, new Promise((ok, bad) => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).load(url, g => ok(g.scene), undefined, bad)));
  return protoCache.get(url);
};

function dotTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d');
  g.beginPath(); g.arc(32, 32, 28, 0, Math.PI * 2); g.fillStyle = '#fff'; g.fill();
  g.lineWidth = 6; g.strokeStyle = 'rgba(0,0,0,.55)'; g.stroke();
  return new THREE.CanvasTexture(c);
}
function shadowTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d');
  g.shadowColor = '#000'; g.shadowBlur = 18; g.fillStyle = '#000'; g.fillRect(24, 24, 80, 80);
  return new THREE.CanvasTexture(c);
}

export function createStage({ el, base, P, on = {} }) {
  const r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: false });
  r.setPixelRatio(Math.min(devicePixelRatio, 2));
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
  r.setClearColor(0x000000, 0);
  el.appendChild(r.domElement);
  r.domElement.style.touchAction = 'none';
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.04).texture;
  const key = new THREE.DirectionalLight('#ffe7c2', 1.4); key.position.set(30, 60, 40); scene.add(key);
  const rim = new THREE.DirectionalLight('#c9a45c', 1.2); rim.position.set(-40, 20, -50); scene.add(rim);
  const cam = new THREE.PerspectiveCamera(30, 1, 0.5, 6000);
  cam.position.set(60, 170, 230);
  const ctl = new OrbitControls(cam, r.domElement);
  ctl.enableDamping = true; ctl.dampingFactor = 0.1; ctl.maxPolarAngle = Math.PI / 2 - 0.03; ctl.screenSpacePanning = true;
  ctl.mouseButtons = { LEFT: THREE.MOUSE.ROTATE, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.PAN };
  ctl.target.set(0, 0, 40);
  let dirty = true;
  ctl.addEventListener('change', () => { dirty = true; });

  // the floor
  const css = getComputedStyle(document.documentElement);
  const grid = new THREE.GridHelper(1200, 120, css.getPropertyValue('--brass').trim() || '#c9a45c', '#6d695f');
  grid.position.y = -0.05; grid.material.transparent = true; grid.material.opacity = 0.16; grid.material.depthWrite = false;
  scene.add(grid);
  const origin = new THREE.Mesh(new THREE.RingGeometry(1.6, 2.2, 32), new THREE.MeshBasicMaterial({ color: '#c9a45c', transparent: true, opacity: 0.5, side: THREE.DoubleSide }));
  origin.rotation.x = -Math.PI / 2; origin.position.y = 0.02; origin.visible = false; scene.add(origin);

  const shadowTex = shadowTexture();
  const items = new Map();                 // uid -> { uid, id, holder, w, d, h, rot, x, z, lift, shadow, failed }
  const wires = new Map();                 // wid -> { w, drawn, pts }
  const finder = makePinFinder(uid => items.get(uid)?.holder);
  const endCache = new Map();
  const endOf = (uid, pin) => {
    const k = uid + ':' + pin;
    if (!endCache.has(k)) {
      const it = items.get(uid);
      if (it?.bb) {            // a breadboard hole: straight down from the top face, a jumper plugs into it
        const h = it.bb.L.holes.get(pin);
        endCache.set(k, h ? (it.holder.updateMatrixWorld(true), { p: new THREE.Vector3(h[0], it.bb.top + 0.05, h[1]).applyMatrix4(it.holder.matrixWorld), dir: new THREE.Vector3(0, 1, 0), male: false, hole: true }) : null);
      } else endCache.set(k, finder.end(uid, pin));
    }
    return endCache.get(k);
  };
  const forget = uid => { finder.invalidate(uid); for (const k of [...endCache.keys()]) if (k.startsWith(uid + ':')) endCache.delete(k); };

  function resize() {
    const w = el.clientWidth, h = el.clientHeight;
    if (!w || !h) return;
    r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); dirty = true;
  }
  new ResizeObserver(resize).observe(el); resize();

  // ---------- parts ----------
  let circuit = null;
  async function loadItem(pl) {
    const holder = new THREE.Group();
    holder.userData.uid = pl.uid;
    const it = { uid: pl.uid, id: pl.id, holder, w: 20, d: 20, h: 8, rot: 0, x: 0, z: 0, lift: 0, failed: false };
    items.set(pl.uid, it);
    if (isBreadboardId(pl.id)) {
      const m = bbModel(pl.id);
      holder.add(m.group); it.w = m.w; it.d = m.d; it.h = m.h; it.bb = { L: m.L, top: m.h };
    } else try {
      const rec = P.get(pl.id);
      const model = rec?.custom ? buildCustomModel(rec) : (await loadGLB(`${base}components/${pl.id}/model.glb`)).clone(true);
      const box = new THREE.Box3().setFromObject(model), c = box.getCenter(new THREE.Vector3()), s = box.getSize(new THREE.Vector3());
      model.position.set(-c.x, -box.min.y, -c.z);
      holder.add(model);
      it.w = s.x; it.d = s.z; it.h = s.y;
    } catch {
      it.failed = true;
      const m = new THREE.Mesh(new THREE.BoxGeometry(20, 6, 20), new THREE.MeshStandardMaterial({ color: '#5d5a52' }));
      m.position.y = 3; holder.add(m);
    }
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, opacity: 0.55, depthWrite: false }));
    sh.rotation.x = -Math.PI / 2; sh.scale.set(it.w * 1.5, it.d * 1.5, 1); sh.renderOrder = -1; sh.userData.shadow = true;
    holder.add(sh); it.shadow = sh;
    scene.add(holder);
    return it;
  }

  const footprint = it => (it.rot % 2 ? [it.d, it.w] : [it.w, it.d]);
  function applyTransform(it, pl) {
    it.x = pl.x ?? 0; it.z = pl.z ?? 0; it.rot = pl.rot || 0;
    it.holder.position.set(it.x, it.lift, it.z);
    it.holder.rotation.y = -it.rot * Math.PI / 2;
    it.shadow.position.y = -it.lift + 0.06;
    it.holder.updateMatrixWorld(true);
    forget(it.uid);
  }

  // first free spot nearest the origin (a little biased toward the front, +z), clear of every placed part by `gap` mm
  function freeSpot(w, d, taken, gap = 9) {
    const fits = (x, z) => taken.every(t => Math.abs(x - t.x) >= (w + t.w) / 2 + gap || Math.abs(z - t.z) >= (d + t.d) / 2 + gap);
    const step = 4;
    let best = null;
    for (let ring = 0; ring < 80; ring++) {
      for (let i = -ring; i <= ring; i++) for (let j = -ring; j <= ring; j++) {
        if (Math.max(Math.abs(i), Math.abs(j)) !== ring) continue;
        const x = i * step, z = j * step;
        if (!fits(x, z)) continue;
        const cost = Math.hypot(x, (z - 18) * 0.75);
        if (!best || cost < best.cost) best = { x, z, cost };
      }
      if (best && best.cost < (ring - 1) * step * 0.7) break;
    }
    return best ? [best.x, best.z] : [0, 0];
  }

  // pick the rotation that puts a part's wired pins nearest the pins they are wired to
  function orient(pl, others) {
    const it = items.get(pl.uid);
    const mine = circuit.wires.filter(w => w.a[0] === pl.uid || w.b[0] === pl.uid);
    if (!mine.length) return;
    let bestRot = pl.rot || 0, bestCost = Infinity;
    for (let rot = 0; rot < 4; rot++) {
      pl.rot = rot; applyTransform(it, pl);
      // a display is authored readable at rot 0 (seen from the front of the stage); sideways and upside-down text is
      // penalised so hard that the auto-layout never turns a screen away from the viewer to save wire
      let cost = P.get(pl.id)?.category === 'display' ? [0, 4000, 8000, 4000][rot] : 0;
      for (const w of mine) {
        const [me, other] = w.a[0] === pl.uid ? [w.a, w.b] : [w.b, w.a];
        const e1 = endOf(...me); const e2 = others.has(other[0]) || other[0] === pl.uid ? endOf(...other) : null;
        if (e1 && e2) cost += e1.p.distanceTo(e2.p) + (e1.dir.y < 0 ? 6 : 0);
      }
      if (cost < bestCost - 0.01) { bestCost = cost; bestRot = rot; }
    }
    pl.rot = bestRot; applyTransform(it, pl);
  }

  let queue = Promise.resolve();
  // Bring the scene in line with `c`. Parts with no position get one (and, when opts.orient is set, a rotation).
  function sync(c, opts = {}) {
    queue = queue.then(() => doSync(c, opts)).catch(e => console.error(e));
    return queue;
  }
  async function doSync(c, { orient: doOrient = false } = {}) {
    circuit = c;
    const want = new Set(c.parts.map(p => p.uid));
    // a uid can come back with a different part (a new circuit reuses 1, 2, 3...): drop the stale model too
    const idOf = new Map(c.parts.map(p => [p.uid, p.id]));
    for (const [uid, it] of items) if (!want.has(uid) || idOf.get(uid) !== it.id) { scene.remove(it.holder); items.delete(uid); forget(uid); }
    for (let fresh = c.parts.filter(p => !items.has(p.uid)); fresh.length; fresh = c.parts.filter(p => !items.has(p.uid)))
      await Promise.all(fresh.map(loadItem));           // (parts can be added while models load)
    for (const [uid, it] of items) if (!c.parts.some(p => p.uid === uid)) { scene.remove(it.holder); items.delete(uid); forget(uid); }
    let changed = false;
    // layout: parts without a position, in order, onto free floor
    const unplaced = c.parts.filter(p => p.x == null || p.z == null);
    const taken = c.parts.filter(p => p.x != null && p.z != null).map(p => { const it = items.get(p.uid); const [w, d] = [it.w, it.d]; return { x: p.x, z: p.z, ...(((p.rot || 0) % 2) ? { w: d, d: w } : { w, d }) }; });
    for (const p of unplaced) { p.x = 0; p.z = 0; p.rot = p.rot || 0; applyTransform(items.get(p.uid), p); }
    if (unplaced.length) {
      const placedSet = new Set(c.parts.filter(p => !unplaced.includes(p)).map(p => p.uid));
      for (const p of unplaced) {
        const it = items.get(p.uid), [w, d] = footprint(it);
        const [x, z] = taken.length ? freeSpot(w, d, taken) : [0, 0];
        p.x = x; p.z = z; applyTransform(it, p); placedSet.add(p.uid);
        if (doOrient) {
          orient(p, placedSet);
          const [w2, d2] = footprint(items.get(p.uid));
          const [x2, z2] = freeSpot(w2, d2, taken); p.x = x2; p.z = z2; applyTransform(items.get(p.uid), p);
        }
        const [fw, fd] = footprint(items.get(p.uid));
        taken.push({ x: p.x, z: p.z, w: fw, d: fd });
      }
      changed = true;
    }
    for (const p of c.parts) {
      const it = items.get(p.uid);
      if (it.x !== p.x || it.z !== p.z || it.rot !== (p.rot || 0)) applyTransform(it, p);
    }
    rebuild();
    return changed;
  }

  // ---------- wires, pins ----------
  const pinPos = [];            // [{ uid, pin, p: Vector3, kind }]
  let issueWires = new Set(), hotWire = null, selWire = null;
  // a part standing in a breadboard sits so that its pins go INSERT mm into the board (legs lying flat rest on the top face)
  function plugLift(it) {
    const mine = (circuit.plugs || []).filter(g => g.a === it.uid);
    if (!mine.length) return null;
    const bb = items.get(mine[0].bb); if (!bb) return null;
    const ends = mine.map(g => endOf(it.uid, g.pin)).filter(Boolean);
    if (!ends.length) return null;
    const down = ends.every(e => e.dir.y < -0.5), tip = Math.min(...ends.map(e => e.p.y)) - it.lift;
    return bb.lift + bb.h + (down ? -INSERT : 0.15) - tip;
  }
  function rebuild(only = null) {
    // parts with a wire on a downward pin are raised so that jumper's housing clears the floor
    if (!only) {
      let again = false;
      for (const it of items.values()) {
        const down = circuit.wires.some(w => [w.a, w.b].some(e => e[0] === it.uid && endOf(...e)?.dir.y < 0));
        const lift = plugLift(it) ?? (down ? LIFT : 0);
        if (lift !== it.lift) { it.lift = lift; const pl = circuit.parts.find(p => p.uid === it.uid); if (pl) applyTransform(it, pl); again = true; }
      }
      if (again) { /* ends recompute lazily */ }
    }
    for (const [wid, rec] of wires) if (!only || only.has(wid)) { if (rec.drawn) disposeWire(rec.drawn); wires.delete(wid); }
    const boxes = [...items.values()].map(it => [it.uid, finder.boxOf(it.uid)]);
    const boardTop = Math.max(0, ...circuit.parts.filter(p => P.get(p.id)?.category === 'board').map(p => finder.boxOf(p.uid).max.y));
    circuit.wires.forEach((w, i) => {
      if (wires.has(w.id)) return;
      const ea = endOf(...w.a), eb = endOf(...w.b);
      if (!ea || !eb) { wires.set(w.id, { w, drawn: null, pts: [] }); return; }
      const drawn = drawWire(scene, { w: { ...w, color: w.color || '#4fb3ff' }, i, ea, eb, rad: RAD, boxes, boardTop, floor: 0 });
      wires.set(w.id, { w, drawn, pts: drawn.curve.getPoints(28), ea, eb });
    });
    buildPins();
    paintWires(); dirty = true;
  }

  // pin dots: one Points object, positions at each pin's metal
  const dotTex = dotTexture();
  const dotMat = new THREE.PointsMaterial({ size: 9, sizeAttenuation: false, vertexColors: true, map: dotTex, alphaTest: 0.2, transparent: true, depthTest: false });
  const dots = new THREE.Points(new THREE.BufferGeometry(), dotMat); dots.renderOrder = 10; dots.frustumCulled = false; scene.add(dots);
  const ringMat = new THREE.PointsMaterial({ size: 20, sizeAttenuation: false, color: '#ffffff', map: dotTex, alphaTest: 0.2, transparent: true, depthTest: false, opacity: 0.55 });
  const ring = new THREE.Points(new THREE.BufferGeometry(), ringMat); ring.renderOrder = 9; ring.frustumCulled = false; ring.visible = false; scene.add(ring);
  const pendMat = new THREE.PointsMaterial({ size: 22, sizeAttenuation: false, color: '#e2c387', map: dotTex, alphaTest: 0.2, transparent: true, depthTest: false });
  const pendDot = new THREE.Points(new THREE.BufferGeometry(), pendMat); pendDot.renderOrder = 11; pendDot.frustumCulled = false; pendDot.visible = false; scene.add(pendDot);
  let mode = 'move', selPart = null, pinColorFn = null, hoverPin = null, pending = null;

  function buildPins() {
    pinPos.length = 0;
    for (const pl of circuit.parts) {
      const part = P.get(pl.id); if (!part || !items.has(pl.uid)) continue;
      for (const pin of part.pins) {
        const e = endOf(pl.uid, pin.id);
        if (e) pinPos.push({ uid: pl.uid, pin: pin.id, kind: pin.kind, p: e.p, ...(e.hole ? { hole: true, strip: pin.strip } : {}) });
      }
    }
    paintPins();
  }
  function paintPins() {
    // a breadboard's 830 holes are not drawn as dots: only the strip under the pointer (so you see what is joined) and the pending end
    const hv = hoverPin && pinPos.find(q => q.uid === hoverPin[0] && q.pin === hoverPin[1] && q.hole);
    const vis = pinPos.filter(q => q.hole ? (hv && q.uid === hv.uid && q.strip === hv.strip) : (mode === 'wire' || q.uid === selPart));
    const pos = new Float32Array(vis.length * 3), col = new Float32Array(vis.length * 3), c = new THREE.Color();
    vis.forEach((q, i) => {
      pos.set([q.p.x, q.p.y, q.p.z], i * 3);
      c.set(pinColorFn?.(q.uid, q.pin) || KIND_COLOR[q.kind] || '#b9b2a6'); col.set([c.r, c.g, c.b], i * 3);
    });
    dots.geometry.dispose();
    dots.geometry = new THREE.BufferGeometry();
    dots.geometry.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    dots.geometry.setAttribute('color', new THREE.BufferAttribute(col, 3));
    dots.userData.vis = vis;
    dots.userData.holes = mode === 'wire' ? pinPos.filter(q => q.hole) : [];
    const place = (obj, q) => {
      obj.visible = !!q;
      if (q) { obj.geometry.dispose(); obj.geometry = new THREE.BufferGeometry(); obj.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array([q.p.x, q.p.y, q.p.z]), 3)); }
    };
    place(ring, hoverPin && pinPos.find(q => q.uid === hoverPin[0] && q.pin === hoverPin[1]));
    place(pendDot, pending && pinPos.find(q => q.uid === pending[0] && q.pin === pending[1]));
    dirty = true;
  }

  // selection and error highlights
  const selBox = new THREE.Box3Helper(new THREE.Box3(), '#e2c387'); selBox.visible = false; scene.add(selBox);
  function paintWires() {
    for (const [wid, rec] of wires) {
      if (!rec.drawn) continue;
      const bad = issueWires.has(wid), sel = selWire === wid, hot = hotWire === wid;
      rec.drawn.mat.emissive.set(bad ? '#ff3b30' : rec.w.color || '#4fb3ff');
      rec.drawn.mat.emissiveIntensity = sel || hot ? 0.9 : bad ? 0.35 : 0;
      rec.drawn.mat.userData.bad = bad;
      const dim = (selWire !== null || hotWire !== null) && !sel && !hot;
      rec.drawn.mat.transparent = dim; rec.drawn.mat.opacity = dim ? 0.3 : 1;
    }
    dirty = true;
  }
  function paintSel() {
    const it = selPart && items.get(selPart);
    selBox.visible = !!it;
    if (it) { selBox.box.copy(finder.boxOf(it.uid)); selBox.box.expandByScalar(0.8); }
    dirty = true;
  }

  // ---------- picking ----------
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(), floor = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
  const setRay = ev => {
    const rc = r.domElement.getBoundingClientRect();
    ndc.set(((ev.clientX - rc.left) / rc.width) * 2 - 1, -((ev.clientY - rc.top) / rc.height) * 2 + 1);
    ray.setFromCamera(ndc, cam);
  };
  const toScreen = (p, rc) => { const v = p.clone().project(cam); return v.z > 1 ? null : [(v.x + 1) / 2 * rc.width, (1 - v.y) / 2 * rc.height, v.z]; };
  function pickPin(ev) {
    const rc = r.domElement.getBoundingClientRect(), mx = ev.clientX - rc.left, my = ev.clientY - rc.top;
    const reach = ev.pointerType === 'touch' ? 24 : 13;
    let best = null;
    for (const q of [...(dots.userData.vis || []), ...(dots.userData.holes || [])]) {
      const s = toScreen(q.p, rc); if (!s) continue;
      const d = Math.hypot(s[0] - mx, s[1] - my);
      if (d < reach && (!best || d < best.d - 1.5 || (Math.abs(d - best.d) <= 1.5 && s[2] < best.z))) best = { q, d, z: s[2] };
    }
    return best?.q || null;
  }
  function pickWire(ev) {
    const rc = r.domElement.getBoundingClientRect(), mx = ev.clientX - rc.left, my = ev.clientY - rc.top;
    const reach = ev.pointerType === 'touch' ? 16 : 8;
    let best = null;
    for (const [wid, rec] of wires) for (let i = 0; i < rec.pts.length - 1; i++) {
      const a = toScreen(rec.pts[i], rc), b = toScreen(rec.pts[i + 1], rc); if (!a || !b) continue;
      const vx = b[0] - a[0], vy = b[1] - a[1], L = vx * vx + vy * vy || 1;
      const t = Math.max(0, Math.min(1, ((mx - a[0]) * vx + (my - a[1]) * vy) / L));
      const d = Math.hypot(a[0] + vx * t - mx, a[1] + vy * t - my);
      if (d < reach && (!best || d < best.d)) best = { wid, d };
    }
    return best?.wid ?? null;
  }
  function pickPart(ev) {
    setRay(ev);
    const hits = ray.intersectObjects([...items.values()].map(i => i.holder), true).filter(h => !h.object.userData.shadow);
    for (const h of hits) { let o = h.object; while (o && o.userData.uid === undefined) o = o.parent; if (o) return { uid: o.userData.uid, point: h.point }; }
    // a thin part (an LED's legs, a resistor) is easy to miss with the ray: fall back to its outline on screen, with a margin
    const rc = r.domElement.getBoundingClientRect(), mx = ev.clientX - rc.left, my = ev.clientY - rc.top, slack = ev.pointerType === 'touch' ? 14 : 7;
    let best = null;
    for (const it of items.values()) {
      const b = finder.boxOf(it.uid); if (Math.max(b.max.x - b.min.x, b.max.z - b.min.z) > 32) continue;   // big parts are hit by the ray
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, ok = true;
      for (let i = 0; i < 8; i++) {
        const s = toScreen(new THREE.Vector3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z), rc);
        if (!s) { ok = false; break; }
        x0 = Math.min(x0, s[0]); x1 = Math.max(x1, s[0]); y0 = Math.min(y0, s[1]); y1 = Math.max(y1, s[1]);
      }
      if (!ok || mx < x0 - slack || mx > x1 + slack || my < y0 - slack || my > y1 + slack) continue;
      const area = (x1 - x0 + 2 * slack) * (y1 - y0 + 2 * slack);
      if (!best || area < best.area) best = { uid: it.uid, area };
    }
    return best ? { uid: best.uid, point: null } : null;
  }
  const groundPoint = ev => { setRay(ev); const v = new THREE.Vector3(); return ray.ray.intersectPlane(floor, v) ? v : null; };

  // ---------- interaction ----------
  const cv = r.domElement;
  let drag = null, down = null, pointers = new Set();
  const rubber = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 1, 8), new THREE.MeshBasicMaterial({ color: '#e2c387', transparent: true, opacity: 0.85 }));
  rubber.visible = false; scene.add(rubber);
  function setRubber(a, b) {
    rubber.visible = !!(a && b);
    if (!rubber.visible) return;
    const d = b.clone().sub(a), len = d.length() || 0.01;
    rubber.position.copy(a).addScaledVector(d, 0.5); rubber.scale.set(1, len, 1);
    rubber.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); dirty = true;
  }

  cv.addEventListener('pointerdown', ev => {
    pointers.add(ev.pointerId);
    if (pointers.size > 1) { drag = null; ctl.enabled = true; return; }     // two fingers: camera
    down = { x: ev.clientX, y: ev.clientY, t: performance.now(), type: ev.pointerType, moved: false };
    if (mode === 'move' || mode === 'wire') {
      const pin = mode === 'wire' ? pickPin(ev) : null;
      if (pin) { down.pin = pin; ctl.enabled = false; return; }
      const wireHit = pickWire(ev);
      if (wireHit !== null) { down.wire = wireHit; return; }
      const hit = pickPart(ev);
      if (hit) {
        down.part = hit.uid;
        if (mode === 'move') {
          const g = groundPoint(ev), it = items.get(hit.uid);
          if (g) {
            // dragging a breadboard takes the parts standing in it along
            const group = it.bb ? [...new Set((circuit.plugs || []).filter(q => q.bb === hit.uid).map(q => q.a))] : [];
            drag = { uid: hit.uid, dx: it.x - g.x, dz: it.z - g.z, started: false, group }; ctl.enabled = false;
          }
        }
      }
    }
  }, true);
  cv.addEventListener('pointermove', ev => {
    if (down && Math.hypot(ev.clientX - down.x, ev.clientY - down.y) > (down.type === 'touch' ? 9 : 5)) down.moved = true;
    if (drag && down?.moved) {
      const g = groundPoint(ev); if (!g) return;
      if (!drag.started) { drag.started = true; on.dragStart?.(drag.uid); }
      const it = items.get(drag.uid), nx = Math.round((g.x + drag.dx) * 2) / 2, nz = Math.round((g.z + drag.dz) * 2) / 2;
      const dx = nx - it.x, dz = nz - it.z;
      if (dx || dz) {
        const moved = [drag.uid, ...drag.group], ids = new Set();
        for (const uid of moved) {
          const m = items.get(uid), pl = circuit.parts.find(p => p.uid === uid);
          m.x += dx; m.z += dz; m.holder.position.x = m.x; m.holder.position.z = m.z; m.holder.updateMatrixWorld(true);
          pl.x = m.x; pl.z = m.z;
          // the part only translated: shift its cached pin ends instead of re-measuring the whole model
          for (const [k, e] of endCache) if (k.startsWith(uid + ':') && e) e.p.x += dx, e.p.z += dz;
          finder.invalidate(uid);
          circuit.wires.filter(w => w.a[0] === uid || w.b[0] === uid).forEach(w => ids.add(w.id));
        }
        rebuild(ids); paintSel(); on.dragMove?.(drag.uid);
      }
      return;
    }
    if (ev.pointerType === 'touch' && !pending) return;
    // hover: pin info, wire preview
    if (!down || !down.moved) {
      const pin = (mode === 'wire' || selPart) ? pickPin(ev) : null;
      const k = pin ? [pin.uid, pin.pin] : null;
      if (String(k) !== String(hoverPin)) { hoverPin = k; paintPins(); on.pinHover?.(k, ev); }
      else if (k) on.pinHover?.(k, ev);
      if (!pin && !pending && ev.pointerType === 'mouse') {
        const wh = pickWire(ev);
        if (wh !== hotWire) { hotWire = wh; paintWires(); on.wireHover?.(wh, ev); }
        cv.style.cursor = wh !== null ? 'pointer' : (mode === 'move' && pickPart(ev)) ? 'grab' : '';
      } else if (pin) cv.style.cursor = 'crosshair';
      if (pending) {
        const a = pinPos.find(q => q.uid === pending[0] && q.pin === pending[1]);
        const tgt = pin ? pin.p : (() => { const g = groundPoint(ev); return g ? g.setY(a ? a.p.y : 0) : null; })();
        setRubber(a?.p, tgt);
      }
    }
  });
  const finish = ev => {
    pointers.delete(ev.pointerId);
    ctl.enabled = true;
    const d = down; down = null;
    if (drag) { const was = drag.started; const uid = drag.uid; drag = null; if (was) { forget(uid); rebuild(); on.dragEnd?.(uid); return; } }
    if (!d || d.moved || ev.type === 'pointercancel') return;
    if (d.pin) { on.pinClick?.(d.pin.uid, d.pin.pin, ev); return; }
    if (d.wire !== undefined) { on.select?.({ kind: 'wire', id: d.wire }); return; }
    if (d.part !== undefined) { on.select?.({ kind: 'part', id: d.part }); return; }
    if (pending) { on.cancel?.(); return; }
    on.select?.(null);
  };
  cv.addEventListener('pointerup', finish);
  cv.addEventListener('pointercancel', finish);
  cv.addEventListener('pointerleave', () => { if (hoverPin) { hoverPin = null; paintPins(); on.pinHover?.(null); } if (hotWire !== null) { hotWire = null; paintWires(); on.wireHover?.(null); } });

  // ---------- breadboard plugging ----------
  // Where would this part stand if dropped on a breadboard? Looks at the part's male pins (legs, header pins): the pin nearest
  // a hole is snapped onto it, and every other male pin that then lands on a hole of the same board is plugged.
  // Returns { dx, dz, plugs: [{ a, pin, bb, hole }] } (no plugs when nothing is near a hole); it changes nothing itself.
  function plugScan(uid) {
    const it = items.get(uid), pl = circuit?.parts.find(p => p.uid === uid), part = pl && P.get(pl.id);
    if (!it || !part || it.bb) return { dx: 0, dz: 0, plugs: [] };
    const pins = [];
    for (const pin of part.pins) { const e = endOf(uid, pin.id); if (e?.male) pins.push({ pin: pin.id, p: e.p }); }
    const boards = [...items.values()].filter(i => i.bb);
    if (!pins.length || !boards.length) return { dx: 0, dz: 0, plugs: [] };
    const holes = new Map(boards.map(b => [b.uid, [...b.bb.L.holes.keys()].map(id => ({ id, p: endOf(b.uid, id).p }))]));
    let best = null;
    for (const b of boards) for (const q of pins) for (const h of holes.get(b.uid)) {
      const d = Math.hypot(h.p.x - q.p.x, h.p.z - q.p.z);
      if (d < 6 && (!best || d < best.d)) best = { d, b, q, h };
    }
    if (!best) return { dx: 0, dz: 0, plugs: [] };
    const dx = best.h.p.x - best.q.p.x, dz = best.h.p.z - best.q.p.z, plugs = [], used = new Set();
    for (const q of pins) {
      const h = holes.get(best.b.uid).find(h => Math.hypot(h.p.x - (q.p.x + dx), h.p.z - (q.p.z + dz)) < 0.9 && !used.has(h.id));
      if (h) { used.add(h.id); plugs.push({ a: uid, pin: q.pin, bb: best.b.uid, hole: h.id }); }
    }
    return { dx, dz, plugs, total: pins.length };
  }

  // ---------- camera ----------
  function fit(view = 'iso') {
    const box = new THREE.Box3();
    for (const it of items.values()) box.union(finder.boxOf(it.uid));
    if (box.isEmpty()) box.set(new THREE.Vector3(-45, 0, -30), new THREE.Vector3(45, 6, 60));
    const size = box.getSize(new THREE.Vector3()), mid = box.getCenter(new THREE.Vector3());
    const radius = Math.max(size.length() / 2, 30);
    const vf = THREE.MathUtils.degToRad(cam.fov / 2), hf = Math.atan(Math.tan(vf) * cam.aspect);
    const dist = radius / Math.sin(Math.min(vf, hf)) * 1.05;
    const dir = view === 'top' ? new THREE.Vector3(0, 1, 0.001) : new THREE.Vector3(0.15, 1.05, 1);
    ctl.target.copy(mid); cam.position.copy(mid).addScaledVector(dir.normalize(), dist);
    ctl.minDistance = 20; ctl.maxDistance = Math.max(dist * 4, 600); ctl.update(); dirty = true;
  }

  // ---------- loop ----------
  let visible = true;
  new IntersectionObserver(e => { visible = e[0].isIntersecting; }).observe(el);
  const frameHooks = new Set();           // simulator (builder-run.js): fn(dtMs) once per rendered frame while the stage is visible
  let lastT = 0;
  (function loop(t) {
    if (!visible && window.iotDebugActive && el.offsetParent !== null && frameHooks.size) { const dt = Math.min(t - lastT || 16, 100); lastT = t; for (const f of frameHooks) f(dt); }   // debugger on: keep the sim running off screen
    if (visible && el.offsetParent !== null) {
      ctl.update();
      if (frameHooks.size) { const dt = Math.min(t - lastT || 16, 100); for (const f of frameHooks) f(dt); dirty = true; }
      lastT = t;
      const pulsing = issueWires.size > 0;
      if (pulsing) for (const rec of wires.values()) if (rec.drawn?.mat.userData.bad && selWire !== rec.w.id && hotWire !== rec.w.id) { rec.drawn.mat.emissiveIntensity = 0.25 + 0.3 * (0.5 + 0.5 * Math.sin(t / 260)); dirty = true; }
      if (dirty) { dirty = false; r.render(scene, cam); }
    }
    requestAnimationFrame(loop);
  })(0);

  return {
    el, canvas: cv, items, sync, fit, endOf, pinPos, plugScan,
    // for the simulator: what sim3d.js bindSim3D() needs (keys are 'u' + part uid), and a per-frame callback
    simHost: () => ({ THREE, scene, camera: cam, renderer: r, controls: ctl, rootOf: k => items.get(+String(k).replace(/^u/, ''))?.holder }),
    addFrameHook(fn) { frameHooks.add(fn); return () => frameHooks.delete(fn); },
    get mode() { return mode; },
    setMode(m) { mode = m; if (m !== 'wire') { setRubber(null, null); } paintPins(); },
    setSelected(uid) { selPart = uid; paintPins(); paintSel(); },
    setPending(p) { pending = p; if (!p) setRubber(null, null); paintPins(); },
    setPinColors(fn) { pinColorFn = fn; paintPins(); },
    setIssues(set) { issueWires = set; paintWires(); },
    setSelectedWire(id) { selWire = id; paintWires(); },
    setHotWire(id) { hotWire = id; paintWires(); },
    refresh() { endCache.clear(); finder.invalidate(); rebuild(); paintSel(); },
    pinScreen(uid, pin) {      // for tooltips that anchor to a pin
      const q = pinPos.find(x => x.uid === uid && x.pin === pin); if (!q) return null;
      const rc = cv.getBoundingClientRect(), s = toScreen(q.p, rc); return s && { x: rc.left + s[0], y: rc.top + s[1] };
    },
    snapshot() {      // on the dark stage colour: the page shows the stage with its own background, a transparent PNG would not
      r.setClearColor(0x0c0c0f, 1); r.render(scene, cam);
      return new Promise(ok => cv.toBlob(b => { r.setClearColor(0x000000, 0); dirty = true; ok(b); }, 'image/png'));
    },
    partScreen(uid) {          // client x,y of a part's centre (tests and "focus" buttons)
      const c = finder.boxOf(uid).getCenter(new THREE.Vector3()), rc = cv.getBoundingClientRect(), s = toScreen(c, rc);
      return s && { x: rc.left + s[0], y: rc.top + s[1] };
    },
  };
}
