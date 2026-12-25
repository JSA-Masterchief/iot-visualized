// Shared 3D wiring pieces, used by the project pages (wire3d.js) and the Circuit Builder (builder.js):
// finding where a wire meets a pin on a model, and drawing a wire (tube, connector housings, inline resistor).
import * as THREE from 'three';

// Pin finder. A model's P__<pin> anchor is where that pin's LABEL floats (lifted and staggered out so labels
// don't overlap), not the metal. The label always sits straight out from its own pin, so the pin is the
// nearest pin-shaped mesh: thin in two directions (header pins, socket mouths, leads, chip legs). Silk text,
// holes and the board itself are skipped. The wire lands on the point of that mesh nearest the label.
// rootOf(key) returns the Object3D of the part with that key. Call invalidate(key) after moving a part.
// Display parts must face the default camera upright (never rotated 180 degrees or mirrored by an auto-layout).
export const isDisplayPart = id => /seven-segment|lcd|oled|bar-graph|matrix|tft|ssd1306|e-?paper|display/i.test(id || '');
export const SKIP = /^(silk|hole|label|slot|text)/i;
export function makePinFinder(rootOf) {
  const pinMeshes = new Map(), partBox = new Map();
  const meshesOf = k => {
    if (!pinMeshes.has(k)) {
      const list = [];
      rootOf(k).traverse(o => {
        if (!o.isMesh || SKIP.test(o.name) || SKIP.test(o.parent?.name || '')) return;
        const box = new THREE.Box3().setFromObject(o), s = box.getSize(new THREE.Vector3());
        const d = [s.x, s.y, s.z].sort((p, q) => p - q);
        if (d[1] <= 3.2 && d[2] <= 40) list.push(box);
      });
      pinMeshes.set(k, list);
    }
    return pinMeshes.get(k);
  };
  const boxOf = k => { if (!partBox.has(k)) partBox.set(k, new THREE.Box3().setFromObject(rootOf(k))); return partBox.get(k); };
  // Where a wire meets a pin, and which way it leaves. A long pin (male header, LED leg, side pin) is met at the tip
  // farthest from its part's centre and the wire leaves along the pin; a flat opening (a female socket's mouth, a pad)
  // is plugged from the side it faces. So jumpers drop into sockets from above and hang off downward pins below.
  const end = (k, pin) => {
    const o = rootOf(k)?.getObjectByName('P__' + pin);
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
  return {
    end, boxOf,
    invalidate(k) { if (k === undefined) { pinMeshes.clear(); partBox.clear(); } else { pinMeshes.delete(k); partBox.delete(k); } },
  };
}

const housing = new THREE.MeshStandardMaterial({ color: '#1c1b1f', roughness: 0.55, metalness: 0.1 });
const gold = new THREE.MeshStandardMaterial({ color: '#d9b25f', roughness: 0.3, metalness: 0.9 });
const UP = new THREE.Vector3(0, 1, 0);

// Draw one wire from pin end ea to pin end eb (results of end()). `boxes` is [[key, Box3]] for every part so the wire
// can arch over what it would cross. Returns { group, mesh, mat }; use disposeWire to remove it.
export function drawWire(scene, { w, i = 0, ea, eb, rad, boxes, boardTop, floor }) {
  const group = new THREE.Group();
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
  const cross = cv => {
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
  group.add(mesh);
  for (const e of [ea, eb]) {
    // a pin that sticks out gets a female housing slipped over its last few mm; a socket gets a male plug:
    // a housing resting on the mouth with a short gold pin going into it
    const h = new THREE.Mesh(new THREE.BoxGeometry(rad * 3.2, plug, rad * 3.2), housing);
    h.position.copy(e.p).addScaledVector(e.dir, e.male ? 0 : plug / 2);
    h.quaternion.setFromUnitVectors(UP, e.dir.clone().normalize());
    group.add(h);
    if (!e.male) {
      const stub = new THREE.Mesh(new THREE.CylinderGeometry(rad * 0.55, rad * 0.55, plug * 0.9, 8), gold);
      stub.position.copy(e.p).addScaledVector(e.dir, -plug * 0.15); stub.quaternion.copy(h.quaternion); group.add(stub);
    }
    const band = new THREE.Mesh(new THREE.CylinderGeometry(rad * 1.25, rad * 1.25, rad * 2, 10), mat);
    band.position.copy(e.p).addScaledVector(e.dir, e.male ? plug / 2 : plug);
    band.quaternion.copy(h.quaternion); group.add(band);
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
    res.quaternion.setFromUnitVectors(UP, dir.normalize());
    group.add(res);
  }
  scene.add(group);
  return { group, mesh, mat, curve };
}

// Remove a wire made by drawWire and free its GPU memory (the shared housing materials stay).
export function disposeWire(wire) {
  wire.group.parent?.remove(wire.group);
  wire.group.traverse(o => { if (o.isMesh && o.geometry) o.geometry.dispose(); });
  wire.mat.dispose();
}
