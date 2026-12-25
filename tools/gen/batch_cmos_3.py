"""Batch cmos_3 (logic-finish): CD4000B-series parts left over from the CD4000B list.

Pin numbers and names were read from the TI datasheet scans (Harris-origin PDFs, rendered with PyMuPDF and read by eye):
the top-view / terminal-assignment drawings for CD40110B, CD4098B and CD4541B. Behaviour statements come from the
datasheet text where the text layer or the rendered page gave it; anything not confirmed is said so in the gotchas.
Parts left out (CD4527B, CD4089B, CD4059A, CD4034B, CD4035B, CD4031B, CD4054B, CD4056B, CD4097B) are listed in the
report: their control-pin behaviour or pinout could not be confirmed from the scans.
Package geometry: KiCad DIP footprints (2.54 mm pitch, 7.62 mm row) via dip_build.
"""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
VDD_RANGE = (3.0, 18.0)


def W(pin_id, board_pin, tie=False):
    d = dict(pin=pin_id, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    return d


def build_pins(spec):
    """spec: list of (pin_id, name, kind, text) in datasheet pin-number order."""
    out = []
    for n, (pid, name, kind, text) in enumerate(spec, start=1):
        tags = [f"pin {n}"]
        if kind == "vdd":
            p = pin(pid, name, "power", "Positive supply, 3 V to 18 V (datasheet recommended range). "
                    "Put a 100 nF capacitor between this pin and VSS, close to the chip.", tags, accepts=list(VDD_RANGE))
        elif kind == "vss":
            p = pin(pid, name, "gnd", "Ground (0 V).", tags)
        elif kind == "in":
            p = pin(pid, name, "sig_in", text, tags)
        elif kind == "out":
            p = pin(pid, name, "sig_out", text, tags, drives_v="vcc")
        elif kind == "an":
            p = pin(pid, name, "analog", text, tags)
        elif kind == "nc":
            p = pin(pid, name, "nc", text or "No connection in the datasheet drawing. Leave it open.", tags)
        else:
            raise ValueError(kind)
        out.append(p)
    return out


def dip_part(c):
    spec = c["spec"]
    n = len(spec)
    fp = f"Package_DIP.pretty/DIP-{n}_W7.62mm.kicad_mod"
    pins = build_pins(spec)
    ids = [s[0] for s in spec]
    specs = [["Supply (VDD)", "3 to 18 V (recommended range)"]] + c["specs"] + [["Package", f"DIP-{n}"]]
    data = dict(
        name=c["name"], category="ic", summary=c["summary"], interfaces=["Logic"], camera=[14, 26, 30],
        specs=specs, pins=pins, parts=dip_parts(c["inside"]), gotchas=c["gotchas"],
        model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                     "Body length and width are derived from that pitch; body height, lead shape and the marking text are approximate. "
                     f"Pin names and numbers follow the {c['sub']} datasheet (terminal drawing). {c.get('notes', '')}").strip(),
        sources=[c["src"], kicad(fp, "pin pitch, row spacing, package outline")],
        code=dict(title=c["title"], fqbn="arduino:avr:uno", libraries=[]), logic_v=5.0,
    )
    wiring = [W("VDD", "5V"), W("VSS", "GND_1")]
    for pid, bp in c["used"].items():
        wiring.append(W(pid, bp))
    for pid, lvl in c.get("ties", {}).items():
        wiring.append(W(pid, "5V" if lvl == "H" else "GND_2", tie=True))
    data["wiring"] = wiring
    emit(c["cid"], dip_build(f"{c['name']}, DIP-{n}.", ids, c["label"], c["sub"]), data, c["sketch_name"], c["sketch"])


