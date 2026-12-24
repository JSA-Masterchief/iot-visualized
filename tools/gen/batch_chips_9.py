"""Batch chips_9 (chips2, round 2): two more 74HC parts whose pin drawings were read and checked.
74HC280: pins from the TOP VIEW drawing; the parity meaning of SigmaE / SigmaO is from the datasheet's description text.
74HC4538: pins from the Figure 2 logic diagram labels (pin numbers for mono 1 and mono 2); the trigger pins for
leading-edge and trailing-edge operation are from the Functional Terminal Connections table. Supply 2 V to 6 V (HC)."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"


def dip_part(cid, name, summary, pins, label, sub, inside, specs, gotchas, src, code_title, sketch_name, sketch,
             wiring=None, interfaces=("Logic",)):
    n = len(pins)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30],
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n}_W7.62mm footprint. "
                             "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                             f"Pin names and numbers follow the {sub} datasheet's pin drawing."),
                sources=[src, kicad(fp, "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0)
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


def P(pid, n, kind, name, text, **kw):
    return pin(pid, name, kind, text, [f"pin {n}"], **kw)


def I(pid, n, name, text):
    return P(pid, n, "sig_in", name, text)


def O(pid, n, name, text):
    return P(pid, n, "sig_out", name, text, drives_v="vcc")


def W(pin_id, board_pin, tie=False, via=None):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    if via:
        d["via"] = via
    return d


# ------------------------------------------------------------------ 74HC280
dip_part("74hc280", "74HC280 9-bit parity generator/checker",
         "Counts the HIGH inputs among nine data lines and reports even or odd parity on two outputs.",
         [I("I6", 1, "I6", "Data input 6."),
          I("I7", 2, "I7", "Data input 7."),
          P("NC3", 3, "nc", "NC", "No connection."),
          I("I8", 4, "I8", "Data input 8."),
          O("SE", 5, "SigmaE (even)", "Goes HIGH when an even number of data inputs are HIGH."),
          O("SO", 6, "SigmaO (odd)", "Goes HIGH when an odd number of data inputs are HIGH."),
          P("GND", 7, "gnd", "GND", "Ground."),
          I("I0", 8, "I0", "Data input 0."),
          I("I1", 9, "I1", "Data input 1."),
          I("I2", 10, "I2", "Data input 2."),
          I("I3", 11, "I3", "Data input 3."),
          I("I4", 12, "I4", "Data input 4."),
          I("I5", 13, "I5", "Data input 5."),
          P("VCC", 14, "power", "VCC", "Supply, 2 to 6 V. Put a 100 nF capacitor from here to GND, close to the chip.", accepts=[2.0, 6.0])],
         "74HC280", "TI", "A 9-bit odd/even parity generator and checker: it tells you whether the number of HIGH inputs is even or odd.",
         [["Supply", "2 to 6 V (HC)"], ["Inputs", "9 data lines"], ["Outputs", "SigmaE (even), SigmaO (odd)"], ["Package", "DIP-14"]],
         ["SigmaE is HIGH for an even number of HIGH inputs; SigmaO is HIGH for an odd number. Exactly one of them is HIGH at a time.",
          "Pin 3 is not connected. Do not wire it.",
          "Unused data inputs must be tied LOW or HIGH, never left open, or the parity reading is meaningless."],
         S("TI CD74HC280 datasheet (PDF)", TI + "cd74hc280.pdf", "pin drawing (top view), parity description, supply range"),
         "Read parity of three bits", "parity_74hc280", """
// 74HC280: send the numbers 0..7 on I0..I2 (the other six inputs tied LOW) and show even/odd parity.
// Wiring: I0 (8) <- D2, I1 (9) <- D3, I2 (10) <- D4, I3 (11), I4 (12), I5 (13), I6 (1), I7 (2), I8 (4) -> GND,
//         SigmaE (5) -> D5 (read), SigmaO (6) -> D6 (read), VCC (14) -> 5V, GND (7) -> GND.
// The reading should be: an even count of HIGH bits gives SigmaE HIGH, an odd count gives SigmaO HIGH.

const int BIT_PINS[3] = {2, 3, 4};
const int SE_PIN = 5, SO_PIN = 6;

