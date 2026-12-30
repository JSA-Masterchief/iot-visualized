// Shared 3D viewer. Everything it says comes from the component's component.json;
// the model only supplies positions (P__<pin> and C__<part> anchors).
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';   // models are EXT_meshopt_compression (tools/compress_models.mjs)
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export const KIND = {
  power:   ['#c9a45c', 'Power'],
  gnd:     ['#6d695f', 'Ground'],
  gpio:    ['#8fb8a8', 'GPIO'],
  analog:  ['#9fc6e0', 'Analog'],
  input:   ['#7aa2d6', 'Input only'],
  strap:   ['#d98b4f', 'Boot strapping'],
  flash:   ['#c9644c', 'Flash: do not use'],
  uart:    ['#b59bd6', 'USB serial'],
  ctl:     ['#ece7dd', 'Reset / enable'],
  sig_in:  ['#8fb8a8', 'Signal in'],
  sig_out: ['#e2c387', 'Signal out'],
  io:      ['#9fd0b8', 'Data (both ways)'],
  nc:      ['#3d3a35', 'Not connected'],
  lead:    ['#b9b2a6', 'Lead'],
  anode:   ['#e2876b', 'Anode (+)'],
  cathode: ['#7d8aa0', 'Cathode (-)'],
};

// Labels for pincaps.json capabilities (same names as tools/build_site.py CAP_NAMES).
const CAPS = { adc: 'ADC', adc1: 'ADC1', adc2: 'ADC2', dac: 'DAC', pwm: 'PWM', touch: 'Touch', interrupt: 'Interrupt',
  wake: 'Wake', rtc: 'RTC', i2c_sda: 'I2C SDA', i2c_scl: 'I2C SCL', spi_sck: 'SPI SCK', spi_mosi: 'SPI MOSI',
  spi_miso: 'SPI MISO', spi_cs: 'SPI CS', uart_tx: 'UART TX', uart_rx: 'UART RX', i2s: 'I2S', can_tx: 'CAN TX',
  can_rx: 'CAN RX', usb_dp: 'USB D+', usb_dm: 'USB D-', jtag: 'JTAG', swd: 'SWD', led: 'LED', rgb_led: 'RGB LED',
  button: 'Button', strap: 'Strapping', flash: 'Flash', psram: 'PSRAM', input_only: 'Input only', output_only: 'Output only' };

const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export function pinHTML(p) {
  const [col, label] = KIND[p.kind];
  return `<div class="t"><span style="color:${col}">●</span> ${esc(label)}</div><h2>${esc(p.name)}</h2>` +
    `<p class="${p.warn ? 'warn' : ''}">${esc(p.text)}</p>` +
    (p.capnote ? `<p class="capnote">${esc(p.capnote)}</p>` : '') +
    (p.traps || []).filter(t => t.sev !== 'info').map(t => `<p class="trapnote ${t.sev}"><b>${esc(t.title)}.</b> ${esc(t.text)} <i>${esc(t.ref)}</i></p>`).join('') +
    `<div class="tg">${(p.tags || []).map(t => `<span class="tag">${esc(t)}</span>`).join(' ')}` +
    `${(p.caps || []).map(t => `<span class="tag cap">${esc(CAPS[t] || t)}</span>`).join(' ')}</div>`;
}
export function partHTML(part, n) {
  return `<div class="t">Part ${n}</div><h2>${esc(part.name)}</h2><p>${esc(part.text)}</p>`;
}

