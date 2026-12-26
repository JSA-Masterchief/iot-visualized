// Pin filters shared by the planner (and mirrored in tools/guides.py pin_flags(), which renders the static pin guides).
// A pin object is one entry of api/boards.json: { id, name, kind, text, caps?, traps?: [{ kind, sev, title }] }.
// tests/test_pinfilters_js.py checks that this file and guides.py give the same flags for every board.
export const FILTERS = [
  { flag: 'safe-out', label: 'Safe output', tip: 'No known trap, and the pin can drive a signal' },
  { flag: 'safe-in', label: 'Safe input', tip: 'No known trap, and the pin can read a signal' },
  { flag: 'adc', label: 'Analog in', tip: 'Has an ADC channel' },
  { flag: 'adc-wifi', label: 'Analog in that works with Wi-Fi', tip: 'Has an ADC channel the chip documents as unaffected by Wi-Fi (ESP32 ADC2 pins are not)' },
  { flag: 'pwm', label: 'PWM', tip: 'Can output PWM and is not input-only' },
  { flag: 'touch', label: 'Touch', tip: 'Has a capacitive touch channel' },
  { flag: 'interrupt', label: 'Interrupt-capable', tip: "Marked interrupt-capable in the board's pin data (only some boards have this data)" },
  { flag: 'tol5', label: '5 V tolerant', tip: 'A 5 V logic board, or a pin the chip documents as 5 V tolerant (only boards with that data)' },
];
const IO_KINDS = new Set(['gpio', 'strap', 'flash', 'uart', 'io', 'input', 'sig_in', 'sig_out', 'analog']);
const SEV = { danger: 2, warn: 1 };

// null when the pin is not a pin you wire a part to (power, ground, AREF ...), else { tier, flags[] }
export function pinFlags(pin, board = {}) {
  if (!IO_KINDS.has(pin.kind)) return null;
  const caps = new Set(pin.caps || []), traps = pin.traps || [], text = pin.text || '';
  if (pin.kind === 'analog' && !['adc', 'adc1', 'adc2', 'dac', 'pwm'].some(c => caps.has(c)) && !/digital/i.test(text)) return null;
  let worst = Math.max(0, ...traps.map(t => SEV[t.sev] || 0));
  if (pin.kind === 'flash' || caps.has('flash')) worst = 2;
  const tier = ['ok', 'warn', 'bad'][worst];
  const inOnly = caps.has('input_only') || pin.kind === 'input' || traps.some(t => t.kind === 'input_only' || t.kind === 'analog_only');
  const digital = pin.kind !== 'analog' || /digital/i.test(text);
  const kinds = new Set(traps.map(t => t.kind)), usable = tier !== 'bad', flags = [];
  if (tier === 'ok' && digital && !inOnly) flags.push('safe-out');
  if (tier === 'ok' && digital) flags.push('safe-in');
  if (['adc', 'adc1', 'adc2'].some(c => caps.has(c)) && usable) { flags.push('adc'); if (!kinds.has('adc_wifi')) flags.push('adc-wifi'); }
  if (caps.has('pwm') && usable && !inOnly) flags.push('pwm');
  if (caps.has('touch') && usable) flags.push('touch');
  if (caps.has('interrupt') && usable) flags.push('interrupt');
  if (traps.some(t => String(t.title).startsWith('5 V tolerant')) || Number(board.logic_v) === 5) flags.push('tol5');
  return { tier, flags };
}
// the filters worth offering for a board: only those some pin matches (and the Wi-Fi ADC one only when the chip has the ADC2 caveat)
export function boardFilters(board) {
  const have = new Set(); let wifi = false;
  for (const p of board.pins) { const f = pinFlags(p, board); if (!f) continue; f.flags.forEach(x => have.add(x)); if ((p.traps || []).some(t => t.kind === 'adc_wifi')) wifi = true; }
  return FILTERS.filter(f => have.has(f.flag) && (f.flag !== 'adc-wifi' || wifi));
}
