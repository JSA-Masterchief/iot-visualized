// 3D wiring: the board and every part side by side, with a real wire from pin anchor to pin anchor.
// The build (models + wires + colours) comes from tools/build_site.py build_of(); the same data draws the 2D diagram.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const loadGLB = url => new Promise((ok, bad) => new GLTFLoader().load(url, g => ok(g.scene), undefined, bad));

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
    let x = 0, z = bb.max.z + gap * 3, rowD = 0, row = [];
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

    // Wire ends. A model's P__<pin> anchor is where that pin's LABEL floats (lifted and staggered out so labels
    // don't overlap), not the metal. The label always sits straight out from its own pin, so the pin is the
    // nearest pin-shaped mesh: thin in two directions (header pins, socket mouths, leads, chip legs). Silk text,
    // holes and the board itself are skipped. The wire lands on the point of that mesh nearest the label.
    const SKIP = /^(silk|hole|label|slot|text)/i;
    const pinMeshes = new Map();
    const meshesOf = k => {
      if (!pinMeshes.has(k)) {
        const list = [];
        inst.get(k).traverse(o => {
          if (!o.isMesh || SKIP.test(o.name) || SKIP.test(o.parent?.name || '')) return;
          const box = new THREE.Box3().setFromObject(o), s = box.getSize(new THREE.Vector3());
          const d = [s.x, s.y, s.z].sort((p, q) => p - q);
          if (d[1] <= 3.2 && d[2] <= 40) list.push(box);
        });
        pinMeshes.set(k, list);
      }
      return pinMeshes.get(k);
    };
    const anchor = (k, pin) => {
      const o = inst.get(k)?.getObjectByName('P__' + pin);
      if (!o) return null;
      const lab = o.getWorldPosition(new THREE.Vector3());
      let best = null, bd = 22;                       // a label is never more than ~20 mm from its pin
      for (const box of meshesOf(k)) {
        const p = box.clampPoint(lab, new THREE.Vector3()), d = p.distanceTo(lab);
        if (d < bd) { bd = d; best = p; }
      }
      return best || lab;
    };
    // Turn any part whose wired pins point away from the board, so its wires come straight back instead of
    // doubling over the part (an HC-SR04's pins stick out of its far edge otherwise).
    const boardMid = new THREE.Box3().setFromObject(board).getCenter(new THREE.Vector3());
    let turned = false;
    for (const m of build.models) {
      if (m.key === '@board') continue;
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
    if (turned) { scene.updateMatrixWorld(true); pinMeshes.clear(); }

    const all = new THREE.Box3().setFromObject(scene);
    const span = all.getSize(new THREE.Vector3()).length();
    const rad = Math.max(0.35, span * 0.0032);
    build.wires.forEach((w, i) => {
      const a = anchor(...w.a), b = anchor(...w.b);
      if (!a || !b) { wires.push(null); return; }
      const lift = 5 + a.distanceTo(b) * 0.22 + (i % 5) * rad * 3;     // stagger so parallel wires don't merge
      const up = new THREE.Vector3(0, lift, 0);
      const curve = new THREE.CubicBezierCurve3(a, a.clone().add(up), b.clone().add(up), b);
      const mat = new THREE.MeshStandardMaterial({ color: w.color, roughness: 0.45, metalness: 0.05, emissive: w.color, emissiveIntensity: 0 });
      const mesh = new THREE.Mesh(new THREE.TubeGeometry(curve, 64, rad, 10, false), mat);
      scene.add(mesh);
      for (const p of [a, b]) {                                     // a connector end on each pin
        const tip = new THREE.Mesh(new THREE.CylinderGeometry(rad * 1.7, rad * 1.7, rad * 5, 12), mat);
        tip.position.copy(p).add(new THREE.Vector3(0, rad * 2.5, 0)); scene.add(tip);
      }
      if (w.via) {                                                   // the series resistor, sitting in the wire
        const mid = curve.getPoint(0.5), dir = curve.getTangent(0.5);
        const res = new THREE.Group();
        res.add(new THREE.Mesh(new THREE.CylinderGeometry(rad * 2.6, rad * 2.6, rad * 14, 16),
          new THREE.MeshStandardMaterial({ color: '#d8c9a3', roughness: 0.6 })));
        ['#8b5a2b', '#c0392b', '#d4a017'].forEach((c, j) => {
          const band = new THREE.Mesh(new THREE.CylinderGeometry(rad * 2.7, rad * 2.7, rad * 1.4, 16),
            new THREE.MeshStandardMaterial({ color: c, roughness: 0.5 }));
          band.position.y = (j - 1) * rad * 3.6; res.add(band);
        });
        res.position.copy(mid);
        res.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
        scene.add(res);
      }
      wires.push({ mesh, mat });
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
    el.querySelector('.loading')?.remove();
  }).catch(() => {
    const l = el.querySelector('.loading'); if (l) l.textContent = 'A 3D MODEL FAILED TO LOAD';
  });

  // render only while the view is on screen
  let visible = true;
  new IntersectionObserver(e => { visible = e[0].isIntersecting; }).observe(el);
  (function loop() {
    if (visible && el.offsetParent !== null) { ctl.update(); r.render(scene, cam); }
    requestAnimationFrame(loop);
  })();

  return {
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
