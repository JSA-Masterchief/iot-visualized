// Blocks editor for Arduino sketches, on Blockly (vendored in assets/vendor, Apache-2.0).
//   const ed = await createBlocksEditor({ host, info, state, onChange(state, code, warns) })
//   ed.setCircuit(info)  ed.getState()  ed.setState(state)  ed.code  ed.dispose()  ed.resize()
// The blocks are turned into plain, commented C++ by generate() below (our own small generator, not Blockly's: it needs to
// know the circuit to name pins, add pinMode() for you, and declare variables with sensible types).
// info comes from blocks-circuit.js (circuitItems): the board's pins and one item per part wired to a board pin.
import { defaultPins } from './blocks-circuit.js';

// ---------------------------------------------------------------- loading
const FILES = ['blockly-12.5.1.js', 'blockly-blocks-12.5.1.js', 'blockly-msg-en-12.5.1.js'];
let loading = null;
const addScript = src => new Promise((res, rej) => { const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = () => rej(new Error('could not load ' + src)); document.head.appendChild(s); });
export function loadBlockly() {
  return loading ||= (async () => {
    if (!window.Blockly) { for (const f of FILES) await addScript(new URL('./vendor/' + f, import.meta.url).href); }
    return window.Blockly;
  })().catch(e => { loading = null; throw e; });
}

// ---------------------------------------------------------------- state shared by the block definitions
let INFO = { pins: defaultPins(), items: [] };
const pinLabel = p => { const it = INFO.items.find(i => i.pin === p.value && i.kind !== 'seg7'); return it ? `${p.name} · ${it.part.replace(/\(.*?\)/g, '').split(',')[0].trim()}` : p.name; };
const pinOptions = pred => () => { const l = INFO.pins.filter(pred || (() => true)); return (l.length ? l : defaultPins().filter(pred || (() => true))).map(p => [pinLabel(p), p.value]); };
const itemOptions = kinds => () => { const l = INFO.items.filter(i => kinds.includes(i.kind)); return l.length ? l.map(i => [i.label, i.id]) : [['(no matching part in the circuit)', '']]; };
const isAnalog = p => /^A\d+$/.test(p.value), isPwm = p => p.pwm;

const C = { structure: '#9a7424', pins: '#1f7f70', time: '#6650b0', serial: '#3774b8', sound: '#b04e6d', servo: '#b86a1c', circuit: '#b07a0c', math: '#4d7096' };
const STYLE = {
  logic_blocks: '#5a78a0', loop_blocks: '#3f8a55', math_blocks: '#4d7096', text_blocks: '#99647a', variable_blocks: '#b05e34', variable_dynamic_blocks: '#b05e34', procedure_blocks: '#7a5fa8', list_blocks: '#5a58a8', colour_blocks: '#935f48',
};