# ---------------------------------------------------------------- CD40110B decade up/down counter / latch / display driver
dip_part(dict(
    cid="cd40110b", name="CD40110B decade up-down counter with 7-segment driver",
    label="CD40110B", sub="TI CD40110B",
    inside="Johnson counter with a clock preconditioner, a latch, a 7-segment decoder and bipolar segment drivers.",
    summary="Decade (0 to 9) up/down counter with a latch and a built-in 7-segment decoder and driver. "
            "Separate clock-up and clock-down inputs, with BORROW and CARRY outputs for cascading.",
    spec=[
        ("SEG_A", "a", "out", "7-segment output a. Drives a common-cathode LED segment through a series resistor."),
        ("SEG_G", "g", "out", "7-segment output g."),
        ("SEG_F", "f", "out", "7-segment output f."),
        ("TOGGLE_EN", "TOGGLE ENABLE (active LOW)", "in", "Toggle enable, active LOW (overbar in the datasheet drawing). The scan has no text that explains its action, so keep it at its active LOW level only when the sketch says so."),
        ("RESET", "RESET", "in", "Reset, active HIGH. A HIGH clears the counter to 0."),
        ("LATCH_EN", "LATCH ENABLE", "in", "Latch enable. Per the datasheet text, the decoder can be fed directly or strobed to hold a count while the counter keeps clocking. Tie LOW to show the live count."),
        ("CLK_DN", "CLOCK DOWN", "in", "Clock input for counting down. Counts on a positive-going edge. The datasheet says it works regardless of the state of the other clock line."),
        ("VSS", "VSS", "vss", ""),
        ("CLK_UP", "CLOCK UP", "in", "Clock input for counting up. Counts on a positive-going edge. The datasheet says it works regardless of the state of the other clock line."),
        ("CARRY", "CARRY (active LOW)", "out", "Active LOW. Pulses LOW for a short time when the count goes from 9 to 0 while counting up. Otherwise HIGH."),
        ("BORROW", "BORROW (active LOW)", "out", "Active LOW. Pulses LOW for a short time when the count goes from 0 to 9 while counting down. Otherwise HIGH."),
        ("SEG_E", "e", "out", "7-segment output e."),
        ("SEG_D", "d", "out", "7-segment output d."),
        ("SEG_C", "c", "out", "7-segment output c."),
        ("SEG_B", "b", "out", "7-segment output b."),
        ("VDD", "VDD", "vdd", ""),
    ],
    specs=[["Outputs", "7 segment drives (a to g), CARRY and BORROW (active LOW)"],
           ["Clock inputs", "CLOCK UP (pin 9), CLOCK DOWN (pin 7), positive-going"],
           ["Clock rate", "Up to 3 MHz at VDD = 10 V (datasheet recommended conditions)"],
           ["Segment drive", "7-segment outputs sink at least 1 mA at VDD = 5 V with VOL = 0.4 V (datasheet minimum, 25 C)"]],
    gotchas=[
        "RESET (pin 5) is active HIGH. Tie it LOW for normal counting. A HIGH clears the count to 0 at once.",
        "CARRY and BORROW (pins 10 and 11) are active LOW. They are normally HIGH and pulse LOW for a short time. Use a falling-edge interrupt to catch them, not a level read.",
        "The segment outputs drive common-cathode LEDs and need a series resistor per segment. Do not put a LED straight across them without one.",
        "TOGGLE ENABLE is drawn active LOW, but this scan has no written explanation of its action. The sketch holds it LOW and does not rely on any other behaviour of it.",
    ],
    src=dict(label="TI CD40110B datasheet (PDF, Harris scan SCHS100)", url=TI + "cd40110b.pdf",
             used_for="terminal assignment (page 5), functional diagram and logic diagram (pages 1 and 4), recommended supply and clock limits (page 2)"),
    title="Count pulses with the carry", sketch_name="count_cd40110b", sketch="""
// CD40110B decade up/down counter. CLOCK UP is driven from D2 (rising edges count up).
// CLOCK DOWN, RESET, LATCH ENABLE and TOGGLE ENABLE are tied to GND.
// CARRY (active LOW, pin 10) goes to D3 with a falling-edge interrupt. BORROW and the segments are not wired.
// Expected: after 10 clock pulses the count wraps 9 to 0 and one CARRY pulse is counted.

const int CLK_UP = 2;
const int CARRY_PIN = 3;          // INT1 on the Uno
volatile int carries = 0;

void carryISR() {
  carries++;
}

void setup() {
  pinMode(CLK_UP, OUTPUT);
  digitalWrite(CLK_UP, LOW);
  pinMode(CARRY_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(CARRY_PIN), carryISR, FALLING);
  Serial.begin(9600);
}

void loop() {
  for (int n = 1; n <= 12; n++) {
    digitalWrite(CLK_UP, HIGH);
    delay(10);
    digitalWrite(CLK_UP, LOW);
    delay(10);
    noInterrupts();
    int c = carries;
    interrupts();
    Serial.print("clock pulses: ");
    Serial.print(n);
    Serial.print("  CARRY pulses so far: ");
    Serial.println(c);
  }
  delay(3000);
}
""", ties={"TOGGLE_EN": "L", "RESET": "L", "LATCH_EN": "L", "CLK_DN": "L"},
    used={"CLK_UP": "D2", "CARRY": "D3"},
))

