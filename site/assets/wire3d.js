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
    const partBox = new Map();
    const boxOf = k => { if (!partBox.has(k)) partBox.set(k, new THREE.Box3().setFromObject(inst.get(k))); return partBox.get(k); };
    // Where a wire meets a pin, and which way it leaves. A long pin (male header, LED leg, side pin) is met at the tip
    // farthest from its part's centre and the wire leaves along the pin; a flat opening (a female socket's mouth, a pad)
    // is plugged from the side it faces. So jumpers drop into sockets from above and hang off downward pins below.
    const end = (k, pin) => {
      const o = inst.get(k)?.getObjectByName('P__' + pin);
      if (!o) return null;
      const lab = o.getWorldPosition(new THREE.Vector3());
      let box = null, bd = 22;                         // a label is never more than ~20 mm from its pin
      for (const b of meshesOf(k)) {
        const d = b.clampPoint(lab, new THREE.Vector3()).distanceTo(lab);
        if (d < bd) { bd = d; box = b; }
      }
      const pc = boxOf(k).getCenter(new THREE.Vector3());
      if (box) {   // a thin pad with a long pin right under it (Pico, Nano, devkits): a real jumper goes on the pin
        const bs = box.getSize(new THREE.Vector3()), bc = box.getCenter(new THREE.Vector3()), pb = boxOf(k);
        if (bs.y < 1.2) for (const b of meshesOf(k)) {
          const q = b.getSize(new THREE.Vector3()), qc = b.getCenter(new THREE.Vector3());
          if (q.y >= 4 && q.y > Math.max(q.x, q.z) * 1.8 && b.min.y < pb.min.y + 0.5 && Math.hypot(qc.x - bc.x, qc.z - bc.z) < 1.6) { box = b; break; }
        }
      }
      if (!box) return { p: lab, dir: new THREE.Vector3(0, 1, 0) };
      const s = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
      const axes = [['x', s.x], ['y', s.y], ['z', s.z]].sort((a, b) => b[1] - a[1]);
      const dir = new THREE.Vector3(), p = c.clone(); let male = false;
      if (axes[0][1] > axes[1][1] * 1.8) {            // a long pin: go to its outer tip
        const ax = axes[0][0], sign = c[ax] >= pc[ax] ? 1 : -1;
        // vertical pins point the way they stick out of the body, whatever side of the centre they sit
        const sgn = ax === 'y' ? (box.min.y < boxOf(k).min.y + 0.5 ? -1 : box.max.y > boxOf(k).max.y - 0.5 ? 1 : sign) : sign;
        p[ax] = sgn > 0 ? box.max[ax] : box.min[ax];
        dir[ax] = sgn; male = true;
      } else {                                        // a flat opening: enter from the side it faces
        const up = lab.y >= c.y - 0.3;                // the label floats on the side the opening faces
        p.y = up ? box.max.y : box.min.y;
        dir.y = up ? 1 : -1;
      }
      return { p, dir, male };
    };
    const anchor = (k, pin) => end(k, pin)?.p ?? null;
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
    scene.updateMatrixWorld(true); pinMeshes.clear(); partBox.clear();
    const housing = new THREE.MeshStandardMaterial({ color: '#1c1b1f', roughness: 0.55, metalness: 0.1 });
    const gold = new THREE.MeshStandardMaterial({ color: '#d9b25f', roughness: 0.3, metalness: 0.9 });
    const boardTop = new THREE.Box3().setFromObject(inst.get('@board')).max.y;
    const boxes = build.models.map(m => [m.key, new THREE.Box3().setFromObject(inst.get(m.key))]);
    build.wires.forEach((w, i) => {
      const ea = end(...w.a), eb = end(...w.b);
      if (!ea || !eb) { wires.push(null); return; }
      // the plug: a short housing on the pin, then the wire leaves from its far end
      const plug = rad * 9;
      const a = ea.p.clone().addScaledVector(ea.dir, ea.male ? plug / 2 : plug), b = eb.p.clone().addScaledVector(eb.dir, eb.male ? plug / 2 : plug);
      const reach = 4 + a.distanceTo(b) * 0.07 + (i % 5) * rad * 3;   // stagger so parallel wires don't merge
      const ca = a.clone().addScaledVector(ea.dir, reach), cb = b.clone().addScaledVector(eb.dir, reach);
      // a jumper on a downward pin leaves along the floor, toward the other end, never into it
      const side = new THREE.Vector3(b.x - a.x, 0, b.z - a.z).normalize();
      if (ea.dir.y < 0) { ca.copy(a).addScaledVector(side, reach); ca.y = a.y + (i % 4) * rad * 2; }
      if (eb.dir.y < 0) { cb.copy(b).addScaledVector(side, -reach); cb.y = b.y + (i % 4) * rad * 2; }
      if (ea.dir.y >= 0 && eb.dir.y >= 0) { ca.y = Math.max(ca.y, cb.y); cb.y = ca.y; }   // over the top together
      // no wire may pass through a part: if it would, lift it over the tops of whatever it crosses (a longer arch each try)
      const cross = (cv, tries) => {
        const hit = [];
        for (let s = 0; s <= 48; s++) {
          const u = s / 48, pt = cv.getPoint(u);
          for (const [key, bx] of boxes) {
            if ((u < 0.12 && key === w.a[0]) || (u > 0.88 && key === w.b[0]) || (u < 0.12 && key === w.b[0] && w.a[0] === w.b[0])) continue;
            if (pt.x > bx.min.x + 0.6 && pt.x < bx.max.x - 0.6 && pt.y > bx.min.y + 0.6 && pt.y < bx.max.y - 0.6 && pt.z > bx.min.z + 0.6 && pt.z < bx.max.z - 0.6) hit.push(bx);
          }
        }
        return hit;
      };
      let curve = new THREE.CubicBezierCurve3(a, ca, cb, b);
      for (let tr = 1; tr <= 4; tr++) {
        const hit = cross(curve);
        if (!hit.length) break;
        const top = Math.max(...hit.map(h => h.max.y)) + 3 + tr * 2;
        const c1 = ca.clone(), c2 = cb.clone();
        if (ea.dir.y >= 0) { c1.y = Math.max(c1.y, top); c1.addScaledVector(ea.dir.clone().setY(0), 0); }
        if (eb.dir.y >= 0) c2.y = Math.max(c2.y, top);
        curve = new THREE.CubicBezierCurve3(a, c1, c2, b);
      }
      // cap the arch so it never towers over the board
      const capY = Math.max(a.y, b.y, boardTop) + 8, minY = floor + rad * 1.5;
      curve.v1.y = Math.min(Math.max(curve.v1.y, minY), Math.max(capY, a.y)); curve.v2.y = Math.min(Math.max(curve.v2.y, minY), Math.max(capY, b.y));
      const mat = new THREE.MeshStandardMaterial({ color: w.color, roughness: 0.45, metalness: 0.05, emissive: w.color, emissiveIntensity: 0 });
      const mesh = new THREE.Mesh(new THREE.TubeGeometry(curve, 64, rad, 10, false), mat);
      scene.add(mesh);
      for (const e of [ea, eb]) {
        // a pin that sticks out gets a female housing slipped over its last few mm; a socket gets a male plug:
        // a housing resting on the mouth with a short gold pin going into it
        const h = new THREE.Mesh(new THREE.BoxGeometry(rad * 3.2, plug, rad * 3.2), housing);
        h.position.copy(e.p).addScaledVector(e.dir, e.male ? 0 : plug / 2);
        h.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), e.dir.clone().normalize());
        scene.add(h);
        if (!e.male) {
          const stub = new THREE.Mesh(new THREE.CylinderGeometry(rad * 0.55, rad * 0.55, plug * 0.9, 8), gold);
          stub.position.copy(e.p).addScaledVector(e.dir, -plug * 0.15); stub.quaternion.copy(h.quaternion); scene.add(stub);
        }
        const band = new THREE.Mesh(new THREE.CylinderGeometry(rad * 1.25, rad * 1.25, rad * 2, 10), mat);
        band.position.copy(e.p).addScaledVector(e.dir, e.male ? plug / 2 : plug);
        band.quaternion.copy(h.quaternion); scene.add(band);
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
