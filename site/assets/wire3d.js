// 3D wiring: the board and every part side by side, with a real wire from pin anchor to pin anchor.
// The build (models + wires + colours) comes from tools/build_site.py build_of(); the same data draws the 2D diagram.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';   // models are EXT_meshopt_compression (tools/compress_models.mjs)
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makePinFinder, drawWire, isDisplayPart } from './wirekit.js';

const loadGLB = url => new Promise((ok, bad) => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).load(url, g => ok(g.scene), undefined, bad));

export function mountWiring({ el, build, base }) {
  const r = new THREE.WebGLRenderer({ antialias: true });
  r.setPixelRatio(Math.min(devicePixelRatio, 2));
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
  el.appendChild(r.domElement);
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.04).texture;
  const key = new THREE.DirectionalLight('#ffe7c2', 1.4); key.position.set(30, 60, 40); scene.add(key);
  const rim = new THREE.DirectionalLight('#c9a45c', 1.2); rim.position.set(-40, 20, -50); scene.add(rim);
  const cam = new THREE.PerspectiveCamera(30, 1, 0.5, 4000);
  const ctl = new OrbitControls(cam, r.domElement);
  ctl.enableDamping = true; ctl.dampingFactor = 0.08;

  function resize() {
    const w = el.clientWidth, h = el.clientHeight;
    r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(el); resize();

  const wires = [];      // { mesh, mat, color }
  let hot = -1;
  // hooks for the simulator (sim3d.js): the scene objects once the models have loaded, and a per-frame callback list
  let readyOk; const ready = new Promise(ok => { readyOk = ok; }); const frameCbs = [];

  // one download per part type, then copies (a project can use eight of the same LED)
  const ids = [...new Set(build.models.map(m => m.id))];
  Promise.all(ids.map(id => loadGLB(`${base}components/${id}/model.glb`).then(s => [id, s]))).then(list => {
    const proto = new Map(list);
    const used = new Set(), inst = new Map();
    for (const m of build.models) {
      const s = used.has(m.id) ? proto.get(m.id).clone(true) : proto.get(m.id);
      used.add(m.id); scene.add(s); inst.set(m.key, s);
    }

    // layout: board at the back, parts in rows in front of it, everything resting on one floor
    const board = inst.get('@board');
    const bb = new THREE.Box3().setFromObject(board);
    const floor = bb.min.y;
    const parts = build.models.filter(m => m.key !== '@board').map(m => inst.get(m.key));
    const sizes = parts.map(p => new THREE.Box3().setFromObject(p).getSize(new THREE.Vector3()));
    const gap = Math.max(6, bb.getSize(new THREE.Vector3()).x * 0.08);
    const rowW = Math.max(bb.max.x - bb.min.x, 80);
    // a tall part (a 5 mm LED stands 28 mm high) hides the board's front edge from the default camera, so it is set further out
    const tall = Math.max(0, ...sizes.map(s => s.y));
    let x = 0, z = bb.max.z + gap * 3 + (tall > 12 ? Math.min(tall * 0.6, 24) : 0), rowD = 0, row = [];
    const rows = [];
    parts.forEach((p, i) => {
      const s = sizes[i];
      if (row.length && x + s.x > rowW * 1.6) { rows.push([row, x - gap, z, rowD]); z += rowD + gap * 2; x = 0; rowD = 0; row = []; }
      row.push([p, x, s]); x += s.x + gap; rowD = Math.max(rowD, s.z);
    });
    if (row.length) rows.push([row, x - gap, z, rowD]);
    const cx = (bb.min.x + bb.max.x) / 2;
    for (const [items, width, rz, depth] of rows) {
      let left = cx - width / 2;
      for (const [p, px, s] of items) {
        const pb = new THREE.Box3().setFromObject(p);
        p.position.x += left + px - pb.min.x;
        p.position.y += floor - pb.min.y;
        p.position.z += rz + depth / 2 - (pb.min.z + pb.max.z) / 2;
      }
    }
    scene.updateMatrixWorld(true);

    const finder = makePinFinder(k => inst.get(k));
    const { end, boxOf } = finder;
    const SKIP = /^(silk|hole|label|slot|text)/i;
    const anchor = (k, pin) => end(k, pin)?.p ?? null;
    // Turn any part whose wired pins point away from the board, so its wires come straight back instead of
    // doubling over the part (an HC-SR04's pins stick out of its far edge otherwise).
    const boardMid = new THREE.Box3().setFromObject(board).getCenter(new THREE.Vector3());
    let turned = false;
    for (const m of build.models) {
      if (m.key === '@board' || isDisplayPart(m.id)) continue;   // displays are never turned: they must read upright from the default camera
      const part = inst.get(m.key);
      const ends = build.wires.flatMap(w => [w.a, w.b]).filter(e => e[0] === m.key).map(e => anchor(...e)).filter(Boolean);
      if (!ends.length) continue;
      const pin = ends.reduce((s, p) => s.add(p), new THREE.Vector3()).divideScalar(ends.length);
      const mid = new THREE.Box3().setFromObject(part).getCenter(new THREE.Vector3());
      if ((pin.z - mid.z) * (boardMid.z - mid.z) < 0) {   // pins on the side facing away from the board
        const pivot = new THREE.Group(); pivot.position.copy(mid); scene.add(pivot);
        pivot.attach(part); pivot.rotation.y = Math.PI; turned = true;
      }
    }
    const all = new THREE.Box3().setFromObject(scene);
    const span = all.getSize(new THREE.Vector3()).length();
    const rad = Math.max(0.35, span * 0.0032);
    // A part with a wire on a downward pin is raised just enough for that jumper's housing to rest on the floor;
    // everything else sits directly on the floor.
    const lifted = new Set();
    for (const m of build.models) {
      const down = build.wires.flatMap(w => [w.a, w.b]).some(e => e[0] === m.key && end(...e)?.dir.y < 0);
      if (down) { inst.get(m.key).position.y += rad * 11 + 0.3; lifted.add(m.key); }
    }
    scene.updateMatrixWorld(true); finder.invalidate();
    const boardTop = new THREE.Box3().setFromObject(inst.get('@board')).max.y;
    const boxes = build.models.map(m => [m.key, new THREE.Box3().setFromObject(inst.get(m.key))]);
    build.wires.forEach((w, i) => {
      const ea = end(...w.a), eb = end(...w.b);
      if (!ea || !eb) { wires.push(null); return; }
      wires.push(drawWire(scene, { w, i, ea, eb, rad, boxes, boardTop, floor }));
    });

    // frame everything
    const box = new THREE.Box3().setFromObject(scene), size = box.getSize(new THREE.Vector3()), mid = box.getCenter(new THREE.Vector3());
    const radius = size.length() / 2;
    const vf = THREE.MathUtils.degToRad(cam.fov / 2), hf = Math.atan(Math.tan(vf) * cam.aspect);
    const dist = radius / Math.sin(Math.min(vf, hf)) * 0.9;
    ctl.target.copy(mid);
    cam.position.copy(mid).addScaledVector(new THREE.Vector3(0.15, 1.15, 1).normalize(), dist);
    ctl.minDistance = dist * 0.2; ctl.maxDistance = dist * 2.5; ctl.update();
    const disc = new THREE.Mesh(new THREE.CircleGeometry(radius * 0.95, 96), new THREE.MeshBasicMaterial({ color: '#c9a45c', transparent: true, opacity: .045 }));
    disc.rotation.x = -Math.PI / 2; disc.position.set(mid.x, floor - 0.5, mid.z); scene.add(disc);
    // a faint shadow under each raised model, so it reads as standing above the floor rather than floating
    for (const m of build.models) {
      const bx = new THREE.Box3().setFromObject(inst.get(m.key)), sz = bx.getSize(new THREE.Vector3()), c = bx.getCenter(new THREE.Vector3());
      const sh = new THREE.Mesh(new THREE.PlaneGeometry(sz.x * 0.9, sz.z * 0.9), new THREE.MeshBasicMaterial({ color: '#000', transparent: true, opacity: .35 }));
      sh.rotation.x = -Math.PI / 2; sh.position.set(c.x, floor - 0.3, c.z); scene.add(sh);
    }
    // big boards that had to be raised sit on thin brass hex standoffs (at the mounting holes if the model has them)
    const brass = new THREE.MeshStandardMaterial({ color: '#c9a45c', roughness: 0.35, metalness: 0.85 });
    for (const m of build.models) {
      if (!lifted.has(m.key)) continue;
      const root = inst.get(m.key), bx = new THREE.Box3().setFromObject(root), sz = bx.getSize(new THREE.Vector3());
      if (m.key !== '@board' && !(sz.x >= 25 && sz.z >= 25)) continue;      // small leaded parts stand on their jumper housings
      let pcb = null, holes = [];
      root.updateWorldMatrix(true, true);
      root.traverse(o => {
        if (!o.isMesh) return;
        const b = new THREE.Box3().setFromObject(o), s = b.getSize(new THREE.Vector3());
        if (/hole/i.test(o.name) && s.x < 7 && s.z < 7) holes.push(b.getCenter(new THREE.Vector3()));
        else if (!SKIP.test(o.name) && s.y < 3.5 && (!pcb || s.x * s.z > pcb.a)) pcb = { a: s.x * s.z, b };
      });
      const under = pcb ? pcb.b : bx, y1 = under.min.y, h = y1 - floor;
      if (h < 0.8) continue;
      let spots = holes.length >= 3 ? holes.slice(0, 6).map(c => [c.x, c.z])
        : [[under.min.x + 3, under.min.z + 3], [under.max.x - 3, under.min.z + 3], [under.min.x + 3, under.max.z - 3], [under.max.x - 3, under.max.z - 3]];
      for (const [x, z] of spots) {
        const post = new THREE.Mesh(new THREE.CylinderGeometry(1.25, 1.25, h, 6), brass);
        post.position.set(x, floor + h / 2, z); scene.add(post);
      }
    }
    el.querySelector('.loading')?.remove();
    readyOk({ THREE, scene, camera: cam, renderer: r, controls: ctl, rootOf: k => inst.get(k), pinPoint: (k, pin) => anchor(k, pin) });
  }).catch(() => {
    const l = el.querySelector('.loading'); if (l) l.textContent = 'A 3D MODEL FAILED TO LOAD';
  });

  // render only while the view is on screen
  let visible = true;
  new IntersectionObserver(e => { visible = e[0].isIntersecting; }).observe(el);
  (function loop() {
    if (visible && el.offsetParent !== null) { ctl.update(); for (const f of frameCbs) f(); r.render(scene, cam); }
    else if (window.iotDebugActive && el.offsetParent !== null) { for (const f of frameCbs) f(); }   // debugger on: the sim must keep running while the code below is in view
    requestAnimationFrame(loop);
  })();

  return {
    ready, onFrame: f => frameCbs.push(f), el,
    highlight(i) {
      hot = i;
      wires.forEach((w, j) => {
        if (!w) return;
        w.mat.emissiveIntensity = j === i ? 0.9 : 0;
        w.mat.opacity = i < 0 || j === i ? 1 : 0.25; w.mat.transparent = i >= 0 && j !== i;
      });
    },
  };
}
