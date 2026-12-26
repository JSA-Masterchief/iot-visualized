// Makes the 3D models react to a running Sim (sim.js): LED glow, button press, knob turn, servo horn, 7-segment, LCD text.
// host = { THREE, scene, camera, renderer, controls, rootOf(key) } (what wire3d.js and the Circuit Builder's stage provide)
// bindSim3D(sim, host) returns { update(dtMs), dispose(), audio } and also installs click/drag on parts that are interactive.
const TAU3 = Math.PI * 2 / 3;
const LED_RGB = { red: [1, 0.12, 0.06], green: [0.15, 1, 0.25], yellow: [1, 0.8, 0.05], blue: [0.15, 0.35, 1], white: [1, 0.95, 0.85], orange: [1, 0.45, 0.05] };

// HD44780U character generator ROM, code A00 (codes 0x20-0xFF), 5 column bytes per glyph (bit 0 = top row).
// Extracted from the dot positions in Table 4 of the Hitachi HD44780U datasheet, page 17
// (https://www.sparkfun.com/datasheets/LCD/HD44780.pdf); rows below the 8th (5x10 descenders) are dropped.
const FONT_HEX = ['0000000000','00004f0000','0007000700','147f147f14','242a7f2a12','2313086462','3649552250','0005030000','001c224100','0041221c00','14083e0814','08083e0808','0050300000','0808080808','0060600000','2010080402','3e5149453e','00427f4000','4261514946','2141454b31','1814127f10','2745454539','3c4a494930','0301710907','3649494936','064949291e','0036360000','0056360000','0814224100','1414141414','0041221408','0201510906','324979413e','7e1111117e','7f49494936','3e41414122','7f4141221c','7f49494941','7f09090901','3e4149497a','7f0808087f','00417f4100','2040413f01','7f08142241','7f40404040','7f020c027f','7f0408107f','3e4141413e','7f09090906','3e4151215e','7f09192946','4649494931','01017f0101','3f4040403f','1f2040201f','3f4038403f','6314081463','0708700807','6151494543','7f41410000','15167c1615','0041417f00','0402010204','4040404040','0001020400','2054545478','7f48444438','3844444420','384444487f','3854545418','087e090102','0c5252523e','7f08040478','00447d4000','2040443d00','7f10284400','00417f4000','7c04180478','7c08040478','3844444438','7c14141408','081414187c','7c08040408','4854545420','043f444020','3c4040207c','1c2040201c','3c4038403c','4428102844','0c5050503c','4464544c44','0008364100','00007f0000','0041360800','08082a1c08','081c2a0808','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','0000000000','7050700000','00000f0101','4040780000','1020400000','0018180000','0a0a4a2a1e','044434140c','2010780400','18084c4838','44447c4444','4828187c08','087c082818','4048487840','5454547c00','1800584038','0808080808','01413d0907','10087c0201','0e0243221e','42427e4242','22120a7f02','423f02423e','0a0a7f0a0a','084642221e','0403423e02','424242427e','024f221f02','4a4a40201c','4222122a46','023f424a46','064840201e','08464a321e','0a4a3e0908','0e004e201e','04453d0504','007f081000','44241f0404','4042424240','422a122a06','22127b1622','0040201f00','7800020478','3f44444444','024242221e','0402040830','32027f0232','021222520e','002a2a2a40','3824222070','4028102806','0a3e4a4a4a','047f04140c','4042427e40','4a4a4a4a7e','040545251c','0f40201f00','7c007e4030','7e40201008','7e4242427e','0e0242221e','4242402018','0204010200','0705070000','384448304c','2055545578','f854545428','2854544420','fc4040207c','38444c5424','f048444438','38444444fc','20403c0404','0404000e00','000004fd00','0a040a0000','18247e2410','147f544040','7c09050578','3845444538','fc48444438','38444448fc','3c4a4a4a3c','3028102818','5864046458','7c818041fc','6355494141','443c047c44','4529112945','3c404040fc','14147c1412','443c141474','7c141c147c','08082a0808','0000000000','ffffffffff'];
const GLYPH = c => { const i = c - 32; const h = FONT_HEX[i >= 0 && i < FONT_HEX.length ? i : 0]; return [0, 1, 2, 3, 4].map(k => parseInt(h.substr(k * 2, 2), 16)); };