void setup() {
  for (int i = 0; i < 3; i++) pinMode(BIT_PINS[i], OUTPUT);
  pinMode(SE_PIN, INPUT);
  pinMode(SO_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 8; n++) {
    for (int i = 0; i < 3; i++) digitalWrite(BIT_PINS[i], (n >> i) & 1);
    delay(10);
    Serial.print("ones in ");
    Serial.print(n);
    Serial.print(" -> even=");
    Serial.print(digitalRead(SE_PIN));
    Serial.print(" odd=");
    Serial.println(digitalRead(SO_PIN));
    delay(700);
  }
  delay(1000);
}
""", wiring=[W("I0", "D2"), W("I1", "D3"), W("I2", "D4"), W("I3", "GND_1", tie=True), W("I4", "GND_1", tie=True),
             W("I5", "GND_1", tie=True), W("I6", "GND_1", tie=True), W("I7", "GND_1", tie=True), W("I8", "GND_1", tie=True),
             W("SE", "D5"), W("SO", "D6"), W("VCC", "5V"), W("GND", "GND_2")])

# ------------------------------------------------------------------ 74HC4538
dip_part("74hc4538", "74HC4538 dual retriggerable monostable",
         "Two one-shots that make a timed output pulse. The pulse length is set by an external R and C; each one can be retriggered.",
         [P("CX1", 1, "io", "1Cx", "Timing capacitor, one-shot 1 (one side; the other side to pin 2)."),
          P("RXCX1", 2, "io", "1Rx/Cx", "Timing resistor and capacitor connection, one-shot 1."),
          I("R1N", 3, "1R (bar)", "Clear, one-shot 1, active LOW. Tie to VCC when not clearing."),
          I("A1", 4, "1A", "Leading-edge trigger, one-shot 1 (rising edge starts the pulse)."),
          I("B1N", 5, "1B (bar)", "Trailing-edge trigger, one-shot 1 (falling edge starts the pulse). Tie to VCC for leading-edge use."),
          O("Q1", 6, "1Q", "Output of one-shot 1."),
          O("Q1N", 7, "1Q (bar)", "Inverted output of one-shot 1."),
          P("GND", 8, "gnd", "GND", "Ground."),
          O("Q2N", 9, "2Q (bar)", "Inverted output of one-shot 2."),
          O("Q2", 10, "2Q", "Output of one-shot 2."),
          I("B2N", 11, "2B (bar)", "Trailing-edge trigger, one-shot 2. Tie to VCC for leading-edge use."),
          I("A2", 12, "2A", "Leading-edge trigger, one-shot 2."),
          I("R2N", 13, "2R (bar)", "Clear, one-shot 2, active LOW. Tie to VCC when not clearing."),
          P("RXCX2", 14, "io", "2Rx/Cx", "Timing resistor and capacitor connection, one-shot 2."),
          P("CX2", 15, "io", "2Cx", "Timing capacitor, one-shot 2."),
          P("VCC", 16, "power", "VCC", "Supply, 2 to 6 V. Put a 100 nF capacitor from here to GND, close to the chip.", accepts=[2.0, 6.0])],
         "74HC4538", "TI", "Two retriggerable one-shots in one package. Each makes a pulse whose length is set by an external resistor and capacitor.",
         [["Supply", "2 to 6 V (HC)"], ["One-shots", "2, each with Q and Q-bar"], ["Timing", "external R (Rx/Cx) and C (Cx)"], ["Package", "DIP-16"]],
         ["Use the Functional Terminal Connections table: for a leading-edge retriggerable one-shot, tie the clear (pin 3) and the trailing-edge input (pin 5) to VCC, and trigger on pin 4.",
          "The pulse length depends on the external R and C. The datasheet gives the formula; choose the values from it.",
          "Retriggerable: a new trigger extends the pulse by one full period from the last trigger."],
         S("TI CD74HC4538 datasheet (PDF)", TI + "cd74hc4538.pdf", "pin numbers from the logic diagram, functional terminal connections table, supply range"),
         "Make a timed pulse", "oneshot_74hc4538", """
// 74HC4538 one-shot 1 used leading-edge retriggerable: a rising edge on A1 (pin 4) starts a pulse on Q1 (pin 6).
// Wiring: 1R (3) and 1B (5) -> 5V, 1A (4) <- D2 (trigger), 1Q (6) -> D3 (read), 1Q-bar (7) open,
//         1Cx (1) and 1Rx/Cx (2): a capacitor between 1 and 2, and a resistor from 2 to 5V (sets the pulse length),
//         2A (12) -> GND, 2B (11) -> 5V, 2R (13) -> 5V, VCC (16) -> 5V, GND (8) -> GND.
// The sketch makes a LOW-then-HIGH on D2 and times the HIGH pulse on D3.

const int TRIG = 2;
const int OUT = 3;

void setup() {
  pinMode(TRIG, OUTPUT);
  pinMode(OUT, INPUT);
  digitalWrite(TRIG, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(TRIG, LOW);
  delay(5);
  digitalWrite(TRIG, HIGH);              // rising edge on 1A starts the pulse
  unsigned long start = millis();
  while (digitalRead(OUT) == LOW && millis() - start < 200) { }
  while (digitalRead(OUT) == HIGH) { }
  Serial.print("pulse ms: ");
  Serial.println(millis() - start);
  delay(1000);
}
""", wiring=[W("R1N", "5V", tie=True), W("B1N", "5V", tie=True), W("A1", "D2"), W("Q1", "D3"),
             W("A2", "GND_1", tie=True), W("B2N", "5V", tie=True), W("R2N", "5V", tie=True),
             W("VCC", "5V"), W("GND", "GND_2")])