export function mountViewer({ el, labelsEl, infoEl, legendEl, data, modelUrl, thumb = false, onSelect }) {
  const Q = new URLSearchParams(location.search);
  const clear = thumb && Q.has('clear');           // transparent background, no floor (for sprite frames)
  const yaw = THREE.MathUtils.degToRad(+(Q.get('yaw') || 0));
  const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: thumb, alpha: clear });
  if (clear) r.setClearColor(0x000000, 0);
  r.setPixelRatio(Math.min(devicePixelRatio, 2));
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
  el.appendChild(r.domElement);
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.04).texture;
  const key = new THREE.DirectionalLight('#ffe7c2', 1.4); key.position.set(30, 60, 40); scene.add(key);
  const rim = new THREE.DirectionalLight('#c9a45c', 1.2); rim.position.set(-40, 20, -50); scene.add(rim);
  const cam = new THREE.PerspectiveCamera(30, 1, 0.5, 2000);
  const ctl = new OrbitControls(cam, r.domElement);
  ctl.enableDamping = true; ctl.dampingFactor = 0.08;
  if (thumb) { ctl.autoRotate = false; }

  const tags = [];
  const byPin = new Map();
  let hidden = new Set();
  let selected = null;

  function select(tag, scroll) {
    selected = tag;
    tags.forEach(t => t.el.classList.toggle('on', t === tag));
    if (!tag) return;
    infoEl.innerHTML = tag.pin ? pinHTML(tag.pin) : partHTML(tag.part, tag.n);
    if (onSelect) onSelect(tag.pin ? tag.pin.id : null, scroll);
  }

  function resize() {
    const w = el.clientWidth, h = el.clientHeight;
    r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(el); resize();

  const ready = new Promise(resolve => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).load(modelUrl, g => {
    const m = g.scene; scene.add(m);
    // frame the model: data.camera gives the viewing direction, the size sets the distance
    const box = new THREE.Box3().setFromObject(m), size = box.getSize(new THREE.Vector3()), mid = box.getCenter(new THREE.Vector3());
    const dir = new THREE.Vector3(...(data.camera || [1, 1.4, 1.2])).normalize().applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw);
    const radius = size.length() / 2;
    // fit both ways: on a tall phone screen the horizontal field of view is the tight one
    const vf = THREE.MathUtils.degToRad(cam.fov / 2), hf = Math.atan(Math.tan(vf) * cam.aspect);
    const dist = radius / Math.sin(Math.min(vf, hf)) * (thumb ? 1.02 : 1.12);
    ctl.target.copy(mid); cam.position.copy(mid).addScaledVector(dir, dist);
    ctl.minDistance = dist * 0.35; ctl.maxDistance = dist * 2.6; ctl.update();
    const floorY = box.min.y - 0.5;
    const disc = new THREE.Mesh(new THREE.CircleGeometry(radius * 1.5, 96), new THREE.MeshBasicMaterial({ color: '#c9a45c', transparent: true, opacity: .045 }));
    disc.rotation.x = -Math.PI / 2; disc.position.set(mid.x, floorY, mid.z); if (!clear) scene.add(disc);
    const ring = new THREE.Mesh(new THREE.RingGeometry(radius * 1.05, radius * 1.05 + 0.3, 160), new THREE.MeshBasicMaterial({ color: '#c9a45c', transparent: true, opacity: .32 }));
    ring.rotation.x = -Math.PI / 2; ring.position.set(mid.x, floorY + 0.05, mid.z); if (!clear) scene.add(ring);

    const pins = new Map(data.pins.map(p => [p.id, p]));
    const parts = new Map(data.parts.map((p, i) => [p.id, [p, i + 1]]));
    m.traverse(o => {
      if (!o.name) return;
      if (o.name.startsWith('P__')) {
        const p = pins.get(o.name.slice(3)); if (!p) return;
        const e = document.createElement('button'); e.className = 'pl'; e.type = 'button';
        e.innerHTML = `<i style="background:${KIND[p.kind][0]}"></i>${esc(p.name)}`;
        e.setAttribute('aria-label', `${p.name}: ${KIND[p.kind][1]}`);
        const t = { o, el: e, pin: p };
        e.onmouseenter = () => select(t, false); e.onclick = () => select(t, true);
        labelsEl.appendChild(e); tags.push(t); byPin.set(p.id, t);
      } else if (o.name.startsWith('C__')) {
        const hit = parts.get(o.name.slice(3)); if (!hit) return;
        const [part, n] = hit;
        const e = document.createElement('button'); e.className = 'cl'; e.type = 'button'; e.textContent = n;
        e.setAttribute('aria-label', part.name);
        const t = { o, el: e, part, n };
        e.onmouseenter = () => select(t, false); e.onclick = () => select(t, true);
        labelsEl.appendChild(e); tags.push(t);
      }
    });

    if (legendEl) {
      const used = [...new Set(data.pins.map(p => p.kind))];
      legendEl.innerHTML = used.map(k => `<button type="button" aria-pressed="true" data-k="${k}"><i style="background:${KIND[k][0]}"></i>${KIND[k][1]}</button>`).join('');
      legendEl.querySelectorAll('button').forEach(b => b.onclick = () => {
        const k = b.dataset.k, on = b.getAttribute('aria-pressed') === 'true';
        b.setAttribute('aria-pressed', String(!on));
        on ? hidden.add(k) : hidden.delete(k);
        tags.forEach(t => t.pin && t.el.classList.toggle('dim', hidden.has(t.pin.kind)));
      });
    }
    if (data.effect === 'ultrasonic' && !thumb) effects.push(ultrasonic(scene, m));
    resolve();
  }));

  // Keep dense boards readable: place pin labels front to back, and any label that would overlap one already
  // placed collapses to its coloured dot (still tappable). The selected pin always keeps its full label.
  function declutter() {
    const placed = [];
    const order = tags.filter(t => t.pin).sort((a, b) => (b.el.classList.contains('on') - a.el.classList.contains('on')) || (a.z - b.z));
    for (const t of order) {
      if (!t.w) { t.w = t.el.offsetWidth || 60; t.h = t.el.offsetHeight || 16; }
      const box = [t.x - t.w / 2 - 2, t.y - t.h / 2 - 1, t.x + t.w / 2 + 2, t.y + t.h / 2 + 1];
      const hit = !t.el.classList.contains('on') && placed.some(b => box[0] < b[2] && box[2] > b[0] && box[1] < b[3] && box[3] > b[1]);
      t.el.classList.toggle('dot', hit);
      if (!hit) placed.push(box);
    }
  }

  const effects = [];
  const v = new THREE.Vector3();
  const clock = new THREE.Clock();
  let frames = 0;
  (function loop() {
    const dt = clock.getDelta();
    ctl.update();
    effects.forEach(f => f.tick(dt));
    r.render(scene, cam);
    const w = el.clientWidth, h = el.clientHeight;
    for (const t of tags) {
      t.o.getWorldPosition(v); v.project(cam);
      const behind = v.z > 1;
      t.x = (v.x * .5 + .5) * w; t.y = (-v.y * .5 + .5) * h; t.z = v.z;
      t.el.style.transform = `translate(${t.x}px,${t.y}px) translate(-50%,-50%)`;
      t.el.style.visibility = behind ? 'hidden' : '';
    }
    if (frames % 6 === 0) declutter();
    if (++frames === 30) document.title = thumb ? 'ready' : document.title;
    requestAnimationFrame(loop);
  })();

  return {
    ready,
    selectPin(id, scroll = false) { const t = byPin.get(id); if (t) select(t, scroll); },
    effects,
  };
}