let defined = false;
function defineBlocks(B) {
  if (defined) return; defined = true;
  const dd = (name, opts) => new B.FieldDropdown(opts);
  const simple = (type, colour, build) => { B.Blocks[type] = { init() { build.call(this); this.setColour(colour); } }; };
  const pinDD = pred => new B.FieldDropdown(pinOptions(pred));
  const numIn = (blk, name, label) => { const i = blk.appendValueInput(name).setCheck('Number'); if (label) i.appendField(label); return i; };

  B.Blocks.arduino_setup = { init() {
    this.appendStatementInput('DO').appendField('when the board starts (setup)');
    this.setColour(C.structure); this.setDeletable(false); this.setTooltip('Runs once, when the board powers up or resets.');
  } };
  B.Blocks.arduino_loop = { init() {
    this.appendStatementInput('DO').appendField('forever (loop)');
    this.setColour(C.structure); this.setDeletable(false); this.setTooltip('Runs again and again, as fast as the board can.');
  } };
  simple('arduino_pin_mode', C.pins, function () {
    this.appendDummyInput().appendField('set pin').appendField(pinDD(), 'PIN').appendField('as').appendField(new B.FieldDropdown([['output', 'OUTPUT'], ['input', 'INPUT'], ['input with pull-up', 'INPUT_PULLUP']]), 'MODE');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setInputsInline(true);
    this.setTooltip('pinMode(): an LED or buzzer pin is an output; a button or sensor pin is an input.');
  });
  simple('arduino_digital_write', C.pins, function () {
    this.appendDummyInput().appendField('digital write pin').appendField(pinDD(), 'PIN').appendField('to').appendField(new B.FieldDropdown([['HIGH (on)', 'HIGH'], ['LOW (off)', 'LOW']]), 'VAL');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setInputsInline(true);
    this.setTooltip('digitalWrite(): switch an output pin on (5 V) or off (0 V).');
  });
  simple('arduino_digital_read', C.pins, function () {
    this.appendDummyInput().appendField('digital read pin').appendField(pinDD(), 'PIN');
    this.setOutput(true, ['Number', 'Boolean']); this.setTooltip('digitalRead(): HIGH (1) or LOW (0).');
  });
  simple('arduino_analog_read', C.pins, function () {
    this.appendDummyInput().appendField('analog read pin').appendField(pinDD(isAnalog), 'PIN');
    this.setOutput(true, 'Number'); this.setTooltip('analogRead(): 0 (0 V) to 1023 (5 V).');
  });
  simple('arduino_analog_write', C.pins, function () {
    this.appendDummyInput().appendField('PWM write pin').appendField(pinDD(isPwm), 'PIN');
    numIn(this, 'VALUE', 'value (0-255)');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setInputsInline(true);
    this.setTooltip('analogWrite(): a PWM pin gives a dimmer LED or a slower motor. 0 is off, 255 is fully on.');
  });
  simple('arduino_delay', C.time, function () {
    numIn(this, 'MS', 'wait'); this.appendDummyInput().appendField('milliseconds');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setInputsInline(true); this.setTooltip('delay(): do nothing for this long. 1000 ms is one second.');
  });
  simple('arduino_millis', C.time, function () {
    this.appendDummyInput().appendField('milliseconds since start'); this.setOutput(true, 'Number'); this.setTooltip('millis(): the time since the board started, in milliseconds.');
  });
  simple('arduino_serial_print', C.serial, function () {
    this.appendValueInput('VALUE').appendField('serial print');
    this.appendDummyInput().appendField('then new line').appendField(new B.FieldCheckbox('TRUE'), 'NL');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setInputsInline(true);
    this.setTooltip('Serial.print() / Serial.println(): send text or a number to the Serial Monitor (9600 baud).');
  });
  simple('arduino_tone', C.sound, function () {
    this.appendDummyInput().appendField('play tone on pin').appendField(pinDD(), 'PIN');
    numIn(this, 'FREQ', 'frequency'); this.appendDummyInput().appendField('Hz');
    numIn(this, 'DUR', 'for'); this.appendDummyInput().appendField('ms (0 = until stopped)');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setInputsInline(true);
    this.setTooltip('tone(): a square wave for a buzzer or speaker.');
  });
  simple('arduino_no_tone', C.sound, function () {
    this.appendDummyInput().appendField('stop tone on pin').appendField(pinDD(), 'PIN');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setTooltip('noTone()');
  });
  simple('arduino_servo_write', C.servo, function () {
    this.appendDummyInput().appendField('servo on pin').appendField(pinDD(isPwm), 'PIN'); numIn(this, 'ANGLE', 'turn to'); this.appendDummyInput().appendField('degrees');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setInputsInline(true);
    this.setTooltip('Servo.write(): 0 to 180 degrees. The Servo library is added and the servo attached for you.');
  });
  simple('arduino_map', C.math, function () {
    this.appendValueInput('V').setCheck('Number').appendField('map');
    numIn(this, 'FL', 'from'); numIn(this, 'FH', '-'); numIn(this, 'TL', 'to'); numIn(this, 'TH', '-');
    this.setOutput(true, 'Number'); this.setInputsInline(true); this.setTooltip('map(): rescale a number from one range to another, e.g. 0-1023 to 0-180.');
  });
  // ---- blocks made from the circuit
  const itemField = kinds => new B.FieldDropdown(itemOptions(kinds));
  simple('c_set', C.circuit, function () {
    this.appendDummyInput().appendField('turn').appendField(itemField(['led', 'dout']), 'ITEM').appendField(new B.FieldDropdown([['ON', 'HIGH'], ['OFF', 'LOW']]), 'STATE');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setTooltip('Switches the part on or off. The pin is set as an output for you.');
  });
  simple('c_pwm', C.circuit, function () {
    this.appendDummyInput().appendField('set brightness of').appendField(itemField(['led']), 'ITEM'); numIn(this, 'VALUE', 'to'); this.appendDummyInput().appendField('(0-255)');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setInputsInline(true); this.setTooltip('analogWrite() on the part\'s pin. Only pins marked ~ on the board can do PWM.');
  });
  simple('c_pressed', C.circuit, function () {
    this.appendDummyInput().appendField(itemField(['button']), 'ITEM').appendField('is pressed');
    this.setOutput(true, 'Boolean'); this.setTooltip('True while the button is held down.');
  });
  simple('c_read', C.circuit, function () {
    this.appendDummyInput().appendField('read').appendField(itemField(['read']), 'ITEM');
    this.setOutput(true, 'Number'); this.setTooltip('An analog pin gives 0-1023; a digital pin gives 0 or 1.');
  });
  simple('c_servo', C.circuit, function () {
    this.appendDummyInput().appendField('turn').appendField(itemField(['servo']), 'ITEM'); numIn(this, 'ANGLE', 'to'); this.appendDummyInput().appendField('degrees');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setInputsInline(true); this.setTooltip('Servo.write(), with the servo attached for you.');
  });
  simple('c_tone', C.circuit, function () {
    this.appendDummyInput().appendField('play tone on').appendField(itemField(['buzzer']), 'ITEM'); numIn(this, 'FREQ', 'at'); this.appendDummyInput().appendField('Hz');
    numIn(this, 'DUR', 'for'); this.appendDummyInput().appendField('ms (0 = until stopped)');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setInputsInline(true); this.setTooltip('tone()');
  });
  simple('c_notone', C.circuit, function () {
    this.appendDummyInput().appendField('stop tone on').appendField(itemField(['buzzer']), 'ITEM');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setTooltip('noTone()');
  });
  simple('c_seg7', C.circuit, function () {
    this.appendDummyInput().appendField('show digit').appendField(itemField(['seg7']), 'ITEM'); numIn(this, 'VALUE', 'number');
    this.setPreviousStatement(true); this.setNextStatement(true); this.setInputsInline(true); this.setTooltip('Lights the segments for 0-9 (only the last digit of a bigger number).');
  });
}

