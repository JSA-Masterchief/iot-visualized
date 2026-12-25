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

// Problems with joining pin a of one part directly to pin b of another part (tools/check.py check_link).
// va / vb: each part's own supply voltage, or null when unknown.
export function checkLink(a, b, w = {}, va = null, vb = null) {
  const out = [];
  const ka = a.kind, kb = b.kind;
  if (ka === 'nc' || kb === 'nc') out.push('a not-connected pin is wired');
  if ((ka === 'gnd') !== (kb === 'gnd')) out.push(`${a.name} and ${b.name}: ground may only join ground`);
  if (ka === 'sig_out' && kb === 'sig_out') out.push(`two outputs (${a.name}, ${b.name}) are tied together`);
  for (const [src, dst] of [[a, b], [b, a]]) {
    if (src.kind === 'anode' || dst.kind === 'anode') {
      const other = src.kind === 'anode' ? dst : src;
      if ((other.kind === 'sig_out' || other.kind === 'power') && !w.via) out.push(`an LED anode driven from ${other.name} needs a series resistor ('via')`);
      break;
    }
  }
  for (const [src, dst, vs] of [[a, b, va], [b, a, vb]]) {
    if ((src.kind === 'sig_out' || src.kind === 'io') && (dst.kind === 'sig_in' || dst.kind === 'io')) {
      let drives = src.drives_v || 0;
      if (drives === 'vcc') drives = vs || 0;
      const need = dst.min_high_v || 0;
      if (need && drives && drives < need && !w.via) out.push(`${src.name} gives ${drives} V for a high, but ${dst.name} needs ${need} V`);
    }
    if (src.kind === 'power' && 'volts' in src && dst.kind === 'power' && 'accepts' in dst) {
      const [lo, hi] = dst.accepts;
      if (!(lo <= src.volts && src.volts <= hi)) out.push(`${src.name} supplies ${src.volts} V but ${dst.name} accepts ${lo}-${hi} V`);
    }
  }
  return out;
}

// Advice (never an error) from the chip-level facts on a board pin (bpin.traps, data/chips + tools/chipfacts.py):
// strapping pins, flash pins, USB pins, input-only pins, ADC2 with Wi-Fi. Same answers as pin_advice() in tools/check.py.
const SIGNAL_KINDS = ['sig_in', 'sig_out', 'io', 'anode', 'cathode', 'lead'];
export function pinAdvice(spin, board, bpin, w = {}) {
  const out = [];
  const sk = spin.kind;
  if (w.tie || !SIGNAL_KINDS.includes(sk)) return out;
  const bname = `${board.name} ${bpin.name}`;
  const analog = String(spin.text || '').toLowerCase().includes('analog');
  const wifi = (board.interfaces || []).includes('Wi-Fi');
  const sig = SIGNAL_KINDS.includes(sk);
  for (const t of bpin.traps || []) {
    const k = t.kind;
    if (k === 'strap' && sig) out.push(`${bname} is a boot-strapping pin (${t.title}): what ${spin.name} does to it at reset can change how the board boots`);
    else if (k === 'flash') out.push(`${bname} is wired to the flash (${t.title}); do not connect ${spin.name} to it`);
    else if (k === 'usb' && sig) out.push(`${bname} is a USB data pin; using it for ${spin.name} takes it away from USB`);
    else if ((k === 'input_only' || k === 'analog_only') && ['sig_in', 'io', 'anode', 'cathode'].includes(sk) && bpin.kind !== 'input')
      out.push(`${bname} is input-only (${t.title}); it cannot drive ${spin.name}`);
    else if (k === 'adc_wifi' && analog && wifi) out.push(`${bname} is on ADC2, which Wi-Fi also uses: reading ${spin.name} with analogRead can fail while Wi-Fi is on`);
    else if (k === 'adc_unstable' && analog) out.push(`${bname} is on ADC2, whose results are not stable on this chip: use an ADC1 pin for ${spin.name}`);
  }
  return out;
}