export function bindSim3D(sim, host) {
  const { THREE, scene, camera, renderer, controls } = host;
  const bound = [];                   // { part, root, update(dt) }
  const clones = new Map();
  const matOf = (o, tweak) => { // per-instance copy of a mesh's material
    if (!clones.has(o)) { o.material = o.material.clone(); clones.set(o, o.material); }
    return o.material;
  };
  const meshes = (root, test) => { const out = []; root.traverse(o => { if (o.isMesh && test(o)) out.push(o); }); return out; };
  const nameIs = re => o => re.test(o.name) || re.test(o.material?.name || '');
  const bbox = o => new THREE.Box3().setFromObject(o);
  let glowTex = null;
  const glow = () => {
    if (!glowTex) {
      const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
      const grd = g.createRadialGradient(32, 32, 0, 32, 32, 32); grd.addColorStop(0, 'rgba(255,255,255,1)'); grd.addColorStop(0.25, 'rgba(255,255,255,.55)'); grd.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = grd; g.fillRect(0, 0, 64, 64); glowTex = new THREE.CanvasTexture(c);
    }
    return glowTex;
  };
  const makeGlow = (root, at, size) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow(), color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
    s.scale.set(size, size, 1); s.position.copy(at); s.renderOrder = 10; scene.add(s); s.userData.follow = root; s.userData.local = root.worldToLocal(at.clone());
    return s;
  };
  const followGlows = [];
  const placeGlow = s => { s.position.copy(s.userData.follow.localToWorld(s.userData.local.clone())); };

  // Parts without model-specific 3D code (sim-parts.js): part.vis() -> { glow, level, spin, prop, arm, text } and part.overlay -> { w, h, ver(), draw(g) }.
  // A glow sprite and a floating readout sit above the part, a fan / weight / arm is added on top of it when asked for, a display's canvas lies on its top face.
  const generic = (part, root, size) => {
    const bb = bbox(root), cx = (bb.min.x + bb.max.x) / 2, cz = (bb.min.z + bb.max.z) / 2, span = Math.max(size.x, size.z, 1e-3);
    const topW = new THREE.Vector3(cx, bb.max.y, cz);
    let glowS = null, label = null, lastText = null, prop = null, propKind = null, ov = null, ovVer = -1;
    const mkLabel = () => {
      const cv = document.createElement('canvas'); cv.width = 384; cv.height = 72; const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false })); sp.renderOrder = 12;
      const w = Math.max(span * 2.4, 30); sp.scale.set(w, w * 72 / 384, 1); sp.position.copy(topW).add(new THREE.Vector3(0, w * 0.22 + size.y * 0.1, 0));
      scene.add(sp); sp.userData.follow = root; sp.userData.local = root.worldToLocal(sp.position.clone()); followGlows.push(sp);
      label = { sp, cv, tex, g: cv.getContext('2d') };
    };
    const mkProp = kind => {
      propKind = kind; prop = new THREE.Group();
      const mat = new THREE.MeshStandardMaterial({ color: 0xd8dde4, metalness: 0.2, roughness: 0.5 });
      if (kind === 'fan') { for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(span * 0.36, span * 0.02, span * 0.1), mat); b.position.x = span * 0.19; const arm = new THREE.Group(); arm.rotation.y = i * TAU3; arm.add(b); prop.add(arm); } prop.add(new THREE.Mesh(new THREE.CylinderGeometry(span * 0.05, span * 0.05, span * 0.05, 12), mat)); }
      else if (kind === 'weight') { const m = new THREE.Mesh(new THREE.SphereGeometry(span * 0.09, 12, 8), new THREE.MeshStandardMaterial({ color: 0xff8a3d, roughness: 0.5 })); m.position.x = span * 0.17; const a = new THREE.Mesh(new THREE.BoxGeometry(span * 0.17, span * 0.02, span * 0.02), mat); a.position.x = span * 0.085; prop.add(m, a); }
      else { const a = new THREE.Mesh(new THREE.BoxGeometry(span * 0.5, span * 0.04, span * 0.08), new THREE.MeshStandardMaterial({ color: 0xf2f2f2, roughness: 0.5 })); a.position.x = span * 0.2; prop.add(a); }
      prop.position.copy(topW); prop.position.y += span * 0.06; scene.add(prop); root.attach(prop);
    };
    if (part.overlay) {
      const o = part.overlay, cv = document.createElement('canvas'); cv.width = o.w; cv.height = o.h; const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
      root.updateWorldMatrix(true, true); const lb = bb.clone().applyMatrix4(root.matrixWorld.clone().invert()), ls = lb.getSize(new THREE.Vector3()), lc = lb.getCenter(new THREE.Vector3());
      const along = ls.x >= ls.z ? 'x' : 'z', L = Math.max(ls.x, ls.z) * 0.86, S = Math.min(ls.x, ls.z) * 0.9, k = o.h / o.w;
      let pw = L, ph = L * k; if (ph > S) { ph = S; pw = S / k; }
      const plane = new THREE.Mesh(new THREE.PlaneGeometry(pw, ph), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2 }));
      plane.rotation.x = -Math.PI / 2; if (along === 'z') plane.rotation.z = Math.PI / 2; plane.position.set(lc.x, lb.max.y + 0.06, lc.z); root.add(plane);
      ov = { cv, g: cv.getContext('2d'), tex, o };
    }
    return (dt = 16) => {
      const v = part.vis ? part.vis() : null;
      if (ov && ov.o.ver() !== ovVer) { ovVer = ov.o.ver(); ov.o.draw(ov.g, { glyph: GLYPH }); ov.tex.needsUpdate = true; }
      if (!v) return;
      if (v.glow) { if (!glowS) { glowS = makeGlow(root, topW.clone(), span * 1.6); followGlows.push(glowS); } glowS.material.color.setRGB(...v.glow); glowS.material.opacity = Math.min(1, v.level || 0); glowS.visible = (v.level || 0) > 0.03; }
      if (v.text !== lastText) {
        lastText = v.text;
        if (v.text && !label) mkLabel();
        if (label) { label.sp.visible = !!v.text; if (v.text) { const g = label.g; g.clearRect(0, 0, 384, 72); g.fillStyle = 'rgba(14,16,20,.85)'; g.beginPath(); g.roundRect(2, 6, 380, 60, 14); g.fill(); g.fillStyle = '#ffe3a0'; g.font = '600 30px ui-monospace, Consolas, monospace'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(v.text.length > 26 ? v.text.slice(0, 25) + '…' : v.text, 192, 38); label.tex.needsUpdate = true; } }
      }
      const kind = v.prop || (v.arm != null ? 'arm' : null);
      if (kind && !prop) mkProp(kind);
      if (prop) { if (v.arm != null) prop.rotation.y = (90 - v.arm) * Math.PI / 180; else prop.rotation.y += (v.spin || 0) * dt / 1000; prop.visible = v.arm != null || (v.spin || 0) > 0.05; }
    };
  };

  for (const p0 of [...sim.parts.values()]) {
    const key = p0.key;
    const part = new Proxy({}, { get: (_, k) => sim.parts.get(key)?.[k] });     // survives sim.reset(), which makes new part objects
    const root = host.rootOf(key); if (!root) continue;
    root.updateWorldMatrix(true, true);
    const size = bbox(root).getSize(new THREE.Vector3());
    const b = { part, root, update() {} };
    const id = part.id;

    if (id === 'led-5mm' || id === 'rgb-led') {
      const epoxy = meshes(root, nameIs(/^epoxy/)), dies = meshes(root, nameIs(/^die/));
      const lens = root.getObjectByName('C__lens');
      const at = lens ? lens.getWorldPosition(new THREE.Vector3()) : bbox(root).getCenter(new THREE.Vector3());
      const g = makeGlow(root, at, Math.max(size.x, size.y, size.z) * 1.7); followGlows.push(g);
      const em = epoxy.map(o => matOf(o)), dm = dies.map(o => matOf(o));
      b.update = () => {
        const rgb = id === 'led-5mm' ? LED_RGB[part.state.color].map(x => x * part.state.b) : part.state.rgb.map((v, i) => [[1, .1, .05], [.1, 1, .2], [.1, .25, 1]][i].map(x => x * v)).reduce((s, c) => [s[0] + c[0], s[1] + c[1], s[2] + c[2]]);
        const m = Math.max(...rgb, 1e-3), lvl = Math.min(1, m);
        const col = rgb.map(x => Math.min(1, x / m));
        for (const mat of em) { mat.emissive.setRGB(col[0], col[1], col[2]); mat.emissiveIntensity = lvl * 1.5; if (id === 'led-5mm') { mat.userData.c0 ||= mat.color.clone(); mat.color.copy(mat.userData.c0).multiplyScalar(0.55 + 0.45 * lvl); } if (id === 'rgb-led') { mat.emissiveIntensity = lvl * 0.55; mat.color.setRGB(1 - lvl * (1 - 0.3 * col[0]) * 0.95, 1 - lvl * (1 - 0.3 * col[1]) * 0.95, 1 - lvl * (1 - 0.3 * col[2]) * 0.95); mat.opacity = 0.55; mat.transparent = true; } }
        for (const mat of dm) { mat.emissive.setRGB(col[0], col[1], col[2]); mat.emissiveIntensity = lvl * (id === 'rgb-led' ? 0.9 : 1.6); }
        g.material.color.setRGB(col[0], col[1], col[2]); g.material.opacity = Math.min(1, lvl * (id === 'rgb-led' ? 0.55 : 0.95)); g.visible = lvl > 0.02;
        part.state.over && (g.material.color.setRGB(1, 1, 1));
      };
    } else if (id === 'seven-segment-5161as') {
      const names = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'dp'];
      const segs = names.map(n => root.getObjectByName('seg_' + n)).map(o => o && (matOf(o), o));
      segs.forEach(o => { if (!o) return; o.material.color.set('#3b0f10'); o.material.emissive.set('#ff2418'); o.material.emissiveIntensity = 0; });
      b.update = () => segs.forEach((o, i) => { if (o) o.material.emissiveIntensity = (part.state.seg[i] || 0) * 3.2; });
    } else if (id === 'dc10ewa-bar-graph') {
      const segs = Array.from({ length: 10 }, (_, i) => root.getObjectByName('seg_' + (i + 1))).map(o => o && (matOf(o), o));
      segs.forEach(o => { if (o) { o.material.color.set('#4a1112'); o.material.emissive.set('#ff2418'); o.material.emissiveIntensity = 0; } });
      b.update = () => segs.forEach((o, i) => { if (o) o.material.emissiveIntensity = (part.state.leds[i] || 0) * 3; });
    } else if (id === 'push-button') {
      const plunger = root.getObjectByName('plunger'); const y0 = plunger?.position.y;
      b.update = () => { if (plunger) plunger.position.y = y0 - (part.state.down ? 1.1 : 0); };
      b.pick = true;
    } else if (id === 'potentiometer') {
      const sh = ['shaft', 'shaft_slot'].map(n => root.getObjectByName(n)).filter(Boolean);
      const c = root.getObjectByName('C__shaft')?.getWorldPosition(new THREE.Vector3()) || bbox(root).getCenter(new THREE.Vector3());
      const piv = new THREE.Group(); piv.position.copy(c); scene.add(piv); sh.forEach(o => piv.attach(o));
      // keep the knob attached to the part if the part moves later
      root.attach(piv);
      b.update = () => { piv.rotation.y = (0.5 - part.state.pos) * Math.PI * 1.5; };
      b.pick = true;
    } else if (id === 'servo-sg90') {
      const horn = root.getObjectByName('horn'), shaft = root.getObjectByName('shaft'), c = root.getObjectByName('C__shaft')?.getWorldPosition(new THREE.Vector3());
      const piv = new THREE.Group(); const at = c || bbox(horn).getCenter(new THREE.Vector3()); piv.position.copy(at); scene.add(piv);
      [horn, shaft].filter(Boolean).forEach(o => piv.attach(o)); root.attach(piv);
      let cur = 90;
      b.update = dt => { const d = part.state.angle - cur, step = 500 * dt / 1000; cur += Math.abs(d) <= step ? d : Math.sign(d) * step; piv.rotation.y = (cur - 90) * Math.PI / 180; };
    } else if (id === 'lcd-1602') {
      b.update = lcdVisual(part, root, THREE, scene, bbox, meshes);
    } else if (id === 'rotary-encoder' || id === 'stepper-28byj48') {
      const sh = ['shaft', 'shaft_flats'].map(n => root.getObjectByName(n)).filter(Boolean); if (!sh.length) { bound.push(b); continue; }
      const sb = bbox(sh[0]), ss = sb.getSize(new THREE.Vector3()), ax = ss.x >= ss.y && ss.x >= ss.z ? 'x' : ss.z >= ss.y && ss.z >= ss.x ? 'z' : 'y';
      const piv = new THREE.Group(); piv.position.copy(sb.getCenter(new THREE.Vector3())); scene.add(piv); sh.forEach(o => piv.attach(o)); root.attach(piv);
      const ang = () => (id === 'rotary-encoder' ? part.state.detent * 18 : part.state.deg) * Math.PI / 180;
      const axis = id === 'stepper-28byj48' ? ax : 'y';
      b.update = () => { piv.rotation[axis] = ang(); };
      b.pick = id === 'rotary-encoder';
    } else if (id === 'ws2812b') {
      const cup = root.getObjectByName('cup'), cm = cup && matOf(cup);
      const g = makeGlow(root, bbox(root).getCenter(new THREE.Vector3()), Math.max(size.x, size.y, size.z) * 2.2); followGlows.push(g);
      b.update = () => { const [r, gr, bl] = part.state.rgb, m = Math.max(r, gr, bl, 1e-3), lvl = Math.min(1, m * 1.3);
        if (cm) { cm.emissive.setRGB(r / m, gr / m, bl / m); cm.emissiveIntensity = lvl * 1.6; }
        g.material.color.setRGB(r / m, gr / m, bl / m); g.material.opacity = lvl; g.visible = lvl > 0.03; };
    } else if (id === 'adafruit-oled-128x32-i2c') {
      b.update = oledVisual(part, root, THREE, bbox);
    } else if (id === 'seeed-grove-buzzer') {
      const piezo = root.getObjectByName('piezo');
      if (piezo) { const m0 = piezo.position.y; b.update = () => { piezo.position.y = m0 + (part.state.freq ? (Math.sin(performance.now() / 8) * 0.12) : 0); }; }
    } else if (id === 'dfrobot-pir-motion-sen0018' || id === 'seeed-grove-touch') {
      b.pick = true;
    } else if (part.vis || part.overlay) {
      b.update = generic(part, root, size);
    }
    bound.push(b);
  }

  // ---- click and drag on interactive parts ----
  const ray = new THREE.Raycaster(), ptr = new THREE.Vector2();
  const dom = renderer.domElement;
  const owner = o => { for (const b of bound) { let p = o; while (p) { if (p === b.root) return b; p = p.parent; } } return null; };
  const hit = ev => {
    const r = dom.getBoundingClientRect(); ptr.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ptr, camera);
    const objs = bound.filter(b => b.part.interact).map(b => b.root);
    const h = ray.intersectObjects(objs, true).filter(x => x.object.visible && !(x.object.isSprite))[0];
    return h && owner(h.object);
  };
  let active = null, lastX = 0, lastY = 0;
  const down = ev => {
    if (ev.button !== 0) return;
    const b = hit(ev); if (!b || !b.part.interact) return;
    ev.stopImmediatePropagation(); ev.preventDefault(); active = b; lastX = ev.clientX; lastY = ev.clientY;
    dom.setPointerCapture?.(ev.pointerId); if (controls) controls.enabled = false;
    if (b.part.interact.kind === 'button') b.part.interact.set(true);
  };
  const move = ev => {
    if (active) {
      const it = active.part.interact;
      if (it.kind === 'knob') { it.set(it.get() + ((ev.clientX - lastX) - (ev.clientY - lastY)) / 160); }
      lastX = ev.clientX; lastY = ev.clientY; return;
    }
    const b = hit(ev); dom.style.cursor = b ? (b.part.interact.kind === 'knob' ? 'ew-resize' : 'pointer') : '';
  };
  const up = ev => {
    if (!active) return;
    if (active.part.interact.kind === 'button') active.part.interact.set(false);
    active = null; if (controls) controls.enabled = true; dom.releasePointerCapture?.(ev.pointerId);
  };
  dom.addEventListener('pointerdown', down, true); addEventListener('pointerup', up); dom.addEventListener('pointermove', move);

  return {
    update(dt) { for (const g of followGlows) placeGlow(g); for (const b of bound) b.update(dt); },
    dispose() { dom.removeEventListener('pointerdown', down, true); removeEventListener('pointerup', up); dom.removeEventListener('pointermove', move); followGlows.forEach(g => scene.remove(g)); },
  };
}

