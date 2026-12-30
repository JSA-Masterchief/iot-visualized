"""Shared helpers for batch_essentials_1..n (no parts are emitted here)."""
from common import S, pin, part, kicad, emit, UNO

G = lambda pid="GND", name="GND", t="Ground.", tags=(): pin(pid, name, "gnd", t, list(tags))


def mk(cid, name, category, summary, build, pins, parts, specs, gotchas, sources, notes, code_title, sketch_name, sketch,
       fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), camera=(30, 30, 40), logic=None):
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=parts, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    data["wiring"] = wiring or []
    emit(cid, build, data, sketch_name, sketch)


def leads_build(leads, x_body_end, z, y_pitch, length=30.0, mats=None, plug=None):
    """Python text: wires lying along +X from x_body_end, one per (pin id, rgb), spaced y_pitch in Y, anchors at their tips."""
    out = []
    n = len(leads)
    for i, (pid, rgb) in enumerate(leads):
        y = (i - (n - 1) / 2) * y_pitch
        out.append(f'kit.cyl("wire_{pid}", 0.6, {length}, {x_body_end + length / 2}, {y}, {z}, kit.mat("w_{pid}", {rgb}, 0, .5), 12, axis="X")')
        out.append(f'kit.pin_anchor("{pid}", {x_body_end + length + 1.0}, {y}, {z})')
    return "\n".join(out)


def sketch_note(title, lines):
    body = "\n".join(f"// {l}" for l in lines)
    return f'''// {title}
{body}

void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  Serial.println("see the comments: this part is wired through a driver or switch");
  delay(2000);
}}
'''


def sketch_dc_driver(title, pwm_a=5, pwm_b=6):
    return f'''// {title}
// Wiring (through a DRV8833 or TB6612 board, never straight from the Arduino):
//   D{pwm_a} -> driver IN1, D{pwm_b} -> driver IN2, driver OUT1/OUT2 -> the motor's two leads,
//   motor supply -> driver VM, grounds joined.

const int IN1 = {pwm_a};
const int IN2 = {pwm_b};

void setup() {{
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
}}

void loop() {{
  analogWrite(IN1, 200); analogWrite(IN2, 0);    // forward at about 80 %
  delay(2000);
  analogWrite(IN1, 0);   analogWrite(IN2, 0);    // coast
  delay(1000);
  analogWrite(IN1, 0);   analogWrite(IN2, 200);  // reverse
  delay(2000);
  analogWrite(IN1, 0);   analogWrite(IN2, 0);
  delay(1000);
}}
'''