// ---------------------------------------------------------------- toolbox
const num = n => ({ shadow: { type: 'math_number', fields: { NUM: n } } });
const blk = (type, extra = {}) => ({ kind: 'block', type, ...extra });
export function toolbox(info) {
  const cat = (name, colour, contents) => ({ kind: 'category', name, colour, contents });
  const circ = [];
  for (const it of info.items) {
    const f = { ITEM: it.id };
    if (it.kind === 'led') { circ.push(blk('c_set', { fields: { ...f, STATE: 'HIGH' } })); if (it.pwm) circ.push(blk('c_pwm', { fields: f, inputs: { VALUE: num(128) } })); }
    else if (it.kind === 'dout') circ.push(blk('c_set', { fields: f }));
    else if (it.kind === 'button') circ.push(blk('c_pressed', { fields: f }));
    else if (it.kind === 'read') circ.push(blk('c_read', { fields: f }));
    else if (it.kind === 'servo') circ.push(blk('c_servo', { fields: f, inputs: { ANGLE: num(90) } }));
    else if (it.kind === 'buzzer') circ.push(blk('c_tone', { fields: f, inputs: { FREQ: num(440), DUR: num(500) } }), blk('c_notone', { fields: f }));
    else if (it.kind === 'seg7') circ.push(blk('c_seg7', { fields: f, inputs: { VALUE: num(0) } }));
  }
  const contents = [];
  if (circ.length) contents.push(cat('Your circuit', C.circuit, circ));
  contents.push(
    cat('Control', STYLE.loop_blocks, [blk('controls_if'), blk('controls_if', { extraState: { hasElse: true } }), blk('controls_repeat_ext', { inputs: { TIMES: num(10) } }), blk('controls_whileUntil'),
      blk('controls_for', { fields: { VAR: { name: 'i' } }, inputs: { FROM: num(0), TO: num(10), BY: num(1) } }), blk('controls_flow_statements'), blk('arduino_delay', { inputs: { MS: num(1000) } })]),
    cat('Pins', C.pins, [blk('arduino_pin_mode'), blk('arduino_digital_write'), blk('arduino_digital_read'), blk('arduino_analog_read'), blk('arduino_analog_write', { inputs: { VALUE: num(128) } })]),
    cat('Time', C.time, [blk('arduino_delay', { inputs: { MS: num(1000) } }), blk('arduino_millis')]),
    cat('Logic', STYLE.logic_blocks, [blk('logic_compare'), blk('logic_operation'), blk('logic_negate'), blk('logic_boolean')]),
    cat('Math', STYLE.math_blocks, [blk('math_number', { fields: { NUM: 0 } }), blk('math_arithmetic', { inputs: { A: num(1), B: num(1) } }), blk('math_modulo', { inputs: { DIVIDEND: num(10), DIVISOR: num(3) } }),
      blk('math_single', { inputs: { NUM: num(9) } }), blk('math_random_int', { inputs: { FROM: num(1), TO: num(100) } }), blk('math_constrain', { inputs: { VALUE: num(50), LOW: num(1), HIGH: num(100) } }),
      blk('arduino_map', { inputs: { FL: num(0), FH: num(1023), TL: num(0), TH: num(255) } })]),
    { kind: 'category', name: 'Variables', colour: STYLE.variable_blocks, custom: 'VARIABLE' },
    cat('Serial and text', STYLE.text_blocks, [blk('arduino_serial_print', { inputs: { VALUE: { shadow: { type: 'text', fields: { TEXT: 'hello' } } } } }), blk('text'), blk('text_join')]),
    cat('Sound and servo', C.sound, [blk('arduino_tone', { inputs: { FREQ: num(440), DUR: num(500) } }), blk('arduino_no_tone'), blk('arduino_servo_write', { inputs: { ANGLE: num(90) } })]),
  );
  return { kind: 'categoryToolbox', contents };
}