// 16x2 dot-matrix text drawn on a canvas that lies over the LCD's glass (cell positions come from the model's own cells)
function lcdVisual(part, root, THREE, scene, bbox, meshes) {
  const cells = meshes(root, o => /^cell/.test(o.name)).sort((p, q) => (+p.name.split('.')[1] || 0) - (+q.name.split('.')[1] || 0));
  if (cells.length < 32) return () => {};
  cells.forEach(o => o.visible = false);                 // the 32 blank cells are replaced by live ones
  const boxes = cells.map(bbox), ctr = boxes.map(b => b.getCenter(new THREE.Vector3()));
  const right = ctr[15].clone().sub(ctr[0]).normalize(), down = ctr[16].clone().sub(ctr[0]).normalize(), up = right.clone().cross(down).normalize();
  const all = new THREE.Box3(); boxes.forEach(b => all.union(b));
  const topY = Math.max(...boxes.map(b => b.max.y));
  const cw = boxes[0].getSize(new THREE.Vector3()), W = ctr[15].distanceTo(ctr[0]) + Math.max(cw.x, cw.z), H = ctr[16].distanceTo(ctr[0]) + Math.max(cw.x, cw.z) * 1.3;
  const pitchX = ctr[15].distanceTo(ctr[0]) / 15, pitchY = ctr[16].distanceTo(ctr[0]);
  const cv = document.createElement('canvas'); cv.width = 16 * 12 + 8; cv.height = 2 * 18 + 8; const g = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(pitchX * 16 + 2, pitchY + pitchX * 1.5), new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2 }));
  const mid = ctr[0].clone().add(ctr[31]).multiplyScalar(0.5); mid.y = topY + 0.25;
  const m = new THREE.Matrix4().makeBasis(right, down.clone().multiplyScalar(-1), up.clone().multiplyScalar(-1));   // plane x = right, plane y = up-on-screen = -down, normal toward the viewer
  plane.quaternion.setFromRotationMatrix(m); plane.position.copy(mid);
  if (plane.getWorldDirection(new THREE.Vector3()).y < 0) plane.rotateX(Math.PI);
  scene.add(plane); root.attach(plane);
  let ver = -1, blinkOn = true;
  return () => {
    const lcd = part.state.lcd, on = lcd.on, key = lcd.version + ':' + (Math.floor(performance.now() / 500) % 2);
    if (key === ver) return; ver = key;
    g.clearRect(0, 0, cv.width, cv.height);
    // backlit panel, dark pixels
    const bl = '#3b86c9'; g.fillStyle = on ? '#2c6aa8' : '#1f3b57'; g.fillRect(0, 0, cv.width, cv.height);
    const px = 2, cellW = 12, cellH = 18, ox = 4, oy = 4;
    for (let row = 0; row < 2; row++) {
      const chars = lcd.line(row);
      for (let c = 0; c < 16; c++) {
        const x0 = ox + c * cellW, y0 = oy + row * cellH;
        g.fillStyle = on ? '#2a5f98' : '#1f3b57'; g.fillRect(x0, y0, cellW - 1, cellH - 2);
        if (!on) continue;
        const code = chars[c];
        let cols;
        if (code < 8) { const base = code * 8; cols = [0, 1, 2, 3, 4].map(k => { let v = 0; for (let r = 0; r < 8; r++) if (lcd.cgram[base + r] >> (4 - k) & 1) v |= 1 << r; return v; }); }
        else cols = GLYPH(code);
        g.fillStyle = '#eaf4ff';
        for (let k = 0; k < 5; k++) for (let r = 0; r < 8; r++) if (cols[k] >> r & 1) g.fillRect(x0 + 1 + k * 2, y0 + 1 + r * 2, 1.6, 1.6);
      }
    }
    tex.needsUpdate = true;
  };
}

