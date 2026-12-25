// The same wiring rules the build uses (tools/check.py check_wire and tools/build_site.py compat), in the browser.
// Keep this file in step with those two functions: tests/test_rules_js.py compares them on every build.

const fmt = v => (Math.round(v * 100) / 100).toString();

// Problems with wiring a part's pin `spin` to a board's pin `bpin`. `w` may carry {via, tie, supply_v}.
export function checkWire(src, spin, board, bpin, w = {}) {
  const out = [];
  const sk = spin.kind, bk = bpin.kind;
  const bname = `${board.name} ${bpin.name}`;
  const via = w.via;
  if (w.tie) {
    if (sk === 'sig_in' && (bk === 'gnd' || bk === 'power')) return out;
    out.push(`'tie' is only for tying an input pin to GND or a supply, not ${spin.name} to ${bname}`);
    return out;
  }
  if (sk === 'anode') {
    if (bk === 'power' && !via) out.push(`${spin.name} straight onto ${bname} has nothing limiting the current; add a series resistor`);
    else if (['gpio', 'analog', 'strap'].includes(bk) && !via) out.push(`an LED on ${bname} with no series resistor draws more than the pin can give; add one`);
    else if (['gnd', 'flash', 'uart', 'nc', 'input'].includes(bk)) out.push(`${spin.name} (anode) cannot be driven from ${bname}`);
    return out;
  }
  if (sk === 'power' && !spin.accepts) {
    const v = spin.volts || 0;
    if (bk === 'power') {
      if (!bpin.accepts) out.push(`${spin.name} supplies ${v} V but ${bname} is also a supply; never tie two supplies together`);
      else if (!(bpin.accepts[0] <= v && v <= bpin.accepts[1])) out.push(`${spin.name} supplies ${v} V but ${bname} accepts ${bpin.accepts[0]}-${bpin.accepts[1]} V`);
    } else if (bk === 'analog' || bk === 'gpio') {
      if (v > board.max_input_v && !via) out.push(`${spin.name} is ${v} V, above ${board.name}'s ${board.max_input_v} V input limit; use a divider`);
    } else out.push(`${spin.name} is a supply and cannot go to ${bname}`);
    return out;
  }
  if (sk === 'power') {
    const [lo, hi] = spin.accepts;
    if (bk !== 'power') out.push(`${spin.name} is a power input but ${bname} is not a power pin`);
    else if (!(lo <= bpin.volts && bpin.volts <= hi)) out.push(`${spin.name} accepts ${lo}-${hi} V but ${bname} supplies ${bpin.volts} V`);
  } else if (sk === 'gnd') {
    if (bk !== 'gnd') out.push(`${spin.name} is ground but ${bname} is not`);
  } else if (sk === 'nc') {
    out.push(`${spin.name} is not connected on this part; do not wire it`);
  } else if (sk === 'cathode') {
    if (!['gnd', 'gpio', 'analog', 'strap'].includes(bk)) out.push(`${spin.name} (cathode) goes to ground or a pin that sinks current, not ${bname}`);
  } else if (sk === 'lead') {
    if (['flash', 'uart', 'nc'].includes(bk)) out.push(`${bname} is a ${bk} pin; leave it alone`);
  } else {
    if (bk === 'power' && via && /\d\s*[kKmM]?\s*(ohm|Ω)/i.test(String(via))) {
      // a pull-up: the line idles at that rail's voltage, so the rail must be safe for the board's inputs
      if ((bpin.volts || 0) > board.max_input_v)
        out.push(`a pull-up to ${bname} (${bpin.volts} V) lifts ${spin.name} above ${board.name}'s ${board.max_input_v} V input limit; pull up to the 3.3 V rail instead`);
      return out;
    }
    if (['power', 'gnd', 'nc', 'flash', 'ctl'].includes(bk)) out.push(`${spin.name} is a signal but ${bname} is a ${bk} pin`);
    if ((sk === 'sig_in' || sk === 'io') && bk === 'input') out.push(`${spin.name} must be driven, but ${bname} is input-only`);
    let drives = spin.drives_v || 0;
    if (drives === 'vcc') {
      if ('supply_v' in w && w.supply_v == null && !via && (sk === 'sig_out' || sk === 'io'))
        out.push(`${spin.name} swings to the part's own supply, but no supply pin is wired to ${board.name}, so its level is unknown`);
      drives = w.supply_v || 0;
    }
    if ((sk === 'sig_out' || sk === 'io') && drives > board.max_input_v) out.push(`${spin.name} outputs ${drives} V, above ${board.name}'s ${board.max_input_v} V input limit`);
    const need = spin.min_high_v || 0;
    if ((sk === 'sig_in' || sk === 'io') && need > (board.logic_v || 0)) out.push(`${spin.name} needs at least ${need} V for a high, ${board.name} only gives ${board.logic_v} V`);
    if (bk === 'uart') out.push(`${bname} is the USB serial line; wiring a module there breaks uploads`);
  }
  return out;
}

// Can `part` be connected to `board` directly? Returns {probs, notes, supply}: the same answer as each part page.
export function compat(part, board) {
  const probs = [], notes = [];
  const supplies = (lo, hi) => board.pins.filter(bp => bp.kind === 'power' && lo <= (bp.volts ?? -1) && (bp.volts ?? -1) <= hi && bp.id !== 'IOREF');
  let supply = null;
  for (const p of part.pins) if (p.kind === 'power' && p.accepts) {
    const ok = supplies(...p.accepts);
    supply = ok.length ? Math.min(...ok.map(b => b.volts)) : null;
  }
  for (const p of part.pins) {
    if (p.kind === 'power' && p.accepts) {
      const [lo, hi] = p.accepts, ok = supplies(lo, hi);
      if (ok.length) notes.push(`${p.name} from ${ok[0].name}`);
      else probs.push(`${p.name} needs ${lo}-${hi} V; ${board.name} has no supply pin in that range`);
    } else if ((p.kind === 'sig_out' || p.kind === 'io') && (p.drives_v === 'vcc' ? (supply || 0) : (p.drives_v || 0)) > board.max_input_v) {
      const d = p.drives_v === 'vcc' ? supply : p.drives_v;
      probs.push(`${p.name} outputs ${fmt(d)} V, above ${board.name}'s ${fmt(board.max_input_v)} V limit: add a voltage divider or level shifter`);
    } else if ((p.kind === 'sig_in' || p.kind === 'io') && (p.min_high_v || 0) > (board.logic_v || 0)) {
      probs.push(`${p.name} needs ${fmt(p.min_high_v)} V for a high; ${board.name} gives ${fmt(board.logic_v)} V`);
    }
  }
  return { probs, notes, supply };
}