// ---------- net-level rules ----------
// Rules that need the whole net (every pin joined together), not one wire. tools/check.py net_rules() gives the same
// answers on the same input (tests/test_rules_js.py compares them). One net:
//   { name, volts, members: [{ label, part: {id, name, category, interfaces, logic_v, max_input_v, specs}, pin }], pullupV: [volts] }
// pullupV: the supply voltages reached through a resistor from this net (the caller works that out: a resistor on a wire
// or a resistor part). Returns [{ sev: 'error'|'warn'|'info', msg }]. Where the data has no figure, the answer says so
// instead of guessing.
const HEX = /0x[0-9a-f]{2}/gi;
// I2C address of a part from its specs ("0x3C (product page)", "0x70 to 0x77 with the jumpers"):
// { addr: [numbers], fixed: bool } or null when the data has none.
export function i2cAddress(specs) {
  const row = (specs || []).find(([k]) => /address/i.test(k) && !/(mac|ip|bluetooth|ble|memory|register)/i.test(k));
  if (!row) return null;
  const toks = String(row[1]).match(HEX);
  if (!toks) return null;
  const addr = [...new Set(toks.map(t => parseInt(t, 16)))];
  const flex = /\bto\b|jumper|solder|addr\b|sdo|a0|a1|selectable|set by|up to|\bor\b|;/i.test(String(row[1])) || addr.length > 1;
  return { addr, fixed: !flex };
}
const CURRENT_LABELS = ['operating current', 'working current', 'active current', 'supply current', 'current draw', 'current'];
// Typical/stated current of a part in mA from its specs, { ma, max: bool } or null.
export function partCurrent(specs) {
  for (const lab of CURRENT_LABELS) {
    const row = (specs || []).find(([k]) => k.toLowerCase() === lab);
    if (!row) continue;
    const m = /(\d+(?:\.\d+)?)\s*(ua|µa|microamp\w*|ma|a)\b/i.exec(String(row[1]));
    if (!m) continue;
    const u = m[2].toLowerCase();
    const ma = parseFloat(m[1]) * (u === 'a' ? 1000 : u === 'ma' ? 1 : 0.001);
    return { ma: Math.round(ma * 1000) / 1000, max: /max|up to|peak|below|less than|or less/i.test(String(row[1])) };
  }
  return null;
}
// What a supply pin says it can give, in mA, from its text ("up to 500 mA", "only about 50 mA", "500 mA peak"); null if none.
export function supplyLimit(text) {
  const m = /(?:up to|about|only about|only|under|max(?:imum)?|can supply|supplies|gives?|provides?)\s+(?:of\s+)?~?(\d+(?:\.\d+)?)\s*(mA|A)\b|(\d+(?:\.\d+)?)\s*(mA|A)\s+(?:peak|max|maximum)\b/i.exec(String(text || ''));
  if (!m) return null;
  const v = parseFloat(m[1] ?? m[3]), u = (m[2] ?? m[4]).toLowerCase();
  return u === 'a' ? v * 1000 : v;
}
// 'sda' | 'scl' | null for a pin (name first, then the words in its text and tags)
export function i2cRole(pin) {
  const nm = String(pin.name || '').trim();
  if (/^sda\d*$/i.test(nm)) return 'sda';
  if (/^scl\d*$/i.test(nm)) return 'scl';
  const t = `${pin.text || ''} ${(pin.tags || []).join(' ')}`;
  const d = /\bSDA\b/.test(t), c = /\bSCL\b/.test(t);
  return d && !c ? 'sda' : c && !d ? 'scl' : null;
}
const PULLUP_ON_BOARD = /(?:pull-?\s?ups?[^.]{0,40}\bon\s+the\s+(?:board|module|breakout)|\bon-?board[^.]{0,30}pull-?\s?ups?|with an? [^.]{0,12}pull-?\s?up on the board|built-?in[^.]{0,20}pull-?\s?ups?|internal pull-?\s?ups?[^.]{0,40}\b(?:enabled|wire)|pull-?\s?ups? (?:are )?(?:included|fitted))/i;
const PULLUP_NONE = /\b(?:no|without|has no|not have an?)\s+(?:on-?board\s+|external\s+)?pull-?\s?ups?/i;
const LEVEL_SHIFTER = /level[-_ ]?shift|txs01|bss138|pca9306|tca9517|logic-level-conv/i;
const OPEN_DRAIN = /open[- ]?drain|open[- ]?collector|wired-or/i;
const fmtV = v => (Math.round(v * 100) / 100).toString();
const mAtext = v => (v >= 1000 ? `${fmtV(v / 1000)} A` : v < 1 ? `${fmtV(v * 1000)} uA` : `${fmtV(v)} mA`);

