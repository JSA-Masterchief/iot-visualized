// Second table of part models for sim.js (the first holds the original LED / button / pot / servo / LCD / OLED / sensor models).
// makeParts(helpers) returns { componentId: (ctx, part) => behaviour } and sim.js merges it into PERIPHERALS.
// The same contract as sim.js: part.state is what the 3D view reads, part.controls are the sliders / toggles of the panel,
// and the returned object may carry interact / status() / snap().
// New in this file, for parts that have no model-specific 3D code in sim3d.js:
//   vis()      -> { glow: [r,g,b], level: 0..1, spin: rad/s, prop: 'fan' | 'weight', arm: degrees, text: 'readout' }  (sim3d.js draws it above the part)
//   overlay    -> { w, h, ver(), draw(g2d) }  a small canvas that sim3d.js lays on top of the part (displays)
// Every figure below is a datasheet / library number noted next to it; a number that is a modelling choice says so in the control's note.

const TAU = Math.PI * 2;
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const fmtR = r => (r >= 1e6 ? (r / 1e6).toFixed(2) + ' MΩ' : r >= 1e3 ? (r / 1e3).toFixed(1) + ' kΩ' : Math.round(r) + ' Ω');

// ---- drawing helpers for the display overlays ----
// 7-segment glyph: mask bit0..6 = a..g, bit7 = dp. (x, y, w, h) is the digit's box.
export function drawSeg7(g, x, y, w, h, mask, on = '#ff3a2a', off = '#2a1210') {
  const t = Math.max(2, w * 0.14), hh = h / 2;
  const seg = [[x + t, y, w - 2 * t, t], [x + w - t, y + t, t, hh - t * 1.5], [x + w - t, y + hh + t * 0.5, t, hh - t * 1.5], [x + t, y + h - t, w - 2 * t, t],
    [x, y + hh + t * 0.5, t, hh - t * 1.5], [x, y + t, t, hh - t * 1.5], [x + t, y + hh - t / 2, w - 2 * t, t]];
  seg.forEach((r, i) => { g.fillStyle = mask >> i & 1 ? on : off; g.fillRect(...r); });
  g.fillStyle = mask >> 7 & 1 ? on : off; g.fillRect(x + w + t * 0.2, y + h - t, t, t);
}
export const SEG7_FONT = { 0: 0x3f, 1: 0x06, 2: 0x5b, 3: 0x4f, 4: 0x66, 5: 0x6d, 6: 0x7d, 7: 0x07, 8: 0x7f, 9: 0x6f, a: 0x77, b: 0x7c, c: 0x39, d: 0x5e, e: 0x79, f: 0x71 };