# ---------------------------------------------------------------- CD4098B dual monostable
dip_part(dict(
    cid="cd4098b", name="CD4098B dual retriggerable monostable multivibrator",
    label="CD4098B", sub="TI CD4098B",
    inside="Two monostable cores (MONO 1 and MONO 2 in the functional diagram), each with +TR, -TR and RESET inputs and buffered Q and Q-bar outputs.",
    summary="Two one-shot timers in one 16-pin package. Each output pulse width is set by an external resistor and capacitor. "
            "Triggers can be taken from either edge, and each stage has its own reset.",
    spec=[
        ("CX1", "Cx1", "an", "Timing capacitor 1, one end. The other end goes to RxCx(1) (pin 2)."),
        ("RXCX1", "RxCx(1)", "an", "Timing node 1. The timing resistor Rx runs from this node to VDD. The timing capacitor Cx runs from this node to Cx1 (pin 1)."),
        ("RESET1", "RESET (1), active LOW", "in", "Reset, channel 1. A LOW ends the output pulse at once. Tie HIGH when not used."),
        ("TRP1", "+TR (1)", "in", "Leading-edge trigger, channel 1. A rising edge starts the pulse while -TR (1) is LOW."),
        ("TRN1", "-TR (1)", "in", "Trailing-edge trigger, channel 1. Held LOW to allow the +TR trigger. Tie HIGH to block the +TR path."),
        ("Q1", "Q1", "out", "Output 1 (true). Goes HIGH for the pulse width."),
        ("Q1N", "Q1 (inverted)", "out", "Output 1, inverted (overbar in the datasheet)."),
        ("VSS", "VSS", "vss", ""),
        ("Q2N", "Q2 (inverted)", "out", "Output 2, inverted (overbar in the datasheet)."),
        ("Q2", "Q2", "out", "Output 2 (true)."),
        ("TRN2", "-TR (2)", "in", "Trailing-edge trigger, channel 2."),
        ("TRP2", "+TR (2)", "in", "Leading-edge trigger, channel 2."),
        ("RESET2", "RESET (2), active LOW", "in", "Reset, channel 2."),
        ("RXCX2", "RxCx(2)", "an", "Timing node 2 (Rx and Cx2 connect here, as for channel 1)."),
        ("CX2", "Cx2", "an", "Timing capacitor 2, one end."),
        ("VDD", "VDD", "vdd", ""),
    ],
    specs=[["Pulse width", "t = 0.5 x Rx x Cx for Cx of 0.01 uF or more (datasheet)"],
           ["Rx range", "Minimum 5 kOhm (datasheet)"],
           ["Cx range", "Up to 100 uF (datasheet)"],
           ["Outputs", "Q and Q-bar, buffered"]],
    gotchas=[
        "Trigger path: +TR (pin 4) fires on a rising edge only while -TR (pin 5) is LOW. Holding -TR HIGH disables that path, which is why the datasheet ties an unused -TR to VDD.",
        "An unused +TR goes to VSS and an unused -TR goes to VDD (datasheet). If a whole section is unused, tie its RESET to VSS, as this part does for channel 2.",
        "The timing resistor sits between RxCx(1) and VDD, and the timing capacitor between Cx1 and RxCx(1). Both are off-board here. Use a non-polarised capacitor for Cx.",
        "Pulse width depends on Rx and Cx and changes with temperature and supply. The datasheet quotes about plus or minus 2.5 % over temperature at VDD = 10 V.",
    ],
    src=dict(label="TI CD4098B datasheet (PDF, Harris scan SCHS065C)", url=TI + "cd4098b.pdf",
             used_for="terminal assignment (page 1 drawing), trigger and reset notes, Rx and Cx limits and timing formula (page 1 text)"),
    title="Measure a one-shot pulse", sketch_name="oneshot_cd4098b", sketch="""
// CD4098B dual monostable, channel 1 used.
// +TR(1) (pin 4) driven from D2, -TR(1) (pin 5) tied to GND so the rising edge triggers.
// Q1 (pin 6) read on D3. Rx = 100 kOhm from RxCx(1) to 5 V. Cx = 1 uF film capacitor from Cx1 to RxCx(1).
// Expected pulse width: 0.5 x 100k x 1u = 50 ms.

const int TRIG = 2;
const int Q1_PIN = 3;

void setup() {
  pinMode(TRIG, OUTPUT);
  digitalWrite(TRIG, LOW);
  pinMode(Q1_PIN, INPUT);
  Serial.begin(9600);
  Serial.println("expected pulse width 50 ms");
}

void loop() {
  digitalWrite(TRIG, LOW);
  delay(200);
  unsigned long t0 = micros();
  digitalWrite(TRIG, HIGH);                      // rising edge on +TR(1)
  while (digitalRead(Q1_PIN) == LOW && micros() - t0 < 500000UL) {}
  unsigned long rise = micros();
  while (digitalRead(Q1_PIN) == HIGH && micros() - rise < 500000UL) {}
  unsigned long width = micros() - rise;
  Serial.print("Q1 high time (ms): ");
  Serial.println(width / 1000.0);
}
""", ties={"TRN1": "L", "RESET1": "H", "TRP2": "L", "TRN2": "H", "RESET2": "L"},
    used={"TRP1": "D2", "Q1": "D3"},
))