export function netRules(net) {
  const out = [], mem = net.members || [];
  const who = m => `${m.label} ${m.pin.name}`;
  const parts = [...new Map(mem.map(m => [m.label, m.part])).entries()];
  // 1. output contention: two push-pull outputs on one net
  const outs = mem.filter(m => m.pin.kind === 'sig_out' && !OPEN_DRAIN.test(`${m.pin.text || ''} ${(m.pin.tags || []).join(' ')}`));
  if (new Set(outs.map(m => m.label)).size > 1)
    out.push({ sev: 'error', msg: `output contention on ${net.name}: ${outs.map(who).join(', ')} all drive the same net` });
  // 2. I2C: pull-ups, duplicate addresses, 3.3 V parts on a 5 V bus
  const roles = mem.map(m => [m, i2cRole(m.pin)]).filter(([, r]) => r);
  for (const role of ['sda', 'scl']) {
    const on = roles.filter(([, r]) => r === role).map(([m]) => m);
    if (new Set(on.map(m => m.label)).size < 2) continue;
    const NAME = role.toUpperCase();
    const text = on.map(m => m.pin.text || '').join(' ');
    const has = (net.pullupV || []).length > 0 || on.some(m => PULLUP_ON_BOARD.test(m.pin.text || ''));
    if (!has) {
      const none = on.filter(m => PULLUP_NONE.test(m.pin.text || ''));
      if (none.length) out.push({ sev: 'warn', msg: `I2C ${NAME} (${net.name}) has no pull-up resistor: ${none.map(m => m.label).join(', ')} say they have none on the board; add 2.2 to 10 kOhm to the supply` });
      else out.push({ sev: 'info', msg: `I2C ${NAME} (${net.name}): no pull-up resistor is wired and the data does not say that any of ${[...new Set(on.map(m => m.label))].sort().join(', ')} has one on the board (most breakout boards do; bare chips and some boards do not)` });
    }
    // bus voltage: the rail the pull-up goes to, else the logic level of the board on the net
    const board = on.find(m => m.part.category === 'board');
    const busV = (net.pullupV || []).length ? Math.max(...net.pullupV) : board ? board.part.logic_v ?? null : null;
    if (busV != null && !mem.some(m => LEVEL_SHIFTER.test(m.part.id))) {
      for (const m of on) {
        if (m.part.category === 'board') continue;
        const t = `${m.pin.text || ''} ${(m.pin.tags || []).join(' ')}`;
        if (/5\s?v[- ]tolerant|5\s?v tolerant/i.test(t)) continue;
        if (m.part.max_input_v != null && m.part.max_input_v < busV)
          out.push({ sev: 'error', msg: `${who(m)} accepts at most ${fmtV(m.part.max_input_v)} V but the I2C bus ${net.name} sits at ${fmtV(busV)} V: add a level shifter` });
        else if (m.part.max_input_v == null && m.part.logic_v != null && m.part.logic_v < busV)
          out.push({ sev: 'warn', msg: `${who(m)}: ${m.part.name} is a ${fmtV(m.part.logic_v)} V logic part (its data gives no 5 V tolerance) on an I2C bus at ${fmtV(busV)} V: use a level shifter unless its page says it is tolerant` });
      }
    }
    if (role === 'sda') {
      const byAddr = new Map(), unknown = [];
      for (const [label, part] of new Map(on.map(m => [m.label, m.part]))) {
        if (part.category === 'board') continue;
        const a = i2cAddress(part.specs);
        if (!a) { unknown.push(label); continue; }
        for (const ad of a.addr.slice(0, 1)) (byAddr.get(ad) || byAddr.set(ad, []).get(ad)).push({ label, fixed: a.fixed });
      }
      for (const [ad, list] of byAddr) if (list.length > 1) {
        const hex = '0x' + ad.toString(16).toUpperCase().padStart(2, '0');
        out.push(list.every(x => x.fixed)
          ? { sev: 'error', msg: `${list.map(x => x.label).join(' and ')} both answer at I2C address ${hex} on ${net.name} and it cannot be changed: they cannot share a bus (use a second bus or an I2C multiplexer)` }
          : { sev: 'warn', msg: `${list.map(x => x.label).join(' and ')} both default to I2C address ${hex} on ${net.name}: change one with its address jumpers or pin before they share a bus` });
      }
      if (unknown.length && on.length > 1) out.push({ sev: 'info', msg: `I2C ${net.name}: the data has no I2C address for ${unknown.join(', ')}, so address clashes are not checked for it` });
    }
  }
  // 3. current budget of a supply net
  if (net.volts != null) {
    const src = mem.filter(m => m.pin.kind === 'power' && !m.pin.accepts && m.pin.volts != null);
    const loads = [...new Map(mem.filter(m => m.pin.kind === 'power' && m.pin.accepts && m.part.category !== 'board').map(m => [m.label, m])).values()];
    if (src.length && loads.length) {
      const known = [], missing = [];
      for (const l of loads) { const c = partCurrent(l.part.specs); if (c) known.push({ label: l.label, ...c }); else missing.push(l.label); }
      const sum = known.reduce((s, k) => s + k.ma, 0);
      const lim = src.map(s => ({ m: s, ma: supplyLimit(s.pin.text) })).filter(x => x.ma != null);
      const list = known.map(k => `${k.label} ${k.max ? 'up to ' : ''}${mAtext(k.ma)}`).join(', ');
      if (known.length) {
        if (!lim.length) out.push({ sev: 'info', msg: `current on ${net.name}: ${list} add up to ${mAtext(sum)}; the data gives no current limit for ${[...new Set(src.map(who))].join(' / ')}, so it is not checked${missing.length ? `; no current figure for ${missing.join(', ')}` : ''}` });
        else {
          const cap = Math.min(...lim.map(x => x.ma)), from = lim.find(x => x.ma === cap).m;
          if (sum > cap) out.push({ sev: 'error', msg: `current on ${net.name}: ${list} add up to ${mAtext(sum)}, more than the ${mAtext(cap)} that ${who(from)} can give${missing.length ? ` (and no figure for ${missing.join(', ')})` : ''}` });
          else if (sum > cap * 0.8) out.push({ sev: 'warn', msg: `current on ${net.name}: ${list} add up to ${mAtext(sum)}, close to the ${mAtext(cap)} that ${who(from)} can give${missing.length ? ` (and no figure for ${missing.join(', ')})` : ''}` });
          else if (missing.length) out.push({ sev: 'info', msg: `current on ${net.name}: known loads ${mAtext(sum)} of ${mAtext(cap)} (${who(from)}); no current figure for ${missing.join(', ')}, so they are left out` });
        }
      } else if (missing.length) out.push({ sev: 'info', msg: `current on ${net.name}: the data has no current figure for ${missing.join(', ')}, so the budget of ${[...new Set(src.map(who))].join(' / ')} is not checked` });
    }
  }
  return out;
}