export function makeParts(H) {
  const { analogSensor, digitalToggle, buzzer, led, ledDrive, LED_VF, servo, tsop, bme280, simpleI2c, SSD1306, crc8 } = H;
  const M = {};
  // adds vis() to a model that does not return one
  const withVis = (make, f) => (ctx, part) => { const r = make(ctx, part) || {}; if (!r.vis) r.vis = () => f(part, ctx); return r; };
  const analogNow = (ctx, part) => { ctx.changed(); ctx.sim.refreshAnalog(); };
  // a module is powered when one of its supply pins is wired to a live net (an unwired VCC is an unpowered module)
  const powered = ctx => ['VCC', '5V', 'VDD', 'V3V3', '3V3', 'VIN'].some(p => ctx.has(p) && ctx.high(p));

  // =================================================================================================================
  // 1. Analog-output sensors: one slider sets the output voltage (what a sketch reads with analogRead)
  // [id, pin, label, min, max, step, unit, init, volts(x, vcc), note]
  // =================================================================================================================
  // MODELS: lm35 a1324 seeed-grove-gas-mq2 seeed-grove-gas-mq5 seeed-grove-gas-mq9 dfrobot-ambient-light dfrobot-soil-moisture-analog seeed-grove-moisture-sensor seeed-grove-sound-sensor seeed-grove-loudness-sensor seeed-grove-uv-sensor seeed-grove-rotary-angle seeed-grove-temperature-v1-2
  const GAS = 'relative scale: a real MQ sensor needs a 24 h preheat and its curve depends on the gas and the load resistor';
  const ANA = [
    ['lm35', 'VOUT', 'Temperature', 2, 150, 1, '°C', 25, x => x * 0.01, 'LM35: 10 mV per °C (datasheet); 2 to 150 °C on a single supply'],
    ['a1324', 'VOUT', 'Magnetic field', -600, 600, 10, 'G', 0, (x, vcc) => vcc / 2 + x * 0.005 * vcc / 5, 'A1324: 5 mV per gauss at 5 V, half the supply with no field (ratiometric)'],
    ['seeed-grove-gas-mq2', 'SIG', 'Gas level', 0, 100, 1, '%', 5, (x, vcc) => vcc * (0.05 + 0.85 * x / 100), GAS],
    ['seeed-grove-gas-mq5', 'SIG', 'Gas level', 0, 100, 1, '%', 5, (x, vcc) => vcc * (0.05 + 0.85 * x / 100), GAS],
    ['seeed-grove-gas-mq9', 'SIG', 'Gas level', 0, 100, 1, '%', 5, (x, vcc) => vcc * (0.05 + 0.85 * x / 100), GAS],
    ['dfrobot-ambient-light', 'S', 'Light', 1, 6000, 10, 'lx', 300, (x, vcc) => vcc * x / 6000, 'the wiki gives 0 V to about 5 V over 1 to 6000 lux; the curve between is taken as linear'],
    ['dfrobot-soil-moisture-analog', 'AOUT', 'Soil moisture', 0, 100, 1, '%', 40, (x, vcc) => vcc * (0.05 + 0.85 * x / 100), 'relative scale: the real curve depends on the soil'],
    ['seeed-grove-moisture-sensor', 'SIG', 'Raw reading', 0, 950, 5, '', 300, (x, vcc) => vcc * x / 1023, 'Seeed wiki bands: 0 to 300 dry, 300 to 700 humid, 700 to 950 in water (10-bit reading)'],
    ['seeed-grove-sound-sensor', 'SIG', 'Sound level', 0, 100, 1, '%', 20, (x, vcc) => vcc * (0.05 + 0.85 * x / 100), 'relative scale'],
    ['seeed-grove-loudness-sensor', 'SIG', 'Loudness', 0, 100, 1, '%', 20, (x, vcc) => vcc * (0.05 + 0.85 * x / 100), 'relative scale'],
    ['seeed-grove-uv-sensor', 'SIG', 'UV level', 0, 100, 1, '%', 10, (x, vcc) => vcc * (0.02 + 0.9 * x / 100), 'relative scale'],
    ['seeed-grove-rotary-angle', 'SIG', 'Angle', 0, 300, 1, '°', 150, (x, vcc) => vcc * x / 300, '0 to VCC across 300 degrees, linear (Seeed wiki)'],
  ];
  for (const [id, pin, label, min, max, step, unit, init, volts, note] of ANA)
    M[id] = withVis(analogSensor(pin, label, min, max, step, unit, init, volts, note), p => ({ text: p.state.x + (unit ? ' ' + unit : '') }));

  // Grove temperature sensor V1.2: 100 k NTC (B 4275 in Seeed's sample code) on the high side of a 100 k divider: SIG = VCC / (1 + R/100k)
  // MODELS: seeed-grove-temperature-v1-2
  M['seeed-grove-temperature-v1-2'] = withVis((ctx, part) => {
    part.state = { x: 25 };
    const volts = () => { const T = part.state.x + 273.15, R = 1e5 * Math.exp(4275 * (1 / T - 1 / 298.15)); return clamp(ctx.vcc / (1 + R / 1e5), 0, ctx.vcc); };
    ctx.drive('SIG', { v: volts, avg() { return this.v(); }, r: 10000, prio: 2 });
    part.controls.push({ id: 'x', label: 'Temperature', min: -40, max: 125, step: 1, unit: '°C', value: 25, note: 'NTC 100 kΩ, B = 4275 K (Seeed wiki sample code)', set: v => { part.state.x = v; analogNow(ctx); } });
  }, p => ({ text: p.state.x + ' °C' }));

  // M5Stack units with AOUT + a comparator DOUT
  // MODELS: m5-light m5-angle m5-earth
  const m5analog = (label, unit, hasDout) => (ctx, part) => {
    part.state = { x: 40 };
    ctx.drive('AOUT', { v: () => clamp(ctx.vcc * part.state.x / 100, 0, ctx.vcc), avg() { return this.v(); }, r: 10000, prio: 2 });
    if (hasDout) ctx.drive('DOUT', { v: () => (part.state.x > 50 ? ctx.vcc : 0), avg() { return this.v(); }, r: 100, prio: 2 });
    part.controls.push({ id: 'x', label, min: 0, max: 100, step: 1, unit, value: 40, note: 'relative scale' + (hasDout ? '; DOUT goes high above 50 % (the on-board comparator threshold is a trimmer)' : ''), set: v => { part.state.x = v; analogNow(ctx); } });
  };
  M['m5-light'] = withVis(m5analog('Light', '%', true), p => ({ text: p.state.x + ' %' }));
  M['m5-angle'] = withVis(m5analog('Knob position', '%', false), p => ({ text: p.state.x + ' %' }));
  M['m5-earth'] = withVis(m5analog('Soil moisture', '%', true), p => ({ text: p.state.x + ' %' }));

  // Electret microphone amplifiers: output = bias +- the sound swing. The tone is 1 kHz; the ADC is read once per animation frame,
  // so a sketch that tracks the peak-to-peak value over ~50 ms sees the slider's amplitude.
  // MODELS: max9814 adafruit-max4466-mic-amp sparkfun-electret-mic
  const mic = (pin, bias) => (ctx, part) => {
    part.state = { level: 20 };
    const swing = () => Math.min(bias(ctx.vcc), ctx.vcc - bias(ctx.vcc)) * 0.9 * part.state.level / 100;
    ctx.drive(pin, { v: () => bias(ctx.vcc) + swing() * Math.sin(TAU * 1000 * ctx.cycles() / ctx.hz), avg() { return bias(ctx.vcc); }, r: 1000, prio: 2 });
    part.controls.push({ id: 'level', label: 'Sound level', min: 0, max: 100, step: 1, unit: '%', value: 20, note: 'a 1 kHz tone of this amplitude around the amplifier\'s bias voltage', set: v => { part.state.level = v; } });
  };
  M['max9814'] = withVis(mic('Out', () => 1.25), p => ({ text: 'sound ' + p.state.level + ' %' }));            // MAX9814 datasheet: output biased at 1.25 V
  M['adafruit-max4466-mic-amp'] = withVis(mic('OUT', vcc => vcc / 2), p => ({ text: 'sound ' + p.state.level + ' %' }));   // MAX4466: biased at VCC / 2
  M['sparkfun-electret-mic'] = withVis(mic('AUD', vcc => vcc / 2), p => ({ text: 'sound ' + p.state.level + ' %' }));

  // =================================================================================================================
  // 2. Resistive parts: a real resistance between the two pins, so a divider with a fixed resistor gives the right voltage
  // =================================================================================================================
  // MODELS: resistor ldr-gl5528 ntc-thermistor fsr-402 flex-sensor temt6000
  const resistive = (a, b, control, ohmsOf, text) => (ctx, part) => {
    part.state = { x: control.value };
    ctx.link(a, b, () => ohmsOf(part.state.x, ctx));
    part.controls.push({ id: 'x', ...control, set: v => { part.state.x = v; analogNow(ctx); } });
    return { vis: () => ({ text: text(part.state.x, ohmsOf(part.state.x, ctx)) }) };
  };
  M['resistor'] = (ctx, part) => { ctx.link('L1', 'L2', 220); part.state = { ohms: 220 }; return { vis: () => ({ text: '220 Ω' }) }; };   // the catalog part is the 220 Ω one
  // GL5528: 10 to 20 kΩ at 10 lux (15 k used), 1 MΩ in the dark (datasheet rows); R ~ lux^-0.7 between (the gamma 0.7 of GL55xx photoresistors)
  M['ldr-gl5528'] = resistive('L1', 'L2', { label: 'Light', min: 0, max: 1000, step: 5, unit: 'lx', value: 100, note: 'R = 15 kΩ at 10 lux, falling as lux^-0.7, 1 MΩ in the dark (GL5528 datasheet, gamma assumed 0.7)' },
    lux => (lux < 0.5 ? 1e6 : Math.min(1e6, 15e3 * Math.pow(10 / lux, 0.7))), (lux, r) => lux + ' lx, ' + fmtR(r));
  // NTC 10 kΩ at 25 °C, B(25/85) = 3977 K (component specs): R = R25 exp(B (1/T - 1/T25))
  M['ntc-thermistor'] = resistive('L1', 'L2', { label: 'Temperature', min: -20, max: 120, step: 1, unit: '°C', value: 25, note: '10 kΩ at 25 °C, B = 3977 K (the part\'s specs)' },
    t => 1e4 * Math.exp(3977 * (1 / (t + 273.15) - 1 / 298.15)), (t, r) => t + ' °C, ' + fmtR(r));
  // FSR 402: no force = open (> 1 MΩ); conductance roughly proportional to force; 30 kΩ at 1 N is a modelling choice
  M['fsr-402'] = resistive('L1', 'L2', { label: 'Force', min: 0, max: 20, step: 0.5, unit: 'N', value: 0, note: 'approximate: conductance proportional to force (about 30 kΩ at 1 N); open circuit with no force' },
    f => (f < 0.2 ? 1e7 : Math.min(1e7, 3e4 / f)), (f, r) => f + ' N, ' + fmtR(r));
  // flex sensor: 10 kΩ flat, 60 to 110 kΩ bent (component specs); 85 kΩ at 90 degrees, linear in between
  M['flex-sensor'] = resistive('L1', 'L2', { label: 'Bend', min: 0, max: 90, step: 1, unit: '°', value: 0, note: '10 kΩ flat, about 85 kΩ at 90° (the 60 to 110 kΩ range of the spec), linear in between' },
    a => 1e4 + 75e3 * a / 90, (a, r) => a + '°, ' + fmtR(r));
  // TEMT6000: phototransistor, 20 µA at 20 lx (datasheet test row) so about 1 µA per lux. It is a current source; here it is the resistance
  // that passes that current at 5 V, which gives the right voltage across a load resistor while the transistor is not saturated.
  M['temt6000'] = resistive('C', 'E', { label: 'Light', min: 0, max: 1000, step: 5, unit: 'lx', value: 100, note: 'about 1 µA per lux (20 µA at 20 lx, datasheet); modelled as the equivalent resistance at 5 V' },
    lux => (lux < 1 ? 5e7 : Math.min(5e7, 5 / (lux * 1e-6))), (lux, r) => lux + ' lx, ' + fmtR(r));

  // =================================================================================================================
  // 3. Digital-output sensors and inputs (a toggle in the panel, or a click in 3D)
  // =================================================================================================================
  // [id, pin, label, activeHigh, momentary]  polarity from each part's own page (wiki / datasheet text)
  // MODELS: seeed-grove-pir-motion seeed-grove-adjustable-pir m5-pir seeed-grove-tilt-switch seeed-grove-collision-sensor seeed-grove-magnetic-switch seeed-grove-flame-sensor seeed-grove-line-finder dfrobot-ir-obstacle seeed-grove-ir-distance-interrupter seeed-grove-infrared-reflective-sensor seeed-grove-button seeed-grove-water-sensor m5-hall
  const DIG = [
    ['seeed-grove-pir-motion', 'SIG', 'Motion seen (SIG goes HIGH)', true, false],
    ['seeed-grove-adjustable-pir', 'SIG', 'Motion seen (SIG goes HIGH)', true, false],
    ['m5-pir', 'DOUT', 'Motion seen (DOUT goes HIGH)', true, false],
    ['seeed-grove-tilt-switch', 'SIG', 'Module upright (SIG goes HIGH)', true, false],
    ['seeed-grove-collision-sensor', 'SIG', 'Hit (SIG goes LOW)', false, true],
    ['seeed-grove-magnetic-switch', 'SIG', 'Magnet near (SIG goes HIGH)', true, false],
    ['seeed-grove-flame-sensor', 'SIG', 'Flame seen (SIG goes LOW)', false, false],
    ['seeed-grove-line-finder', 'SIG', 'Over a black line (SIG goes HIGH)', true, false],
    ['dfrobot-ir-obstacle', 'OUT', 'Obstacle in front (OUT goes LOW)', false, false],
    ['seeed-grove-ir-distance-interrupter', 'SIG', 'Reflected light seen (SIG goes HIGH)', true, false],
    ['seeed-grove-infrared-reflective-sensor', 'SIG', 'Reflection seen (SIG goes LOW)', false, false],
    ['seeed-grove-button', 'SIG', 'Pressed (SIG goes HIGH)', true, true],
    ['seeed-grove-water-sensor', 'SIG', 'Water on the wires (SIG goes LOW)', false, false],
    ['m5-hall', 'DOUT', 'Magnet near (DOUT goes LOW)', false, false],
  ];
  for (const [id, pin, label, hi, mom] of DIG) M[id] = withVis(digitalToggle(pin, label, hi, mom), (p, ctx) => ({ glow: [0.3, 1, 0.4], level: p.state.on ? 0.8 : 0, text: p.state.on ? label.replace(/ \(.*/, '') : '' }));

  // DRV5023 Hall switch: open-drain output, pulls LOW near a magnet and floats otherwise (the sketch's INPUT_PULLUP makes it read HIGH)
  // MODELS: drv5023
  M['drv5023'] = withVis((ctx, part) => {
    part.state = { on: false };
    ctx.drive('OUT', { v: () => (part.state.on ? 0 : null), avg() { return this.v(); }, r: 50, prio: 2 });
    part.controls.push({ id: 'on', label: 'Magnet near (OUT pulled LOW)', kind: 'toggle', value: false, set: v => { part.state.on = !!v; ctx.changed(); } });
    return { interact: { kind: 'button', set: v => { part.state.on = !!v; ctx.changed(); } } };
  }, p => ({ glow: [0.3, 1, 0.4], level: p.state.on ? 0.8 : 0, text: p.state.on ? 'magnet near' : '' }));

  // Omron D2F micro switch: C-NO closes while pressed, C-NC opens
  // MODELS: omron-d2f
  M['omron-d2f'] = withVis((ctx, part) => {
    part.state = { down: false };
    const no = ctx.switchOf('C', 'NO'), nc = ctx.has('NC') ? ctx.switchOf('C', 'NC') : () => {}; nc(true);
    const set = v => { part.state.down = !!v; no(!!v); nc(!v); };
    part.controls.push({ id: 'down', label: 'Press the lever', kind: 'toggle', value: false, set });
    return { interact: { kind: 'button', set } };
  }, p => ({ text: p.state.down ? 'pressed' : '' }));

  // Grove IR receiver: the same demodulating receiver as the TSOP38238 (output idles HIGH, a NEC frame pulls it LOW)
  // MODELS: seeed-grove-infrared-receiver
  M['seeed-grove-infrared-receiver'] = (ctx, part) => tsop(ctx, part, 'SIG');

  // =================================================================================================================
  // 4. Sounders
  // =================================================================================================================
  // MODELS: passive-buzzer m5-buzzer piezo-disc-27mm active-buzzer
  const sound = (make) => (ctx, part) => { const r = make(ctx, part) || {}; r.vis = () => ({ glow: [1, 0.8, 0.2], level: part.state.freq ? 0.7 : 0, text: part.state.freq ? Math.round(part.state.freq) + ' Hz' : '' }); return r; };
  M['passive-buzzer'] = sound((ctx, part) => buzzer(ctx, part, 'PLUS'));      // a square wave on PLUS (tone()), MINUS to ground
  M['m5-buzzer'] = sound((ctx, part) => buzzer(ctx, part, 'SIG'));
  M['piezo-disc-27mm'] = sound((ctx, part) => buzzer(ctx, part, 'W1'));
  // active buzzer: its own oscillator, 2300 +- 300 Hz, runs whenever PLUS is HIGH relative to MINUS (component specs)
  M['active-buzzer'] = sound((ctx, part) => {
    part.state = { freq: 0 };
    const grounded = () => !ctx.has('MINUS') || !ctx.high('MINUS');
    return { snap() { part.state.freq = ctx.high('PLUS') && grounded() ? 2300 : 0; } };
  });

  // =================================================================================================================
  // 5. Relays: coil -> contacts. A module relay switches on its SIG / IN pin; the bare SRD-05VDC needs 3.75 V (75 % of 5 V, the usual
  // SRD pick-up figure) across COIL_1/COIL_2 and releases below 0.5 V.
  // =================================================================================================================
  // MODELS: relay-srd-05vdc dfrobot-gravity-digital-relay seeed-grove-2-coil-latching-relay seeed-grove-dry-reed-relay m5-relay
  const relay = (sig) => (ctx, part) => {
    const st = part.state = { on: false, clicks: 0 };
    const no = ctx.has('NO') && ctx.has('COM') ? ctx.switchOf('COM', 'NO') : () => {};
    const nc = ctx.has('NC') && ctx.has('COM') && sig === 'COIL' ? ctx.switchOf('COM', 'NC') : () => {};
    nc(true);
    const set = on => { if (on === st.on) return; st.on = on; st.clicks++; no(on); nc(!on); };
    const evalCoil = () => {
      if (sig === 'COIL') { const a = ctx.v('COIL_1'), b = ctx.v('COIL_2'); const dv = a == null || b == null ? 0 : Math.abs(a - b); set(st.on ? dv > 0.5 : dv >= 3.75); }
      else set(ctx.high(sig) && powered(ctx));
    };
    if (sig === 'COIL') { ctx.watch('COIL_1', () => evalCoil()); ctx.watch('COIL_2', () => evalCoil()); } else { ctx.watch(sig, () => evalCoil()); for (const p of ['VCC', '5V']) if (ctx.has(p)) ctx.watch(p, () => evalCoil()); }
    evalCoil();
    return { snap: evalCoil, status: () => 'relay clicks: ' + st.clicks, vis: () => ({ glow: [0.2, 1, 0.35], level: st.on ? 0.9 : 0, text: st.on ? 'energised' : 'off' }) };
  };
  M['relay-srd-05vdc'] = relay('COIL');
  M['dfrobot-gravity-digital-relay'] = relay('D');
  M['seeed-grove-2-coil-latching-relay'] = relay('SIG');
  M['seeed-grove-dry-reed-relay'] = relay('SIG');
  M['m5-relay'] = relay('DIN');

  // =================================================================================================================
  // 6. Loads: motors, fans, electromagnet, MOSFET module (powered through their own VCC / 5V pin, switched by SIG; PWM gives a duty)
  // =================================================================================================================
  // MODELS: seeed-grove-vibration-motor dfrobot-vibration-motor m5-vibrator m5-fan seeed-grove-electromagnet
  const load = (sig, prop, color, word) => (ctx, part) => {
    const st = part.state = { duty: 0 };
    return { snap() { const t = ctx.sim.thev(ctx.node(sig), 'avg'), v = t ? t.v : 0, on = powered(ctx); st.duty = on ? clamp(v / ctx.vcc, 0, 1) : 0; },
      status: () => (st.duty > 0.02 ? word + ' ' + Math.round(st.duty * 100) + ' %' : ''),
      vis: () => ({ prop, spin: st.duty * 40, glow: color, level: prop ? 0 : st.duty, text: st.duty > 0.02 ? word + ' ' + Math.round(st.duty * 100) + ' %' : 'off' }) };
  };
  M['seeed-grove-vibration-motor'] = load('SIG', 'weight', [1, 0.5, 0.2], 'vibrating');
  M['dfrobot-vibration-motor'] = load('SIG', 'weight', [1, 0.5, 0.2], 'vibrating');
  M['m5-vibrator'] = load('DIN', 'weight', [1, 0.5, 0.2], 'vibrating');
  M['m5-fan'] = load('DIN', 'fan', [1, 1, 1], 'spinning');
  M['seeed-grove-electromagnet'] = load('SIG', null, [0.3, 0.5, 1], 'magnetised');
  // Grove MOSFET: SIG HIGH connects VIN to VOUT (the load's supply passes through); the load hangs on VOUT
  // MODELS: seeed-grove-mosfet
  M['seeed-grove-mosfet'] = (ctx, part) => {
    part.state = { on: false };
    ctx.drive('VOUT', { v: () => (part.state.on ? ctx.v('VIN') : null), avg() { return this.v(); }, r: 5, prio: 2 });
    ctx.watch('SIG', lv => { part.state.on = lv; ctx.changed(); });
    part.state.on = ctx.high('SIG');
    return { vis: () => ({ glow: [0.3, 1, 0.4], level: part.state.on ? 0.8 : 0, text: part.state.on ? 'VIN -> VOUT closed' : 'open' }) };
  };

  // =================================================================================================================
  // 7. LEDs by colour (the 5 mm red one lives in sim.js); bi-colour; IR
  // =================================================================================================================
  // MODELS: wp7104srd-3mm-red wp7113qbc-blue-5mm wp7113qwc-white-5mm led-bicolour-5mm ir-led-tsal6200
  const RGBC = { red: [1, 0.12, 0.06], blue: [0.15, 0.35, 1], white: [1, 0.95, 0.85] };
  const colourLed = color => (ctx, part) => { const r = led(color)(ctx, part); r.vis = () => ({ glow: RGBC[color], level: part.state.b, text: part.state.over ? 'too much current' : '' }); return r; };
  M['wp7104srd-3mm-red'] = colourLed('red');
  M['wp7113qbc-blue-5mm'] = colourLed('blue');
  M['wp7113qwc-white-5mm'] = colourLed('white');
  // bi-colour: two LEDs (red AR, green AG) sharing the cathode K
  M['led-bicolour-5mm'] = (ctx, part) => {
    part.state = { red: 0, green: 0, b: 0, i: 0, over: false };
    return { snap() { const r = ledDrive(ctx.sim, ctx.node('AR'), ctx.node('K'), LED_VF.red), g = ledDrive(ctx.sim, ctx.node('AG'), ctx.node('K'), LED_VF.green);
        Object.assign(part.state, { red: r.b, green: g.b, b: Math.max(r.b, g.b), i: r.i + g.i, over: r.over || g.over }); },
      vis: () => { const s = part.state, m = Math.max(s.red, s.green, 1e-3); return { glow: [s.red / m + 0.1 * s.green / m, s.green / m * 0.9 + 0.1 * s.red / m, 0.05], level: Math.min(1, m), text: s.over ? 'too much current' : '' }; } };
  };
  // IR LED (940 nm): invisible; the model shows the current as a violet glow so the visitor can tell it is lit
  M['ir-led-tsal6200'] = (ctx, part) => {
    part.state = { b: 0, i: 0, over: false };
    return { snap() { const r = ledDrive(ctx.sim, ctx.node('A'), ctx.node('K'), 1.35); Object.assign(part.state, { b: r.b, i: r.i, over: r.over }); },   // TSAL6200 forward voltage 1.35 V at 100 mA (datasheet)
      vis: () => ({ glow: [0.6, 0.2, 1], level: part.state.b, text: part.state.b > 0.02 ? 'IR on (invisible)' : '' }) };
  };

  // =================================================================================================================
  // 8. Servos (same pulse decoding as the SG90)
  // =================================================================================================================
  // MODELS: servo-mg996r seeed-grove-servo
  for (const id of ['servo-mg996r', 'seeed-grove-servo']) M[id] = (ctx, part) => { const r = servo(ctx, part) || {}; r.vis = () => ({ arm: part.state.angle, text: Math.round(part.state.angle) + '°' }); return r; };

  // =================================================================================================================
  // 9. Addressable LEDs: any number of pixels in a chain (each WS2812B passes the data after its own 24 bits on to DOUT)
  // =================================================================================================================
  // MODELS: ws2812b m5-rgb m5-neohex
  const pixelChain = (n, din, dout, layout) => (ctx, part) => {
    const px = Array.from({ length: n }, () => [0, 0, 0]);
    const st = part.state = { pixels: px, rgb: px[0], ver: 0, count: n };
    let rise = 0, bits = 0, acc = 0, lastEdge = 0, fwd = false;
    const thr = ctx.hz * 0.6e-6;                                  // WS2812B datasheet: a 0 is ~0.4 µs high, a 1 ~0.8 µs
    if (dout && ctx.has(dout)) ctx.drive(dout, { v: () => (fwd && ctx.high(din) ? ctx.vcc : 0), avg() { return this.v(); }, r: 50, prio: 2 });
    ctx.watch(din, (lv, t) => {
      if (lv) { if (t - lastEdge > ctx.hz * 50e-6) { bits = 0; acc = 0; fwd = false; } rise = t; lastEdge = t; if (fwd) ctx.changed(); return; }
      lastEdge = t; acc = ((acc << 1) | ((t - rise) > thr ? 1 : 0)) & 0xffffff; bits++;
      if (bits % 24 === 0 && bits <= n * 24) { const i = bits / 24 - 1; px[i] = [acc >> 8 & 255, acc >> 16 & 255, acc & 255].map(v => v / 255); acc = 0; st.rgb = px[0]; st.ver++; }   // GRB order
      if (bits >= n * 24 && !fwd && dout) fwd = true;
      if (fwd) ctx.changed();
    });
    const overlay = layout && { w: layout.w, h: layout.h, ver: () => st.ver, draw: g => layout.draw(g, px) };
    return { overlay, vis: () => { const m = px.reduce((s, c) => [s[0] + c[0], s[1] + c[1], s[2] + c[2]], [0, 0, 0]).map(v => v / n), mx = Math.max(...m, 1e-3); return { glow: overlay ? undefined : m.map(v => v / mx), level: overlay ? 0 : Math.min(1, mx * 1.3) }; } };
  };
  const hexRows = [4, 5, 6, 7, 6, 5, 4];
  M['ws2812b'] = pixelChain(1, 'DIN', 'DOUT');
  M['m5-rgb'] = pixelChain(3, 'LED', null, { w: 120, h: 40, draw: (g, px) => { g.fillStyle = '#101216'; g.fillRect(0, 0, 120, 40); px.forEach((c, i) => { g.fillStyle = `rgb(${c.map(v => Math.round(30 + v * 225)).join(',')})`; g.beginPath(); g.arc(20 + i * 40, 20, 14, 0, TAU); g.fill(); }); } });
  M['m5-neohex'] = pixelChain(37, 'LED_SIGNAL', null, { w: 140, h: 140, draw: (g, px) => {
    g.fillStyle = '#101216'; g.fillRect(0, 0, 140, 140); let k = 0;
    hexRows.forEach((cnt, r) => { for (let c = 0; c < cnt; c++, k++) { const x = 70 + (c - (cnt - 1) / 2) * 17, y = 20 + r * 16.5; g.fillStyle = `rgb(${px[k].map(v => Math.round(30 + v * 225)).join(',')})`; g.beginPath(); g.arc(x, y, 6.5, 0, TAU); g.fill(); } });
  } });

  // =================================================================================================================
  // 10. 74HC165 parallel-in serial-out register (SH/LD low loads A..H; each CLK rising edge shifts toward QH)
  // =================================================================================================================
  // MODELS: 74hc165 74hct165 74ls165a
  const pin165 = (ctx, a, b) => (ctx.has(a) ? a : b);
  const shift165 = (ctx, part) => {
    const LD = pin165(ctx, 'SH_LD', 'SHLD'), INH = pin165(ctx, 'CLK_INH', 'CLKINH'), QN = pin165(ctx, 'QH_N', 'QHN');
    const st = part.state = { reg: 0 };
    const load = () => { let v = 0; 'ABCDEFGH'.split('').forEach((p, i) => { if (ctx.has(p) && ctx.high(p)) v |= 1 << i; }); st.reg = v; };   // A = bit 0, H = bit 7 = the QH output
    ctx.drive('QH', { v: () => (st.reg >> 7 & 1 ? ctx.vcc : 0), avg() { return this.v(); }, vhi: ctx.vcc, r: 60, prio: 2 });
    if (ctx.has(QN)) ctx.drive(QN, { v: () => (st.reg >> 7 & 1 ? 0 : ctx.vcc), avg() { return this.v(); }, vhi: ctx.vcc, r: 60, prio: 2 });
    ctx.watch(LD, lv => { if (!lv) { load(); ctx.changed(); } });
    for (const p of 'ABCDEFGH') if (ctx.has(p)) ctx.watch(p, () => { if (ctx.has(LD) && !ctx.high(LD)) { load(); ctx.changed(); } });
    ctx.watch('CLK', lv => {
      if (!lv || (ctx.has(INH) && ctx.high(INH)) || !ctx.high(LD)) return;
      const bit = ctx.has('SER') && ctx.high('SER') ? 1 : 0;
      return () => { st.reg = ((st.reg << 1) | bit) & 255; ctx.changed(); };
    });
    return { status: () => '74HC165 register: ' + st.reg.toString(2).padStart(8, '0') };
  };
  for (const id of ['74hc165', '74hct165', '74ls165a']) M[id] = shift165;

  // =================================================================================================================
  // 11. Stepper / motor driver boards: STEP counting for the A4988 family, H-bridge outputs for the DC drivers
  // =================================================================================================================
  // MODELS: pololu-a4988 pololu-drv8825 sparkfun-easy-driver sparkfun-big-easy-driver
  // A4988 microstep table (datasheet): MS1 MS2 MS3 = 000 full, 100 half, 010 quarter, 110 eighth, 111 sixteenth. DRV8825 has M0-M2 with 32 steps; EasyDrivers use MS1/MS2.
  const stepDriver = (names) => (ctx, part) => {
    const st = part.state = { steps: 0, dir: 1, micro: 1, deg: 0 };
    const hi = n => ctx.has(n) && ctx.high(n), has = n => ctx.has(n);
    const enabled = () => !(has(names.en) && hi(names.en)) && !(has(names.sleep) && !hi(names.sleep)) && !(has(names.reset) && !hi(names.reset));
    const microstep = () => names.ms(hi, has);
    ctx.watch(names.step, lv => { if (!lv || !enabled()) return; st.micro = microstep(); st.dir = hi(names.dir) ? 1 : -1; st.steps += st.dir; st.deg += st.dir * 1.8 / st.micro; });
    return { status: () => 'step driver: ' + st.steps + ' pulses (1/' + st.micro + ' step each)', vis: () => ({ spin: 0, text: st.steps + ' pulses, 1/' + st.micro + ' step, ' + (st.dir > 0 ? 'DIR high' : 'DIR low') + (enabled() ? '' : ' (disabled)') }) };
  };
  const A4988 = [1, 2, 4, 8, 1, 1, 1, 16];       // MS1 + 2 MS2 + 4 MS3; 000 full, 100 half, 010 quarter, 110 eighth, 111 sixteenth (A4988 datasheet); other codes are not in the table
  M['pololu-a4988'] = stepDriver({ step: 'STEP', dir: 'DIR', en: 'EN', sleep: 'SLP', reset: 'RST', ms: hi => A4988[(hi('MS1') ? 1 : 0) | (hi('MS2') ? 2 : 0) | (hi('MS3') ? 4 : 0)] });   // MS pins have pull-downs: open = full step
  M['pololu-drv8825'] = stepDriver({ step: 'STEP', dir: 'DIR', en: 'EN', sleep: 'SLP', reset: 'RST', ms: hi => [1, 2, 4, 8, 16, 32, 32, 32][(hi('M0') ? 1 : 0) | (hi('M1') ? 2 : 0) | (hi('M2') ? 4 : 0)] });
  // EasyDriver: MS1 MS2 LL full, HL half, LH quarter, HH eighth; unwired pins sit at the default (eighth steps, the guide's truth table). Big Easy: the A4988 table, default sixteenth.
  M['sparkfun-easy-driver'] = stepDriver({ step: 'STEP', dir: 'DIR', en: 'ENABLE', sleep: 'SLEEP', reset: 'RESET', ms: (hi, has) => { const h = n => (has(n) ? hi(n) : true); return [1, 2, 4, 8][(h('MS1') ? 1 : 0) | (h('MS2') ? 2 : 0)]; } });
  M['sparkfun-big-easy-driver'] = stepDriver({ step: 'STEP', dir: 'DIR', en: 'ENABLE', sleep: 'SLEEP', reset: 'RESET', ms: (hi, has) => { const h = n => (has(n) ? hi(n) : true); return A4988[(h('MS1') ? 1 : 0) | (h('MS2') ? 2 : 0) | (h('MS3') ? 4 : 0)]; } });

  // =================================================================================================================
  // 12. HX711 24-bit load-cell ADC: DAT goes LOW when a conversion is ready; 24 CLK pulses clock it out MSB first, the 25th..27th pick the gain
  // =================================================================================================================
  // MODELS: sparkfun-hx711
  M['sparkfun-hx711'] = withVis((ctx, part) => {
    const st = part.state = { pct: 0, gain: 128, ready: true };
    let sr = 0, n = 0, riseAt = 0, out = null, lastFall = 0;
    // 1 mV/V cell: full load = 1 mV x VCC across the bridge; full scale of the ADC is +-0.5 x VCC / gain, 2^23 counts (HX711 datasheet)
    const raw = () => clamp(Math.round(0.002 * st.gain * 8388607 * st.pct / 100), -8388608, 8388607);
    ctx.drive('DAT', { v: () => (out != null ? out : st.ready ? 0 : ctx.vcc), avg() { return this.v(); }, r: 100, prio: 2 });
    const finish = () => {                                         // 25..27 clocks seen: the number of extra pulses picks the next gain, then DAT stays HIGH until the next conversion (10 samples/s)
      st.gain = n === 25 ? 128 : n === 26 ? 32 : 64; n = 0; out = null; st.ready = false; ctx.changed();
      ctx.after(ctx.us(100000), () => { st.ready = true; sr = raw() & 0xffffff; ctx.changed(); });
    };
    ctx.watch('CLK', (lv, t) => {
      if (lv) { riseAt = t; if (!st.ready && n === 0) return; out = n < 24 ? ((sr >> (23 - n)) & 1 ? ctx.vcc : 0) : ctx.vcc; n++; ctx.changed(); return; }
      if ((t - riseAt) / ctx.hz * 1e6 > 60) { n = 0; out = null; st.ready = true; sr = raw() & 0xffffff; ctx.changed(); return; }       // CLK high for more than 60 us: power down; it wakes up ready
      lastFall = t;
      if (n >= 25) { const mark = n; ctx.after(ctx.us(30), () => { if (n === mark && lastFall === t) finish(); }); }
    });
    sr = raw() & 0xffffff;
    part.controls.push({ id: 'pct', label: 'Load on the cell', min: 0, max: 100, step: 1, unit: '%', value: 0, note: 'percent of the rated load of the cell; assumes a 1 mV/V bar cell (the count follows the HX711 gain)', set: v => { st.pct = v; if (st.ready) sr = raw() & 0xffffff; } });
    return { status: () => 'HX711 raw ' + raw() };
  }, p => ({ text: p.state.pct + ' % load' }));

  // H-bridge motor drivers: the OUT pins become real drivers, so a motor or LED wired across them gets the right voltage.
  // TB6612FNG: IN1 IN2 = 10 forward (O1 high, O2 low), 01 reverse, 11 short brake (both low), 00 stop (high impedance); PWM scales; STBY low = off.
  // MODELS: sparkfun-tb6612fng pololu-drv8833
  const bridge = (spec) => (ctx, part) => {
    const st = part.state = { a: 0, b: 0 };
    const chan = (i1, i2, pwm, o1, o2, supply, key) => {
      const duty = () => (pwm && ctx.has(pwm) ? clamp((ctx.sim.thev(ctx.node(pwm), 'avg')?.v ?? 0) / ctx.vcc, 0, 1) : 1);
      const mode = () => { if (spec.standby && ctx.has(spec.standby) && !ctx.high(spec.standby)) return 'off'; const a = ctx.has(i1) && ctx.high(i1), b = ctx.has(i2) && ctx.high(i2); return a && !b ? 'fwd' : b && !a ? 'rev' : a && b ? 'brake' : 'coast'; };
      const vm = () => ctx.v(supply) ?? 0;
      const level = hi => () => { const m = mode(); if (m === 'off' || m === 'coast') return null; if (m === 'brake') return 0; return ((hi === (m === 'fwd')) ? vm() * duty() : 0); };
      if (ctx.has(o1)) ctx.drive(o1, { v: level(true), avg() { return this.v(); }, r: 1, prio: 2 });
      if (ctx.has(o2)) ctx.drive(o2, { v: level(false), avg() { return this.v(); }, r: 1, prio: 2 });
      return () => { const m = mode(); st[key] = m === 'fwd' ? duty() : m === 'rev' ? -duty() : 0; return m; };
    };
    const ca = chan(...spec.A, spec.supply, 'a'), cb = chan(...spec.B, spec.supply, 'b');
    for (const p of [...spec.A.slice(0, 3), ...spec.B.slice(0, 3), spec.standby].filter(p => p && ctx.has(p))) ctx.watch(p, () => ctx.changed());
    const txt = () => { ca(); cb(); const f = v => (Math.abs(v) < 0.01 ? 'stop' : (v > 0 ? 'fwd ' : 'rev ') + Math.round(Math.abs(v) * 100) + '%'); return 'A ' + f(st.a) + ' | B ' + f(st.b); };
    return { snap() { ca(); cb(); }, status: () => 'H-bridge ' + txt(), vis: () => ({ text: txt() }) };
  };
  M['sparkfun-tb6612fng'] = bridge({ A: ['AI1', 'AI2', 'PWMA', 'A01', 'A02'], B: ['BI1', 'BI2', 'PWMB', 'B01', 'B02'], supply: 'VM', standby: 'ST' });
  // DRV8833: xIN1 / xIN2 steer, a PWM on either one sets the speed; here IN1 high + IN2 low = forward, the reverse otherwise (SLP low = sleep)
  M['pololu-drv8833'] = bridge({ A: ['AIN1', 'AIN2', null, 'AOUT1', 'AOUT2'], B: ['BIN1', 'BIN2', null, 'BOUT1', 'BOUT2'], supply: 'VMM', standby: 'SLP' });

  // =================================================================================================================
  // 13. TM1637 4-digit display (two-wire, not I2C): start = DIO falls while CLK is high, bytes LSB first, the chip pulls DIO low for the ACK clock,
  // stop = DIO rises while CLK is high. Commands: 0x40 auto-increment write, 0x44 fixed address, 0xC0+n address, 0x80+ display control (0x88 on).
  // =================================================================================================================
  // MODELS: seeed-grove-4-digit-display
  M['seeed-grove-4-digit-display'] = (ctx, part) => {
    const st = part.state = { ram: new Uint8Array(6), on: false, bright: 0, ver: 0 };
    let started = false, bits = 0, cur = 0, addr = 0, fixed = false, pull = false, lastClk = ctx.high('CLK'), lastDio = ctx.high('DIO'), inData = false, nth = 0;
    ctx.drive('DIO', { v: () => (pull ? 0 : null), avg() { return this.v(); }, r: 200, prio: 2 });
    // the module's DIO and CLK idle HIGH (the TM1637 DIO is open-drain, the modules carry pull-up resistors); modelled as 10 k pull-ups
    for (const p of ['DIO', 'CLK']) ctx.drive(p, { weak: true, v: () => ctx.vcc, avg() { return ctx.vcc; }, r: 10000 });
    const byte = b => {
      if (b === 0x40 || b === 0x44) { fixed = b === 0x44; inData = false; }
      else if (b >= 0xc0 && b <= 0xc5) { addr = b & 7; inData = true; }
      else if (b >= 0x80 && b <= 0x8f) { st.on = !!(b & 8); st.bright = b & 7; st.ver++; }
      else if (inData) { if (addr < 6) st.ram[addr] = b; st.ver++; if (!fixed) addr = (addr + 1) % 6; }
    };
    const onEdge = () => {
      const clk = ctx.high('CLK'), dio = ctx.high('DIO'), pc = lastClk, pd = lastDio;
      lastClk = clk; lastDio = dio;                                                                                    // first: our own ACK pull re-enters this function
      if (clk && pc && pd && !dio && !pull) { started = true; bits = 0; cur = 0; }                                       // start (our own ACK pull is ignored)
      else if (clk && pc && !pd && dio && !pull) { started = false; inData = false; }                                    // stop
      else if (clk && !pc && started) { if (bits < 8) { cur |= (dio ? 1 : 0) << bits; bits++; } }                       // data bit sampled on CLK rising
      else if (!clk && pc && started) {
        if (pull) { pull = false; bits = 0; cur = 0; ctx.changed(); }                                                    // end of the ACK clock
        else if (bits === 8) { byte(cur); pull = true; ctx.changed(); }                                                  // 8th clock fell: acknowledge
      }
    };
    ctx.watch('CLK', () => { onEdge(); }); ctx.watch('DIO', () => { onEdge(); });
    return { overlay: { w: 200, h: 80, ver: () => st.ver, draw: g => { g.fillStyle = '#0b0707'; g.fillRect(0, 0, 200, 80); for (let i = 0; i < 4; i++) drawSeg7(g, 12 + i * 46, 12, 30, 56, st.on ? st.ram[i] : 0); if (st.on && st.ram[1] & 0x80) { g.fillStyle = '#ff3a2a'; g.fillRect(12 + 46 + 30 + 6, 28, 5, 5); g.fillRect(12 + 46 + 30 + 6, 46, 5, 5); } } },
      status: () => 'TM1637 ' + (st.on ? 'on' : 'off') + ', brightness ' + st.bright };
  };

  // =================================================================================================================
  // 14. Common-anode single 7-segment digit (SA52-11EWA): each segment is an LED from the common anode to its pin
  // =================================================================================================================
  // MODELS: sa52-11ewa-7seg
  M['sa52-11ewa-7seg'] = (ctx, part) => {
    const segs = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'DP'];
    const st = part.state = { seg: segs.map(() => 0), ver: 0 }; let sig = '';
    const com = ctx.has('COM_3') ? 'COM_3' : 'COM_8';
    return { snap() { segs.forEach((s, i) => { st.seg[i] = ctx.has(s) ? ledDrive(ctx.sim, ctx.node(com), ctx.node(s), LED_VF.red).b : 0; }); const k = st.seg.map(v => v.toFixed(1)).join(); if (k !== sig) { sig = k; st.ver++; } },
      overlay: { w: 90, h: 120, ver: () => st.ver, draw: g => { g.fillStyle = '#0b0707'; g.fillRect(0, 0, 90, 120); let m = 0; st.seg.forEach((v, i) => { if (v > 0.15) m |= 1 << i; }); drawSeg7(g, 14, 10, 50, 100, m); } } };
  };

  // =================================================================================================================
  // I2C parts. A device joins the bus only when its SDA and SCL pins are wired to the board's (ctx.i2cBus), like the models in sim.js.
  // =================================================================================================================
  const onBus = (ctx, addr, dev, sda = ['SDA'], scl = ['SCL']) => { const bus = ctx.i2cBus(sda, scl); if (bus) bus.devs.set(addr, dev); return bus; };
  const crc31 = bytes => { let c = 0xff; for (const b of bytes) { c ^= b; for (let i = 0; i < 8; i++) c = c & 0x80 ? ((c << 1) ^ 0x31) & 255 : (c << 1) & 255; } return c; };   // SHT3x / AHT20: x^8+x^5+x^4+1, init 0xFF
  const crcHtu = bytes => { let c = 0; for (const b of bytes) { c ^= b; for (let i = 0; i < 8; i++) c = c & 0x80 ? ((c << 1) ^ 0x31) & 255 : (c << 1) & 255; } return c; };           // HTU21D: same polynomial, init 0
  const bcd = n => (Math.floor(n / 10) << 4) | (n % 10), unbcd = v => (v >> 4) * 10 + (v & 15);

  // BMP280 = the BME280 model with chip id 0x58 and no humidity (same registers, calibration layout and compensation formulas)
  // MODELS: bmp280
  M['bmp280'] = (ctx, part) => bme280(ctx, part, 0x58);

  // BH1750 (datasheet): no register pointer, one-byte commands: 0x01 power on, 0x07 reset, 0x10 / 0x11 / 0x13 continuous, 0x20 / 0x21 / 0x23 one-time,
  // 0x40 | MT[7:5], 0x60 | MT[4:0] set the measurement time (default 69). A read returns the 16-bit count, MSB first: lux = count / 1.2 (H2 modes: / 2 more).
  // ADDR high selects 0x5C, low or open 0x23.
  // MODELS: bh1750
  M['bh1750'] = withVis((ctx, part) => {
    part.state = { lux: 250 }; let mt = 69, mode = 0x10, hiByte = true;
    const raw = () => clamp(Math.round(part.state.lux * 1.2 * (mt / 69) * ((mode & 0x0f) === 1 ? 2 : 1)), 0, 65535);
    const dev = { start() { hiByte = true; }, stop() {}, read() { const r = raw(), v = hiByte ? r >> 8 : r & 255; hiByte = !hiByte; return v; },
      write(b) { if ((b & 0xe0) === 0x40) mt = (mt & 0x1f) | ((b & 7) << 5); else if ((b & 0xe0) === 0x60) mt = (mt & 0xe0) | (b & 0x1f); else if (b === 0x10 || b === 0x11 || b === 0x13 || b === 0x20 || b === 0x21 || b === 0x23) mode = b; return true; } };
    onBus(ctx, ctx.has('ADDR') && ctx.high('ADDR') ? 0x5c : 0x23, dev);
    part.controls.push({ id: 'lux', label: 'Light', min: 0, max: 20000, step: 10, unit: 'lx', value: 250, set: v => { part.state.lux = v; } });
  }, p => ({ text: p.state.lux + ' lx' }));

  // SHT31-D (datasheet): 16-bit commands, MSB first. 0x2400 / 0x2C06 / 0x2416 single shot -> 6 bytes T(2) crc H(2) crc; 0xF32D status (3 bytes); 0x30A2 reset;
  // 0x3041 clear status; 0x306D / 0x3066 heater on / off. T = -45 + 175 raw / 65535, RH = 100 raw / 65535, CRC-8 poly 0x31 init 0xFF. ADR high = 0x45.
  // MODELS: sht31
  M['sht31'] = withVis((ctx, part) => {
    part.state = { t: 24, h: 45 }; let cmd = 0, nb = 0, buf = [], idx = 0, heater = false;
    const frame = () => { const t = Math.round((part.state.t + 45) / 175 * 65535), h = Math.round(part.state.h / 100 * 65535); const a = [t >> 8, t & 255], b = [h >> 8, h & 255]; return [...a, crc31(a), ...b, crc31(b)]; };
    const status = () => { const v = heater ? 0x2000 : 0; return [v >> 8, v & 255, crc31([v >> 8, v & 255])]; };
    const dev = { start() { nb = 0; cmd = 0; idx = 0; },
      stop() {},
      write(b) { if (nb < 2) { cmd = (cmd << 8) | b; nb++; if (nb === 2) { if (cmd === 0x306d) heater = true; else if (cmd === 0x3066) heater = false; else if ((cmd >> 8) === 0x24 || (cmd >> 8) === 0x2c) buf = frame(); else if (cmd === 0xf32d) buf = status(); else if (cmd === 0x30a2) { heater = false; } } } return true; },
      read() { const v = buf[idx] ?? 0xff; idx = (idx + 1) % Math.max(buf.length, 1); return v; } };
    onBus(ctx, ctx.has('ADR') && ctx.high('ADR') ? 0x45 : 0x44, dev);
    part.controls.push({ id: 't', label: 'Temperature', min: -40, max: 125, step: 0.5, unit: '°C', value: 24, set: v => { part.state.t = v; } });
    part.controls.push({ id: 'h', label: 'Humidity', min: 0, max: 100, step: 1, unit: '%', value: 45, set: v => { part.state.h = v; } });
  }, p => ({ text: p.state.t + ' °C  ' + p.state.h + ' %' }));

  // AHT20 (Adafruit_AHTX0 sequence): a read right after the address returns the status byte (0x18 = calibrated, bit 7 = busy); 0xBA reset; 0xBE 0x08 0x00 initialise;
  // 0xAC 0x33 0x00 measure -> read: status, RH[19:12], RH[11:4], RH[3:0]|T[19:16], T[15:8], T[7:0], CRC (poly 0x31, init 0xFF). RH = raw / 2^20 x 100, T = raw / 2^20 x 200 - 50.
  // MODELS: aht20
  M['aht20'] = withVis((ctx, part) => {
    part.state = { t: 24, h: 45 }; let frame = [], idx = 0, first = true;
    const measure = () => { const h = Math.round(part.state.h / 100 * 1048575), t = Math.round((part.state.t + 50) / 200 * 1048575); const d = [0x1c, h >> 12 & 255, h >> 4 & 255, (h & 15) << 4 | t >> 16 & 15, t >> 8 & 255, t & 255]; frame = [...d, crc31(d)]; };
    const dev = { start() { idx = 0; first = true; }, stop() {}, write(b) { if (first) { first = false; if (b === 0xac) measure(); else if (b === 0xba) frame = []; } return true; },
      read() { const v = frame.length ? frame[idx] ?? 0 : (idx === 0 ? 0x18 : 0); idx++; return v; } };
    onBus(ctx, 0x38, dev);
    part.controls.push({ id: 't', label: 'Temperature', min: -40, max: 85, step: 0.5, unit: '°C', value: 24, set: v => { part.state.t = v; } });
    part.controls.push({ id: 'h', label: 'Humidity', min: 0, max: 100, step: 1, unit: '%', value: 45, set: v => { part.state.h = v; } });
  }, p => ({ text: p.state.t + ' °C  ' + p.state.h + ' %' }));

  // HTU21D (datasheet): 0xE3 / 0xF3 temperature, 0xE5 / 0xF5 humidity -> 3 bytes (MSB, LSB with status bits, CRC-8 poly 0x131), 0xE7 user register (reset value 0x02), 0xFE reset.
  // T = -46.85 + 175.72 raw / 65536, RH = -6 + 125 raw / 65536.
  // MODELS: htu21d
  M['htu21d'] = withVis((ctx, part) => {
    part.state = { t: 24, h: 45 }; let idx = 0, buf = [];
    const make = isT => { let r = isT ? Math.round((part.state.t + 46.85) / 175.72 * 65536) : Math.round((part.state.h + 6) / 125 * 65536); r = clamp(r, 0, 65535) & 0xfffc; if (!isT) r |= 2; const d = [r >> 8, r & 255]; return [...d, crcHtu(d)]; };
    const dev = { start() { idx = 0; }, stop() {}, write(b) { if (b === 0xe3 || b === 0xf3) buf = make(true); else if (b === 0xe5 || b === 0xf5) buf = make(false); else if (b === 0xe7) buf = [0x02]; return true; },
      read() { const v = buf[idx] ?? 0xff; idx++; return v; } };
    onBus(ctx, 0x40, dev);
    part.controls.push({ id: 't', label: 'Temperature', min: -40, max: 125, step: 0.5, unit: '°C', value: 24, set: v => { part.state.t = v; } });
    part.controls.push({ id: 'h', label: 'Humidity', min: 0, max: 100, step: 1, unit: '%', value: 45, set: v => { part.state.h = v; } });
  }, p => ({ text: p.state.t + ' °C  ' + p.state.h + ' %' }));

  // MCP9808 (datasheet): pointer register then 16 bits. 0x05 ambient T (bits 12:0 two's complement, 0.0625 °C per LSB), 0x06 manufacturer 0x0054, 0x07 device 0x0400, 0x08 resolution (0x03 = 0.0625 °C).
  // Address 0x18 + A2 A1 A0.
  // MODELS: mcp9808
  M['mcp9808'] = withVis((ctx, part) => {
    part.state = { t: 24 }; const regs = { 1: 0, 2: 0x0600, 3: 0, 4: 0, 6: 0x0054, 7: 0x0400, 8: 0x03 }; let ptr = 0, first = true, hi = true, pend = [];
    const val = r => (r === 5 ? (Math.round(part.state.t * 16) & 0x1fff) : regs[r] ?? 0);
    const dev = { start() { first = true; hi = true; pend = []; }, stop() {}, write(b) { if (first) { ptr = b; first = false; } else { pend.push(b); if (pend.length === 2) { regs[ptr] = pend[0] << 8 | pend[1]; pend = []; } } return true; },
      read() { const v = val(ptr); if (ptr === 8) return v; const o = hi ? v >> 8 : v & 255; hi = !hi; return o; } };
    const a = (ctx.has('A0') && ctx.high('A0') ? 1 : 0) | (ctx.has('A1') && ctx.high('A1') ? 2 : 0) | (ctx.has('A2') && ctx.high('A2') ? 4 : 0);
    onBus(ctx, 0x18 | a, dev);
    part.controls.push({ id: 't', label: 'Temperature', min: -40, max: 125, step: 0.0625, unit: '°C', value: 24, set: v => { part.state.t = v; } });
  }, p => ({ text: p.state.t + ' °C' }));

  // ADXL345 (datasheet): 0x00 DEVID = 0xE5, 0x2D POWER_CTL, 0x31 DATA_FORMAT, data 0x32 to 0x37 little endian; 256 LSB/g in +-2 g (and in FULL_RES), 128 / 64 / 32 at +-4 / 8 / 16 g. Address 0x53.
  // MODELS: adxl345
  M['adxl345'] = withVis((ctx, part) => {
    part.state = { roll: 0, pitch: 0 }; const regs = new Uint8Array(64); regs[0x00] = 0xe5; regs[0x2c] = 0x0a;
    const lsb = () => ((regs[0x31] & 8) ? 256 : [256, 128, 64, 32][regs[0x31] & 3]);
    const axis = i => { const r = part.state.roll * Math.PI / 180, p = part.state.pitch * Math.PI / 180, g = [-Math.sin(p), Math.sin(r) * Math.cos(p), Math.cos(r) * Math.cos(p)][i]; return clamp(Math.round(g * lsb()), -32768, 32767) & 0xffff; };
    simpleI2c(ctx, 0x53, (r, v) => { regs[r & 63] = v; }, r => { if (r >= 0x32 && r <= 0x37) { const v = axis((r - 0x32) >> 1); return (r & 1) ? v >> 8 : v & 255; } return regs[r & 63]; });
    part.controls.push({ id: 'roll', label: 'Roll (tilt left/right)', min: -90, max: 90, step: 1, unit: '°', value: 0, set: v => { part.state.roll = v; } });
    part.controls.push({ id: 'pitch', label: 'Pitch (tilt forward/back)', min: -90, max: 90, step: 1, unit: '°', value: 0, set: v => { part.state.pitch = v; } });
  }, p => ({ text: 'roll ' + p.state.roll + '°  pitch ' + p.state.pitch + '°' }));

  // ADS1115 (datasheet): registers 0 conversion, 1 config (15 OS, 14:12 MUX, 11:9 PGA, 8 MODE), 2 / 3 thresholds. Inputs are the voltages on the A0..A3 pins:
  // MUX 000 to 011 differential (A0-A1, A0-A3, A1-A3, A2-A3), 100 to 111 single-ended A0..A3 against GND. Full scale +-6.144 / 4.096 / 2.048 / 1.024 / 0.512 / 0.256 V by PGA.
  // Address 0x48 (ADDR to GND), 0x49 (VDD), 0x4A (SDA), 0x4B (SCL); an open ADDR is taken as GND here.
  // MODELS: ads1115
  M['ads1115'] = withVis((ctx, part) => {
    part.state = { last: 0 }; const regs = { 1: 0x8583, 2: 0x8000, 3: 0x7fff }; let ptr = 0, first = true, hi = true, pend = [];
    const FS = [6.144, 4.096, 2.048, 1.024, 0.512, 0.256, 0.256, 0.256];
    const vin = i => ctx.v('A' + i) ?? 0;
    const convert = () => { const c = regs[1], mux = c >> 12 & 7, fs = FS[c >> 9 & 7]; const v = mux < 4 ? [vin(0) - vin(1), vin(0) - vin(3), vin(1) - vin(3), vin(2) - vin(3)][mux] : vin(mux - 4); const n = clamp(Math.round(v / fs * 32768), -32768, 32767); part.state.last = n; return n & 0xffff; };
    const val = r => (r === 0 ? convert() : r === 1 ? regs[1] | 0x8000 : regs[r] ?? 0);        // conversions are instant here: OS always reads 1 (ready)
    const dev = { start() { first = true; hi = true; pend = []; }, stop() {}, write(b) { if (first) { ptr = b & 3; first = false; } else { pend.push(b); if (pend.length === 2) { regs[ptr] = pend[0] << 8 | pend[1]; pend = []; } } return true; },
      read() { const v = val(ptr), o = hi ? v >> 8 : v & 255; hi = !hi; return o; } };
    onBus(ctx, ctx.has('ADDR') && ctx.high('ADDR') ? 0x49 : 0x48, dev);
  }, p => ({ text: 'last ' + p.state.last + ' counts' }));

  // DS1307 (datasheet): 0x00 seconds (bit 7 = clock halt) .. 0x06 year in BCD, 0x07 control, RAM 0x08 to 0x3F. Address 0x68. Starts from the visitor's clock (the module has a coin cell).
  // MODELS: ds1307
  M['ds1307'] = (ctx, part) => {
    let offset = 0; part.state = { now: new Date() };
    const regs = new Uint8Array(64); let ptr = 0, first = true, wrote = false;
    const load = () => { const d = new Date(Date.now() + offset); part.state.now = d; regs[0] = bcd(d.getSeconds()) | (regs[0] & 0x80); regs[1] = bcd(d.getMinutes()); regs[2] = bcd(d.getHours()); regs[3] = d.getDay() + 1; regs[4] = bcd(d.getDate()); regs[5] = bcd(d.getMonth() + 1); regs[6] = bcd(d.getFullYear() % 100); };
    const dev = { start() { first = true; wrote = false; }, stop() { if (wrote) { const d = new Date(2000 + unbcd(regs[6]), unbcd(regs[5]) - 1, unbcd(regs[4]), unbcd(regs[2] & 0x3f), unbcd(regs[1]), unbcd(regs[0] & 0x7f)); offset = d.getTime() - Date.now(); } },
      write(b) { if (first) { ptr = b & 63; first = false; if (ptr <= 6) load(); } else { regs[ptr] = b; ptr = (ptr + 1) & 63; wrote = true; } return true; },
      read() { if (ptr <= 6) load(); const v = regs[ptr]; ptr = (ptr + 1) & 63; return v; } };
    load(); onBus(ctx, 0x68, dev);
    part.controls.push({ id: 'skip', label: 'Skip the clock ahead', kind: 'action', value: 'ahead', note: 'jumps the RTC forward 30 minutes', set: () => { offset += 30 * 60 * 1000; } });
    return { vis: () => { const d = part.state.now; return { text: [d.getHours(), d.getMinutes(), d.getSeconds()].map(n => String(n).padStart(2, '0')).join(':') }; } };
  };

  // DHT11: the DHT22 wire protocol with whole numbers: 8-bit RH, 0, 8-bit T, 0, checksum (sim.js dht22 with kind 11)
  // MODELS: dht11
  if (H.dht22) M['dht11'] = (ctx, part) => H.dht22(ctx, part, 11);

  // =================================================================================================================
  // HD44780 behind an I2C bridge (AiP31068 style control bytes): [0x80, command] / [0x40, data], address 0x3E. Used by the Grove 16x2 LCD and DFRobot's RGB LCD1602 (DFRobot_RGBLCD1602.cpp:
  // LCD_ADDRESS 0x7c >> 1, backlight chip 0x2D with registers 1, 2, 3 = R, G, B).
  // =================================================================================================================
  // MODELS: seeed-grove-lcd-16x2 dfrobot-lcd1602-i2c
  const lcdOverlay = (lcd, color) => ({ w: 340, h: 76, ver: () => lcd.version * 8 + (color ? color().reduce((a, v) => a * 5 + (v >> 6), 0) % 8 : 0), draw: (g, x) => {
    const c = color ? color() : null, on = lcd.on, bl = c ? (c[0] + c[1] + c[2] < 10 ? '#1d2a22' : `rgb(${Math.round(40 + c[0] * 0.5)},${Math.round(60 + c[1] * 0.55)},${Math.round(70 + c[2] * 0.6)})`) : '#2c6aa8';
    g.fillStyle = bl; g.fillRect(0, 0, 340, 76);
    for (let row = 0; row < 2; row++) { const chars = lcd.line(row); for (let col = 0; col < 16; col++) {
      const x0 = 6 + col * 20.5, y0 = 5 + row * 34; g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(x0, y0, 19, 30); if (!on) continue;
      const code = chars[col]; let cols; if (code < 8) { const base = code * 8; cols = [0, 1, 2, 3, 4].map(k => { let v = 0; for (let r = 0; r < 8; r++) if (lcd.cgram[base + r] >> (4 - k) & 1) v |= 1 << r; return v; }); } else cols = x.glyph(code);
      g.fillStyle = '#f2f8ff'; for (let k = 0; k < 5; k++) for (let r = 0; r < 8; r++) if (cols[k] >> r & 1) g.fillRect(x0 + 1.5 + k * 3.4, y0 + 1.5 + r * 3.4, 2.9, 2.9); } }
  } });
  const i2cLcd = rgbAddr => (ctx, part) => {
    const lcd = new H.HD44780(); part.state = { lcd, rgb: [0, 0, 0] };
    let ctl = null;
    const dev = { start() { ctl = null; }, stop() { ctl = null; }, read() { return 0; },
      write(b) { if (ctl == null) { ctl = b; return true; } if (ctl & 0x40) lcd.data(b); else lcd.command(b); if (ctl & 0x80) ctl = null; return true; } };
    onBus(ctx, 0x3e, dev);
    if (rgbAddr) { const regs = new Uint8Array(16); let ptr = 0, first = true; onBus(ctx, rgbAddr, { start() { first = true; }, stop() {}, read() { return 0; }, write(b) { if (first) { ptr = b; first = false; } else { regs[ptr & 15] = b; ptr++; part.state.rgb = [regs[1], regs[2], regs[3]]; lcd.version++; } return true; } }); }
    return { overlay: lcdOverlay(lcd, rgbAddr ? () => part.state.rgb : null), status: () => 'I2C LCD 0x3E' + (rgbAddr ? ', RGB backlight chip 0x' + rgbAddr.toString(16).toUpperCase() : '') };
  };
  M['seeed-grove-lcd-16x2'] = i2cLcd(0);
  M['dfrobot-lcd1602-i2c'] = i2cLcd(0x2d);     // DFRobot's table: RGB module V2.0 = 0x2D (V1.0 = 0x60, LCD1602 V1.1 = 0x6B); the part page does not name the version

  // SSD1306-compatible 128x64 OLED (Grove 0.96 inch, SSD1315): the same command set as the 128x32 one in sim.js
  // MODELS: seeed-grove-oled-096
  M['seeed-grove-oled-096'] = (ctx, part) => {
    const dev = new SSD1306(128, 64); part.state = { oled: dev };
    onBus(ctx, 0x3c, dev);
    return { overlay: { w: 256, h: 128, ver: () => dev.version, draw: g => {
      g.fillStyle = '#05070a'; g.fillRect(0, 0, 256, 128); if (!dev.on) return;
      const lum = 90 + Math.round(dev.contrast / 255 * 165); g.fillStyle = `rgb(${lum},${lum + 5},${Math.min(255, lum + 25)})`;
      for (let y = 0; y < 64; y++) for (let x = 0; x < 128; x++) if (dev.pixel(x, y)) g.fillRect(x * 2, y * 2, 1.8, 1.8); } } };
  };

  // =================================================================================================================
  // HT16K33 LED drivers (Adafruit backpacks), 0x70: commands 0x21 oscillator on, 0x80 | on, 0xE0 | brightness; RAM write = address byte (0 to 15) then data, 16 bytes, rows as 16-bit words.
  // 8x8 matrix: row y = word y; the library maps column x to bit (x + 7) % 8. Bi-colour: green = bits 0 to 7, red = bits 8 to 15 of the row word.
  // 7-segment backpack: digits are words 0, 1, 3, 4, the colon is bit 1 of word 2. (Adafruit_LEDBackpack.cpp)
  // =================================================================================================================
  // MODELS: adafruit-mini-8x8-backpack adafruit-bicolor-8x8-backpack adafruit-7seg-backpack-1-2in adafruit-7seg-backpack-0-56-qt
  const ht16k33 = (view) => (ctx, part) => {
    const st = part.state = { ram: new Uint8Array(16), on: false, osc: false, bright: 15, ver: 0 }; let ptr = 0, first = true;
    const a = (ctx.has('A0') && ctx.high('A0') ? 1 : 0) | (ctx.has('A1') && ctx.high('A1') ? 2 : 0) | (ctx.has('A2') && ctx.high('A2') ? 4 : 0);
    const dev = { start() { first = true; }, stop() {}, read() { return 0; },
      write(b) {
        if (first) { first = false; if ((b & 0xf0) === 0) { ptr = b & 15; return true; } ptr = -1;
          if ((b & 0xfe) === 0x20) st.osc = !!(b & 1); else if ((b & 0xf8) === 0x80) st.on = !!(b & 1); else if ((b & 0xf0) === 0xe0) st.bright = b & 15; st.ver++; return true; }
        if (ptr >= 0) { st.ram[ptr & 15] = b; ptr++; st.ver++; } return true; } };
    onBus(ctx, 0x70 | a, dev);
    return { overlay: { w: view.w, h: view.h, ver: () => st.ver, draw: g => view.draw(g, st) }, status: () => 'HT16K33 ' + (st.on && st.osc ? 'on' : 'off') + ', brightness ' + st.bright + '/15' };
  };
  const dim = st => (st.on && st.osc ? 0.35 + 0.65 * st.bright / 15 : 0);
  const matrixView = (bi) => ({ w: 160, h: 160, draw: (g, st) => {
    g.fillStyle = '#0b0b0e'; g.fillRect(0, 0, 160, 160); const k = dim(st);
    for (let y = 0; y < 8; y++) for (let p = 0; p < 8; p++) {
      let col = 'rgb(40,18,18)';
      if (bi) { const gr = st.ram[2 * y] >> p & 1, rd = st.ram[2 * y + 1] >> p & 1; if (k && (gr || rd)) col = gr && rd ? `rgb(${Math.round(255 * k)},${Math.round(190 * k)},20)` : gr ? `rgb(30,${Math.round(255 * k)},60)` : `rgb(${Math.round(255 * k)},30,30)`; else col = 'rgb(28,28,30)'; }
      else { const bit = (p + 7) % 8; if (k && (st.ram[2 * y] >> bit & 1)) col = `rgb(${Math.round(255 * k)},40,30)`; }
      g.fillStyle = col; g.beginPath(); g.arc(10 + p * 20, 10 + y * 20, 7.5, 0, TAU); g.fill(); } } });
  const sevenView = { w: 260, h: 90, draw: (g, st) => {
    g.fillStyle = '#0b0707'; g.fillRect(0, 0, 260, 90); const k = dim(st), col = `rgb(255,${Math.round(58 * k)},${Math.round(40 * k)})`;
    [0, 1, 3, 4].forEach((w, i) => drawSeg7(g, 12 + i * 56 + (i > 1 ? 14 : 0), 12, 34, 66, k ? st.ram[2 * w] : 0, col));
    if (k && (st.ram[4] & 2)) { g.fillStyle = col; g.fillRect(124, 30, 7, 7); g.fillRect(124, 54, 7, 7); } } };
  M['adafruit-mini-8x8-backpack'] = ht16k33(matrixView(false));
  M['adafruit-bicolor-8x8-backpack'] = ht16k33(matrixView(true));
  M['adafruit-7seg-backpack-1-2in'] = ht16k33(sevenView);
  M['adafruit-7seg-backpack-0-56-qt'] = ht16k33(sevenView);

  H.parts = M;
  return M;
}