# ---------------------------------------------------------------- CD4541B programmable timer
dip_part(dict(
    cid="cd4541b", name="CD4541B programmable timer (RC oscillator, 2^N divider)",
    label="CD4541B", sub="TI CD4541B",
    inside="RC oscillator with an automatic power-on reset, a 16-stage binary counter, a stage multiplexer and output control logic.",
    summary="A 16-stage binary counter with a built-in RC oscillator. Time-select inputs A and B pick the output stage, "
            "so the output is the oscillator frequency divided by 2 to the power of 8, 10, 13 or 16.",
    spec=[
        ("RTC", "RTC (timing resistor node)", "an", "Oscillator timing node. RTC, CTC and RS join in the Figure 2 RC network (off-board)."),
        ("CTC", "CTC (timing capacitor node)", "an", "Oscillator timing node. Figure 2 network (off-board)."),
        ("RS", "RS (series resistor node)", "an", "Oscillator series resistor node, Rs of at least 10 kOhm (datasheet). Figure 2 network (off-board)."),
        ("NC_4", "NC", "nc", ""),
        ("AUTO_RESET", "AUTO RESET", "in", "0 = automatic power-on reset on. 1 = disabled (then a positive MASTER RESET pulse is needed to start counting). Automatic reset draws extra power."),
        ("MASTER_RESET", "MASTER RESET", "in", "Positive pulse resets the counter. Tie LOW for normal running."),
        ("VSS", "VSS", "vss", ""),
        ("OUTPUT", "OUTPUT", "out", "Output from the Q or Q-bar of the selected stage (see Q/Q SELECT)."),
        ("QSEL", "Q/Q SELECT", "in", "0 = output starts LOW after reset (Q). 1 = output starts HIGH after reset (Q-bar)."),
        ("MODE", "MODE", "in", "1 = continuous square wave at f / 2^N. 0 = single-transition mode (output changes once after 2^N - 1 counts)."),
        ("NC_11", "NC", "nc", ""),
        ("A", "A (time select)", "in", "Time-select input A. With B, selects the stage: AB = 00 gives 2^13, 01 gives 2^10, 10 gives 2^8, 11 gives 2^16."),
        ("B", "B (time select)", "in", "Time-select input B. See A."),
        ("VDD", "VDD", "vdd", ""),
    ],
    specs=[["Oscillator", "f = 1 / (2.3 x RTC x CTC), f between 1 kHz and 100 kHz, RS of at least 10 kOhm and about 2 x RTC (datasheet)"],
           ["Output stage", "Stage 8, 10, 13 or 16 (2^8, 2^10, 2^13, 2^16)"],
           ["Output drive", "Symmetrical, about 100 Ohm at VDD = 15 V (datasheet feature)"]],
    gotchas=[
        "The features list says an external clock goes on pin 3, but the pin table and Figure 2 put RS on pin 3. This part uses the internal RC oscillator, so the conflict does not matter here. Do not rely on the external clock option without checking the datasheet again.",
        "The oscillator frequency must stay between 1 kHz and 100 kHz. Pick RTC and CTC to land inside that range, then the output is that frequency divided by the stage count.",
        "RTC, CTC and RS are off-board. Build the Figure 2 network: RS from pin 3, RTC from pin 1, CTC from pin 2, with the far ends of the three parts joined at one node.",
        "Auto reset (pin 5) LOW keeps the timer running from power-on. Use it with VDD above 5 V, as the datasheet says, for reliable power-on reset.",
    ],
    src=dict(label="TI CD4541B datasheet (PDF, Harris scan SCHS085E)", url=TI + "cd4541b.pdf",
             used_for="pinout drawing (page 1), frequency select and truth table (page 2 text), RC oscillator formula and Figure 2 network (page 1 and page 2)"),
    title="Measure the timer output", sketch_name="timer_cd4541b", sketch="""
// CD4541B programmable timer, internal RC oscillator.
// RTC = 10 kOhm, CTC = 10 nF, RS = 20 kOhm (Figure 2 network, off-board).
// f_osc = 1 / (2.3 x 10k x 10n) = about 4348 Hz (inside the 1 kHz to 100 kHz range).
// A = 0 and B = 1 selects stage 10 (divide by 1024), so the output is about 4.25 Hz.
// MODE = 1 (continuous square wave), Q/Q select = 0, AUTO RESET = 0, MASTER RESET = 0.
// OUTPUT (pin 8) read on D2.

const int OUT_PIN = 2;
const float RTC_OHM = 10000.0;
const float CTC_F = 10e-9;

void setup() {
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
  float fosc = 1.0 / (2.3 * RTC_OHM * CTC_F);
  Serial.print("expected oscillator Hz: ");
  Serial.println(fosc);
  Serial.print("expected output Hz (divide by 1024): ");
  Serial.println(fosc / 1024.0);
}

void loop() {
  unsigned long edges = 0;
  int last = digitalRead(OUT_PIN);
  unsigned long t0 = millis();
  while (millis() - t0 < 5000) {
    int now = digitalRead(OUT_PIN);
    if (now == HIGH && last == LOW) edges++;
    last = now;
  }
  Serial.print("measured output Hz: ");
  Serial.println(edges / 5.0);
}
""", ties={"AUTO_RESET": "L", "MASTER_RESET": "L", "QSEL": "L", "MODE": "H", "A": "L", "B": "H"},
    used={"OUTPUT": "D2"},
))
