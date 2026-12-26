// Blocks versions of five simple projects (Blockly workspace JSON). Each refers to circuit items by "kind:pin" (see blocks-circuit.js),
// so it works on the project page and after "Load a project" in the Builder. They are simplified from the project's sketch, not copies.
const N = n => ({ shadow: { type: 'math_number', fields: { NUM: n } } });
const T = t => ({ shadow: { type: 'text', fields: { TEXT: t } } });
const chain = (...bs) => { const l = bs.filter(Boolean); for (let i = 0; i < l.length - 1; i++) l[i].next = { block: l[i + 1] }; return l[0]; };
const wait = ms => ({ type: 'arduino_delay', inputs: { MS: N(ms) } });
const vget = (id) => ({ block: { type: 'variables_get', fields: { VAR: { id } } } });
const vset = (id, value) => ({ type: 'variables_set', fields: { VAR: { id } }, inputs: { VALUE: { block: value } } });
const read = id => ({ type: 'c_read', fields: { ITEM: id } });
const printLn = (...parts) => ({ type: 'arduino_serial_print', fields: { NL: 'TRUE' }, inputs: { VALUE: { block: parts.length > 1 ? { type: 'text_join', extraState: { itemCount: parts.length }, inputs: Object.fromEntries(parts.map((p, i) => ['ADD' + i, p])) } : parts[0].block } } });
const prog = (vars, setup, loop) => ({ variables: vars.map(([name, id]) => ({ name, id })), blocks: { languageVersion: 0, blocks: [
  { type: 'arduino_setup', x: 24, y: 24, ...(setup ? { inputs: { DO: { block: setup } } } : {}) },
  { type: 'arduino_loop', x: 24, y: setup ? 190 : 130, inputs: { DO: { block: loop } } }] } });

const EX = {
  'ldr-night-light': () => prog([['light', 'v_light']], null, chain(
    vset('v_light', read('read:A0')),
    { type: 'controls_if', extraState: { hasElse: true }, inputs: {
      IF0: { block: { type: 'logic_compare', fields: { OP: 'LT' }, inputs: { A: vget('v_light'), B: N(512) } } },
      DO0: { block: { type: 'c_set', fields: { ITEM: 'led:9', STATE: 'HIGH' } } },
      ELSE: { block: { type: 'c_set', fields: { ITEM: 'led:9', STATE: 'LOW' } } } } },
    printLn(T('light '), vget('v_light')),
    wait(300))),

  'servo-sweep-pot': () => prog([['raw', 'v_raw'], ['angle', 'v_angle']], null, chain(
    vset('v_raw', read('read:A0')),
    vset('v_angle', { type: 'arduino_map', inputs: { V: vget('v_raw'), FL: N(0), FH: N(1023), TL: N(0), TH: N(180) } }),
    { type: 'c_servo', fields: { ITEM: 'servo:9' }, inputs: { ANGLE: vget('v_angle') } },
    printLn(T('pot '), vget('v_raw'), T('  angle '), vget('v_angle')),
    wait(20))),

  'button-counter-7seg': () => prog([['count', 'v_count']],
    chain(vset('v_count', { type: 'math_number', fields: { NUM: 0 } }), { type: 'c_seg7', fields: { ITEM: 'seg7:2' }, inputs: { VALUE: N(0) } }),
    { type: 'controls_if', inputs: {
      IF0: { block: { type: 'c_pressed', fields: { ITEM: 'button:10' } } },
      DO0: { block: chain(
        wait(30),
        { type: 'math_change', fields: { VAR: { id: 'v_count' } }, inputs: { DELTA: N(1) } },
        { type: 'c_seg7', fields: { ITEM: 'seg7:2' }, inputs: { VALUE: vget('v_count') } },
        { type: 'controls_whileUntil', fields: { MODE: 'WHILE' }, inputs: { BOOL: { block: { type: 'c_pressed', fields: { ITEM: 'button:10' } } } } },
        wait(30)) } } }),

  'doorbell-melody': () => prog([], null, { type: 'controls_if', inputs: {
    IF0: { block: { type: 'c_pressed', fields: { ITEM: 'button:2' } } },
    DO0: { block: chain(
      wait(30),
      { type: 'c_tone', fields: { ITEM: 'buzzer:6' }, inputs: { FREQ: N(659), DUR: N(0) } }, wait(400),
      { type: 'c_tone', fields: { ITEM: 'buzzer:6' }, inputs: { FREQ: N(523), DUR: N(0) } }, wait(600),
      { type: 'c_notone', fields: { ITEM: 'buzzer:6' } },
      { type: 'controls_whileUntil', fields: { MODE: 'WHILE' }, inputs: { BOOL: { block: { type: 'c_pressed', fields: { ITEM: 'button:2' } } } } }) } } }),

  'rgb-colour-mixer': () => {
    const ch = (led, pot) => ({ type: 'c_pwm', fields: { ITEM: led }, inputs: { VALUE: { block: { type: 'arduino_map', inputs: { V: { block: read(pot) }, FL: N(0), FH: N(1023), TL: N(0), TH: N(255) } } } } });
    return prog([], null, chain(ch('led:9', 'read:A0'), ch('led:10', 'read:A1'), ch('led:11', 'read:A2'), wait(50)));
  },
};

export const hasBlocksFor = pid => pid in EX;
export const blocksFor = pid => (EX[pid] ? EX[pid]() : null);