export const emptyState = () => ({ blocks: { languageVersion: 0, blocks: [{ type: 'arduino_setup', x: 24, y: 24 }, { type: 'arduino_loop', x: 24, y: 150 }] } });

// ---------------------------------------------------------------- C++ generator
const RANK = ['bool', 'int', 'long', 'unsigned long', 'float', 'String'];
const joinT = (a, b) => RANK[Math.max(RANK.indexOf(a), RANK.indexOf(b), 0)];
const P_ = { atom: 0, call: 2, unary: 3, mul: 5, add: 6, rel: 9, eq: 10, and: 14, or: 15 };
const esc = s => '"' + String(s).replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/\n/g, '\\n') + '"';
const LOOPVARS = ['i', 'j', 'k', 'm', 'n'];
const cid = n => { let s = String(n).replace(/[^A-Za-z0-9_]+/g, '_').replace(/^_+|_+$/g, ''); if (!s || /^\d/.test(s)) s = 'v_' + s; return /^(int|long|float|bool|byte|char|void|if|else|for|while|do|return|new|delete|class|struct|this|true|false|word|boolean|String|setup|loop|delay|millis|pin|tone|map|abs|min|max|round|random|serial|Serial|Servo)$/.test(s) ? s + '_' : s; };

export function generate(top, info, { name = 'Blocks program' } = {}) {
  const warns = [], consts = new Map(), pinModes = new Map(), servos = new Map(), explicit = new Set(), helpers = new Set();
  let serial = false, includeServo = false;
  const items = new Map(info.items.map(i => [i.id, i])), pinItem = new Map();
  for (const it of info.items) if (it.kind !== 'seg7' && !pinItem.has(it.pin)) pinItem.set(it.pin, it);
  const all = top.flatMap(t => t.getDescendants(true));
  for (const b of all) if (b.type === 'arduino_pin_mode') explicit.add(b.getFieldValue('PIN'));
  const warn = m => { if (!warns.includes(m)) warns.push(m); };
  const pinRef = v => { const it = pinItem.get(v); if (!it) return v; consts.set(it.cname, { value: v, label: it.label }); return it.cname; };
  const itemRef = (b, kinds) => { const it = items.get(b.getFieldValue('ITEM')); if (!it || !kinds.includes(it.kind)) { warn('A block uses a part that is not in the circuit any more.'); return null; } consts.set(it.cname, { value: it.pin, label: it.label }); return it; };
  const needMode = (ref, raw, mode, why) => { if (!pinModes.has(ref) && !explicit.has(raw)) pinModes.set(ref, { mode, why }); };
  const servoOf = (pinValue, ref) => { const n = 'servo_' + (/^\d+$/.test(pinValue) ? 'D' + pinValue : pinValue); servos.set(n, ref); includeServo = true; return n; };

  // --- variables and their types
  const vname = b => cid(b.getField('VAR')?.getText() || 'x');
  const vtype = new Map();
  const typeOf = b => {
    if (!b) return 'int';
    switch (b.type) {
      case 'math_number': return Number.isInteger(+b.getFieldValue('NUM')) ? 'int' : 'float';
      case 'text': case 'text_join': return 'String';
      case 'logic_compare': case 'logic_operation': case 'logic_negate': case 'logic_boolean': case 'c_pressed': return 'bool';
      case 'arduino_millis': return 'unsigned long';
      case 'math_arithmetic': { const o = b.getFieldValue('OP'); if (o === 'DIVIDE' || o === 'POWER') return 'float'; return joinT(typeOf(b.getInputTargetBlock('A')), typeOf(b.getInputTargetBlock('B'))); }
      case 'math_single': return b.getFieldValue('OP') === 'ROOT' ? 'float' : typeOf(b.getInputTargetBlock('NUM'));
      case 'math_constrain': return typeOf(b.getInputTargetBlock('VALUE'));
      case 'variables_get': return vtype.get(vname(b)) || 'int';
      default: return 'int';
    }
  };
  const assigns = all.filter(b => ['variables_set', 'math_change', 'controls_for'].includes(b.type));
  for (let pass = 0; pass < 3; pass++) for (const b of assigns) {
    const n = vname(b); const t = b.type === 'variables_set' ? typeOf(b.getInputTargetBlock('VALUE')) : b.type === 'math_change' ? typeOf(b.getInputTargetBlock('DELTA')) : joinT(typeOf(b.getInputTargetBlock('FROM')), typeOf(b.getInputTargetBlock('TO')));
    vtype.set(n, pass === 0 && !vtype.has(n) ? t : joinT(vtype.get(n) || 'bool', t));
  }
  const forVars = new Set(all.filter(b => b.type === 'controls_for').map(vname));
  const usedOutsideFor = new Set(all.filter(b => ['variables_get', 'variables_set', 'math_change'].includes(b.type)).map(vname));

  // --- expressions: [code, precedence]
  const wrap = ([c, p], max) => (p > max ? `(${c})` : c);
  const val = (b, input, max = P_.or, dflt = '0') => { const t = b.getInputTargetBlock(input); if (!t) { warn('A block has an empty socket (shown as ' + dflt + ').'); return dflt; } return wrap(expr(t), max); };
  function expr(b) {
    if (!b.isEnabled()) return ['0', P_.atom];
    switch (b.type) {
      case 'math_number': { const n = +b.getFieldValue('NUM'); return [String(n), n < 0 ? P_.unary : P_.atom]; }
      case 'text': return [esc(b.getFieldValue('TEXT')), P_.atom];
      case 'logic_boolean': return [b.getFieldValue('BOOL') === 'TRUE' ? 'true' : 'false', P_.atom];
      case 'logic_negate': return ['!' + val(b, 'BOOL', P_.unary, 'false'), P_.unary];
      case 'logic_compare': { const op = { EQ: '==', NEQ: '!=', LT: '<', LTE: '<=', GT: '>', GTE: '>=' }[b.getFieldValue('OP')], p = /=/.test(op) && op.length === 2 && op[0] !== '<' && op[0] !== '>' ? P_.eq : P_.rel; return [`${val(b, 'A', p)} ${op} ${val(b, 'B', p - 1)}`, p]; }
      case 'logic_operation': { const and = b.getFieldValue('OP') === 'AND', p = and ? P_.and : P_.or; return [`${val(b, 'A', p, 'false')} ${and ? '&&' : '||'} ${val(b, 'B', p - 1, 'false')}`, p]; }
      case 'math_arithmetic': {
        const o = b.getFieldValue('OP');
        if (o === 'POWER') return [`pow(${val(b, 'A')}, ${val(b, 'B')})`, P_.call];
        if (o === 'DIVIDE') { const a = b.getInputTargetBlock('A'), f = typeOf(a) === 'float'; return [`${f ? '' : '(float)'}${val(b, 'A', f ? P_.mul : P_.unary)} / ${val(b, 'B', P_.mul - 1)}`, P_.mul]; }
        const p = o === 'MULTIPLY' ? P_.mul : P_.add; return [`${val(b, 'A', p)} ${{ ADD: '+', MINUS: '-', MULTIPLY: '*' }[o]} ${val(b, 'B', p - 1)}`, p];
      }
      case 'math_modulo': return [`${val(b, 'DIVIDEND', P_.mul)} % ${val(b, 'DIVISOR', P_.mul - 1)}`, P_.mul];
      case 'math_single': { const o = b.getFieldValue('OP'); if (o === 'NEG') return ['-' + val(b, 'NUM', P_.unary), P_.unary]; const fn = { ROOT: 'sqrt', ABS: 'abs' }[o]; if (!fn) { warn('Math function ' + o + ' is not supported.'); return ['0', P_.atom]; } return [`${fn}(${val(b, 'NUM')})`, P_.call]; }
      case 'math_random_int': return [`random(${val(b, 'FROM')}, ${val(b, 'TO')} + 1)`, P_.call];
      case 'math_constrain': return [`constrain(${val(b, 'VALUE')}, ${val(b, 'LOW')}, ${val(b, 'HIGH')})`, P_.call];
      case 'arduino_map': return [`map(${val(b, 'V')}, ${val(b, 'FL')}, ${val(b, 'FH')}, ${val(b, 'TL')}, ${val(b, 'TH')})`, P_.call];
      case 'variables_get': return [vname(b), P_.atom];
      case 'text_join': {
        const n = b.itemCount_ ?? 2, parts = [];
        for (let k = 0; k < n; k++) { const t = b.getInputTargetBlock('ADD' + k); if (!t) continue; parts.push(t.type === 'text' ? esc(t.getFieldValue('TEXT')) : `String(${expr(t)[0]})`); }
        if (!parts.length) return ['""', P_.atom];
        if (parts.length === 1) return [parts[0].startsWith('String(') || parts[0].startsWith('"') ? parts[0] : `String(${parts[0]})`, P_.atom];
        if (!parts[0].startsWith('String(')) parts[0] = `String(${parts[0]})`;
        return [parts.join(' + '), P_.add];
      }
      case 'arduino_millis': return ['millis()', P_.call];
      case 'arduino_digital_read': { const v = b.getFieldValue('PIN'), r = pinRef(v); needMode(r, v, 'INPUT', 'read by a digital read block'); return [`digitalRead(${r})`, P_.call]; }
      case 'arduino_analog_read': return [`analogRead(${pinRef(b.getFieldValue('PIN'))})`, P_.call];
      case 'c_pressed': {
        const it = itemRef(b, ['button']); if (!it) return ['false', P_.atom];
        needMode(it.cname, it.pin, it.pull ? 'INPUT_PULLUP' : 'INPUT', it.pull ? 'reads LOW while pressed' : 'reads HIGH while pressed');
        return [`digitalRead(${it.cname}) == ${it.pressed}`, P_.eq];
      }
      case 'c_read': { const it = itemRef(b, ['read']); if (!it) return ['0', P_.atom]; if (it.analog) return [`analogRead(${it.cname})`, P_.call]; needMode(it.cname, it.pin, 'INPUT', 'sensor output'); return [`digitalRead(${it.cname})`, P_.call]; }
      default: warn('Block "' + b.type + '" is not supported by the code generator.'); return ['0', P_.atom];
    }
  }
  // --- statements: arrays of lines (without indentation)
  let depth = 0;
  const ind = lines => lines.map(l => '  ' + l);
  const body = b => { let out = [], x = b; while (x) { if (x.isEnabled()) out.push(...stmt(x)); x = x.getNextBlock(); } return out; };
  const inner = (b, input) => ind(body(b.getInputTargetBlock(input)));
  function stmt(b) {
    switch (b.type) {
      case 'controls_if': {
        const out = []; let i = 0;
        for (; b.getInput('IF' + i); i++) { out.push(`${i ? '} else if' : 'if'} (${val(b, 'IF' + i, P_.or, 'false')}) {`, ...inner(b, 'DO' + i)); }
        if (b.getInput('ELSE')) out.push('} else {', ...inner(b, 'ELSE'));
        return [...out, '}'];
      }
      case 'controls_repeat_ext': { const v = LOOPVARS[depth % LOOPVARS.length]; depth++; const inn = inner(b, 'DO'); depth--; return [`for (int ${v} = 0; ${v} < ${val(b, 'TIMES', P_.rel - 1)}; ${v}++) {`, ...inn, '}']; }
      case 'controls_whileUntil': { const c = val(b, 'BOOL', P_.or, 'false'); const w = `while (${b.getFieldValue('MODE') === 'UNTIL' ? `!(${c})` : c})`, inn = inner(b, 'DO'); return inn.length ? [w + ' {', ...inn, '}'] : [w + ' {}']; }
      case 'controls_for': {
        const v = vname(b), by = b.getInputTargetBlock('BY'), byN = by && by.type === 'math_number' ? +by.getFieldValue('NUM') : null, neg = byN !== null && byN < 0;
        const step = byN === 1 ? `${v}++` : byN === -1 ? `${v}--` : neg ? `${v} -= ${-byN}` : `${v} += ${val(b, 'BY', P_.add - 1, '1')}`;
        return [`for (${vtype.get(v) === 'float' ? 'float' : 'int'} ${v} = ${val(b, 'FROM', P_.add - 1)}; ${v} ${neg ? '>=' : '<='} ${val(b, 'TO', P_.rel - 1)}; ${step}) {`, ...inner(b, 'DO'), '}'];
      }
      case 'controls_flow_statements': return [b.getFieldValue('FLOW') === 'BREAK' ? 'break;' : 'continue;'];
      case 'variables_set': return [`${vname(b)} = ${val(b, 'VALUE', P_.or)};`];
      case 'math_change': return [`${vname(b)} += ${val(b, 'DELTA', P_.add - 1)};`];
      case 'arduino_pin_mode': return [`pinMode(${pinRef(b.getFieldValue('PIN'))}, ${b.getFieldValue('MODE')});`];
      case 'arduino_digital_write': { const v = b.getFieldValue('PIN'), r = pinRef(v); needMode(r, v, 'OUTPUT', 'written by a digital write block'); return [`digitalWrite(${r}, ${b.getFieldValue('VAL')});`]; }
      case 'arduino_analog_write': { const v = b.getFieldValue('PIN'), r = pinRef(v); needMode(r, v, 'OUTPUT', 'PWM output'); return [`analogWrite(${r}, ${val(b, 'VALUE')});`]; }
      case 'arduino_delay': return [`delay(${val(b, 'MS')});`];
      case 'arduino_serial_print': { serial = true; const v = b.getInputTargetBlock('VALUE'); const e = v ? expr(v)[0] : '""'; return [`Serial.${b.getFieldValue('NL') === 'TRUE' ? 'println' : 'print'}(${e});`]; }
      case 'arduino_tone': { const r = pinRef(b.getFieldValue('PIN')), d = b.getInputTargetBlock('DUR'); return [d && !(d.type === 'math_number' && +d.getFieldValue('NUM') === 0) ? `tone(${r}, ${val(b, 'FREQ')}, ${val(b, 'DUR')});` : `tone(${r}, ${val(b, 'FREQ')});`]; }
      case 'arduino_no_tone': return [`noTone(${pinRef(b.getFieldValue('PIN'))});`];
      case 'arduino_servo_write': { const v = b.getFieldValue('PIN'), r = pinRef(v); return [`${servoOf(v, r)}.write(${val(b, 'ANGLE')});`]; }
      case 'c_set': { const it = itemRef(b, ['led', 'dout']); if (!it) return []; needMode(it.cname, it.pin, 'OUTPUT', it.label); return [`digitalWrite(${it.cname}, ${b.getFieldValue('STATE')});`]; }
      case 'c_pwm': { const it = itemRef(b, ['led']); if (!it) return []; if (!it.pwm) warn(`${it.label} is not a PWM (~) pin, so analogWrite() only switches it fully on or off.`); needMode(it.cname, it.pin, 'OUTPUT', it.label); return [`analogWrite(${it.cname}, ${val(b, 'VALUE')});`]; }
      case 'c_servo': { const it = itemRef(b, ['servo']); if (!it) return []; return [`${servoOf(it.pin, it.cname)}.write(${val(b, 'ANGLE')});`]; }
      case 'c_tone': { const it = itemRef(b, ['buzzer']); if (!it) return []; const d = b.getInputTargetBlock('DUR'); return [d && !(d.type === 'math_number' && +d.getFieldValue('NUM') === 0) ? `tone(${it.cname}, ${val(b, 'FREQ')}, ${val(b, 'DUR')});` : `tone(${it.cname}, ${val(b, 'FREQ')});`]; }
      case 'c_notone': { const it = itemRef(b, ['buzzer']); return it ? [`noTone(${it.cname});`] : []; }
      case 'c_seg7': { const it = itemRef(b, ['seg7']); if (!it) return []; helpers.add(it.id); return [`show7seg(${val(b, 'VALUE')});`]; }
      case 'arduino_setup': case 'arduino_loop': return [];
      default: if (b.outputConnection) { warn('A value block was left loose, outside any statement.'); return []; } warn('Block "' + b.type + '" is not supported by the code generator.'); return [];
    }
  }
  const setupBlocks = top.filter(t => t.type === 'arduino_setup'), loopBlocks = top.filter(t => t.type === 'arduino_loop');
  const userSetup = setupBlocks.flatMap(t => body(t.getInputTargetBlock('DO'))), userLoop = loopBlocks.flatMap(t => body(t.getInputTargetBlock('DO')));
  for (const t of top) if (!['arduino_setup', 'arduino_loop'].includes(t.type) && t.isEnabled()) warn('Some blocks are not inside "setup" or "loop", so they are left out of the program.');

  // --- assemble
  const head = [`// ${name}`, '// Made with Blocks in IoT Visualized'];
  const inc = includeServo ? ['', '#include <Servo.h>'] : [];
  const cs = [...consts].map(([n, c]) => `const int ${n} = ${c.value};${' '.repeat(Math.max(1, 26 - n.length))}// ${c.label}`);
  const globals = [];
  for (const [n, t] of vtype) { if (forVars.has(n) && !usedOutsideFor.has(n)) continue; globals.push(`${t} ${n} = ${t === 'String' ? '""' : t === 'float' ? '0' : t === 'bool' ? 'false' : '0'};`); }
  for (const [n] of servos) globals.push(`Servo ${n};`);
  const fns = [];
  for (const id of helpers) {
    const it = items.get(id), lit = it.invert ? ['LOW', 'HIGH'] : ['HIGH', 'LOW'];
    fns.push('// Which segments (a..g) light for each digit: bit 0 = a ... bit 6 = g', 'const byte SEG7_DIGITS[10] = {', '  0b0111111, 0b0000110, 0b1011011, 0b1001111, 0b1100110,', '  0b1101101, 0b1111101, 0b0000111, 0b1111111, 0b1101111', '};',
      `const int SEG7_PINS[7] = {${it.pins.join(', ')}};   // a b c d e f g${it.invert ? '   (common anode: LOW lights a segment)' : ''}`, ...(it.dp ? [`const int SEG7_DP = ${it.dp};                  // decimal point`] : []), '',
      'void show7seg(int d) {', '  d = ((d % 10) + 10) % 10;', `  for (int s = 0; s < 7; s++) digitalWrite(SEG7_PINS[s], ((SEG7_DIGITS[d] >> s) & 1) ? ${lit[0]} : ${lit[1]});`, '}', '');
  }
  const setup = [];
  if (serial) setup.push('Serial.begin(9600);');
  for (const id of helpers) { const it = items.get(id); setup.push('for (int s = 0; s < 7; s++) pinMode(SEG7_PINS[s], OUTPUT);'); if (it.dp) setup.push('pinMode(SEG7_DP, OUTPUT);', `digitalWrite(SEG7_DP, ${it.invert ? 'HIGH' : 'LOW'});   // decimal point off`); }
  for (const [ref, m] of pinModes) setup.push(`pinMode(${ref}, ${m.mode});${m.why ? `   // ${m.why}` : ''}`);
  for (const [n, ref] of servos) setup.push(`${n}.attach(${ref});`);
  setup.push(...userSetup);
  const out = [...head, ...inc, ''];
  if (cs.length) out.push(...cs, '');
  if (globals.length) out.push(...globals, '');
  if (fns.length) out.push(...fns);
  out.push('void setup() {', ...ind(setup), '}', '', 'void loop() {', ...ind(userLoop), '}', '');
  return { code: out.join('\n'), warns };
}

// ---------------------------------------------------------------- editor
function theme(B) {
  const bs = {}; for (const [k, c] of Object.entries(STYLE)) bs[k] = { colourPrimary: c, colourSecondary: c, colourTertiary: c };
  return B.Theme.defineTheme('iotv', {
    base: B.Themes.Classic, blockStyles: bs,
    componentStyles: {
      workspaceBackgroundColour: '#0d0d10', toolboxBackgroundColour: '#15151a', toolboxForegroundColour: '#d6d6dc', flyoutBackgroundColour: '#1b1b22', flyoutForegroundColour: '#d6d6dc', flyoutOpacity: 0.97,
      scrollbarColour: '#6a6a76', scrollbarOpacity: 0.5, insertionMarkerColour: '#ffffff', insertionMarkerOpacity: 0.3, markerColour: '#c9a45c', cursorColour: '#c9a45c',
    },
    fontStyle: { family: 'Inter, system-ui, sans-serif', weight: '500', size: 11 },
  });
}

export async function createBlocksEditor({ host, info, state, onChange }) {
  const B = await loadBlockly();
  INFO = info; defineBlocks(B);
  const narrow = innerWidth < 700;   // phones: categories as a strip along the bottom, smaller blocks
  const ws = B.inject(host, {
    ...(narrow ? { horizontalLayout: true, toolboxPosition: 'end' } : {}),
    toolbox: toolbox(info), theme: theme(B), renderer: 'zelos', sounds: false, trashcan: true, media: new URL('./vendor/blockly-media/', import.meta.url).href,
    zoom: { controls: true, wheel: false, startScale: narrow ? 0.7 : 0.85, minScale: 0.4, maxScale: 1.6, scaleSpeed: 1.15 },
    move: { scrollbars: true, drag: true, wheel: true }, grid: { spacing: 24, length: 2, colour: '#23232a', snap: true },
  });
  let loadingState = false, timer = 0, last = { code: '', warns: [] };
  const run = () => {
    timer = 0;
    const r = generate(ws.getTopBlocks(true), INFO); last = r;
    onChange && onChange(B.serialization.workspaces.save(ws), r.code, r.warns);
  };
  const schedule = () => { clearTimeout(timer); timer = setTimeout(run, 120); };
  const setState = s => {
    loadingState = true;
    try { ws.clear(); B.serialization.workspaces.load(s && s.blocks ? s : emptyState(), ws); } catch (e) { console.warn('blocks: could not load the saved workspace', e); ws.clear(); B.serialization.workspaces.load(emptyState(), ws); }
    loadingState = false; B.svgResize(ws); run();
  };
  ws.addChangeListener(e => { if (e.isUiEvent || loadingState || e.type === B.Events.FINISHED_LOADING) return; schedule(); });
  setState(state);
  const ro = new ResizeObserver(() => B.svgResize(ws)); ro.observe(host);
  return {
    ws, B,
    get code() { return last.code; }, get warns() { return last.warns; },
    getState: () => B.serialization.workspaces.save(ws),
    setState,
    setCircuit(i) { INFO = i; ws.updateToolbox(toolbox(i)); run(); },
    regenerate: run,
    resize() { B.svgResize(ws); },
    dispose() { clearTimeout(timer); ro.disconnect(); ws.dispose(); },
  };
}