// SSD1306 OLED: the framebuffer drawn on a plane lying on the module's active area (white pixels on black)
function oledVisual(part, root, THREE, bbox) {
  const act = root.getObjectByName('active') || root.getObjectByName('glass'); if (!act) return () => {};
  root.updateWorldMatrix(true, true);
  const inv = root.matrixWorld.clone().invert(), bb = bbox(act).applyMatrix4(inv), size = bb.getSize(new THREE.Vector3()), c = bb.getCenter(new THREE.Vector3());
  const along = size.x >= size.z ? 'x' : 'z', W = Math.max(size.x, size.z), H = Math.min(size.x, size.z);
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const g = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2 }));
  plane.rotation.x = -Math.PI / 2; if (along === 'z') plane.rotation.z = Math.PI / 2;
  plane.position.set(c.x, bb.max.y + 0.05, c.z); root.add(plane);
  let ver = -1;
  return () => {
    const d = part.state.oled, key = d.version; if (key === ver) return; ver = key;
    g.fillStyle = '#05070a'; g.fillRect(0, 0, 512, 128);
    if (!d.on) { tex.needsUpdate = true; return; }
    const lum = 90 + Math.round(d.contrast / 255 * 165); g.fillStyle = `rgb(${lum},${lum + 5},${Math.min(255, lum + 25)})`;
    for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) if (d.pixel(x, y)) g.fillRect(x * 4, y * 4, 3.4, 3.4);
    tex.needsUpdate = true;
  };
}