// HC-SR04: a burst leaves the transmitter, reflects off a wall, and returns to the receiver.
function ultrasonic(scene, model) {
  const tx = model.getObjectByName('C__tx'), rx = model.getObjectByName('C__rx');
  const a = tx.getWorldPosition(new THREE.Vector3()), b = rx.getWorldPosition(new THREE.Vector3());
  const wallY = a.y + 46;
  const group = new THREE.Group(); scene.add(group);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(70, 26), new THREE.MeshBasicMaterial({ color: '#ece7dd', transparent: true, opacity: .06, side: THREE.DoubleSide }));
  wall.rotation.x = -Math.PI / 2; wall.position.set((a.x + b.x) / 2, wallY, a.z); group.add(wall);
  const edge = new THREE.LineSegments(new THREE.EdgesGeometry(wall.geometry), new THREE.LineBasicMaterial({ color: '#c9a45c', transparent: true, opacity: .35 }));
  edge.rotation.copy(wall.rotation); edge.position.copy(wall.position); group.add(edge);
  const rings = [];
  for (let i = 0; i < 8; i++) {
    const mesh = new THREE.Mesh(new THREE.RingGeometry(0.9, 1, 64), new THREE.MeshBasicMaterial({ color: '#e2c387', transparent: true, opacity: 0, side: THREE.DoubleSide }));
    mesh.rotation.x = -Math.PI / 2; group.add(mesh); rings.push(mesh);
  }
  let t = 0; const T = 2.6;
  return {
    group, on: true,
    tick(dt) {
      group.visible = this.on; if (!this.on) return;
      t = (t + dt) % T;
      rings.forEach((m, i) => {
        const s = (t - i * 0.05);              // 8 cycles leave one after another
        const u = s / 1.6;                     // 0..1 is the whole trip
        if (u < 0 || u > 1) { m.material.opacity = 0; return; }
        const up = u < 0.5, k = up ? u * 2 : (u - 0.5) * 2;
        const from = up ? a : new THREE.Vector3((a.x + b.x) / 2, wallY, a.z), to = up ? new THREE.Vector3((a.x + b.x) / 2, wallY, a.z) : b;
        const p = from.clone().lerp(to, k);
        if (up) p.x = a.x + (p.x - a.x) * 0.35;
        m.position.copy(p);
        const rad = up ? 6 + k * 16 : 22 - k * 15;
        m.scale.setScalar(rad);
        m.material.color.set(up ? '#e2c387' : '#8fb8a8');
        m.material.opacity = (up ? 0.55 : 0.4) * (1 - Math.abs(k - 0.5) * 0.8);
      });
    },
  };
}
