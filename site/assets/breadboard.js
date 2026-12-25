// Solderless breadboards for the Circuit Builder: layout of the holes, which holes are joined inside the board, and the
// part records the builder adds to its catalog. No DOM and no 3D here (builder3d.js draws the model from this layout).
//
// The two boards are generic: a 2.54 mm pitch grid like the common 830 and 400 tie-point boards. Rows a-e of a column
// are joined, rows f-j of the same column are joined, the centre channel separates the two halves, and each of the four
// power rails is one strip along the whole board (some real boards split the rails in the middle; these do not).

export const PITCH = 2.54;
const ROWS_TOP = ['a', 'b', 'c', 'd', 'e'], ROWS_BOT = ['f', 'g', 'h', 'i', 'j'];

export const BB_KINDS = {
  'breadboard-full': { name: 'Breadboard, full size (830 holes)', cols: 63, rail: 50, len: 165.1, wid: 54.6, h: 8.5 },
  'breadboard-half': { name: 'Breadboard, half size (400 holes)', cols: 30, rail: 25, len: 82.5, wid: 54.6, h: 8.5 },
};
export const isBreadboardId = id => Object.prototype.hasOwnProperty.call(BB_KINDS, id);
export const isBreadboard = part => !!part && isBreadboardId(part.id);

const layouts = new Map();
// { holes: Map(id -> [x, z]), strip: Map(id -> stripId), ... } in the board's own frame: x along the length, z across, centred on 0
export function layout(id) {
  if (layouts.has(id)) return layouts.get(id);
  const K = BB_KINDS[id], holes = new Map(), strip = new Map(), order = [];
  const add = (hid, x, z, s) => { holes.set(hid, [x, z]); strip.set(hid, s); order.push(hid); };
  for (let c = 1; c <= K.cols; c++) {
    const x = (c - (K.cols + 1) / 2) * PITCH;
    ROWS_TOP.forEach((r, i) => add(`${r}${c}`, x, -(PITCH * 5.5 - i * PITCH) + PITCH * 0, `${c}L`));
    ROWS_BOT.forEach((r, i) => add(`${r}${c}`, x, PITCH * 1.5 + i * PITCH, `${c}R`));
  }
  // rails: groups of five holes with a gap, centred on the board; two rails along each long edge
  const slots = K.rail + Math.floor((K.rail - 1) / 5);
  const rails = [['T+', -21.59], ['T-', -19.05], ['B-', 19.05], ['B+', 21.59]];
  for (const [name, z] of rails) {
    for (let k = 0; k < K.rail; k++) add(`${name}${k + 1}`, (k + Math.floor(k / 5) - (slots - 1) / 2) * PITCH, z, name);
  }
  const L = { id, K, holes, strip, order, rails };
  layouts.set(id, L);
  return L;
}

// The part record the builder's catalog and checks work with (same shape as api/parts/<id>.json "part").
export function partRecord(id) {
  const L = layout(id), K = BB_KINDS[id];
  const pins = L.order.map(hid => ({
    id: hid, name: hid, kind: 'hole', strip: L.strip.get(hid), tags: [],
    text: /^[TB]/.test(hid) ? `Power rail ${L.strip.get(hid)}: every hole of this row is joined along the whole board.`
      : `Column ${hid.slice(1)}, rows ${/[a-e]/.test(hid[0]) ? 'a to e' : 'f to j'}: these five holes are joined inside the board.`,
  }));
  return { id, name: K.name, category: 'breadboard', summary: 'A solderless breadboard: plug parts into the holes or wire to them, and the holes in a strip are joined.', pins, specs: [], interfaces: [], code: {} };
}
export const catalogMeta = id => { const K = BB_KINDS[id]; return { id, name: K.name, category: 'breadboard', summary: 'Generic solderless breadboard, 2.54 mm pitch.', pins: layout(id).order.length, virtual: true }; };

// strip key for a hole, e.g. "12L" or "T+": holes with the same key on the same board are one net
export const stripOf = (id, hole) => layout(id).strip.get(hole) ?? null;
