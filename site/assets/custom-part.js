// 3D stand-in for a custom part (builder-core.js customRecord): a coloured box, an optional picture on its top face, and a header pin per pin.
// Each pin is a thin upright post with a P__<pin id> anchor above it, the same convention the real models use, so wiring and pin picking work unchanged.
import * as THREE from 'three';

export function layoutCustom(rec) {
  const n = rec.pins.length, perRow = n > 10 ? Math.ceil(n / 2) : n, rows = n > 10 ? 2 : 1, pitch = 2.54;
  const w = Math.max(rec.size[0], pitch * (perRow - 1) + 5), d = Math.max(rec.size[1], rows === 2 ? 9 : 5), h = rec.size[2];
  return { w, d, h, perRow, rows, pitch };
}
export function buildCustomModel(rec) {
  const g = new THREE.Group(), { w, d, h, perRow, rows, pitch } = layoutCustom(rec);
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ color: rec.color || '#3a6ea5', roughness: 0.6, metalness: 0.05 }));
  body.name = 'body'; body.position.y = h / 2; g.add(body);
  if (rec.image) {
    const tex = new THREE.TextureLoader().load(rec.image); tex.colorSpace = THREE.SRGBColorSpace;
    const top = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.94, d * 0.94), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.7 }));
    top.name = 'silk_image'; top.rotation.x = -Math.PI / 2; top.position.y = h + 0.03; g.add(top);
  }
  const gold = new THREE.MeshStandardMaterial({ color: '#d9b25f', roughness: 0.3, metalness: 0.9 });
  rec.pins.forEach((p, i) => {
    const row = rows === 2 ? (i < perRow ? 0 : 1) : 0, k = rows === 2 && row ? i - perRow : i;
    const x = (k - (perRow - 1) / 2) * pitch, z = rows === 2 ? (row ? d / 2 - 1.6 : -d / 2 + 1.6) : 0;
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 6, 8), gold);
    post.name = 'pin_' + p.id; post.position.set(x, h + 3 - 0.5, z); g.add(post);
    const a = new THREE.Object3D(); a.name = 'P__' + p.id; a.position.set(x, h + 6.5 + (i % 2) * 2.4, z); g.add(a);
  });
  return g;
}
