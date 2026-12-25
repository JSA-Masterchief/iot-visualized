"""Batch: classic DIP chips. Pinouts and limits checked against each manufacturer datasheet."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
DIP = {8: "Package_DIP.pretty/DIP-8_W7.62mm.kicad_mod", 6: "Package_DIP.pretty/DIP-6_W7.62mm.kicad_mod",
       16: "Package_DIP.pretty/DIP-16_W7.62mm.kicad_mod", 28: "Package_DIP.pretty/DIP-28_W7.62mm.kicad_mod"}
G = lambda pid="GND", name="GND", t="Ground.", tags=(): pin(pid, name, "gnd", t, tags)


def chip(cid, name, summary, pins, label, sub, inside, specs, gotchas, sources, code_title, sketch_name, sketch,
         fqbn="arduino:avr:uno", libs=(), wiring=None, interfaces=(), logic=None, camera=(14, 26, 30)):
    n = len(pins)
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=list(camera),
                specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=f"Package outline and pin spacing follow KiCad's DIP-{n} footprint; pin names follow the datasheet. Marking text is illustrative.",
                sources=sources + [kicad(DIP[n], "package outline, pin spacing")],
                code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    if logic:
        data["logic_v"] = logic
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


# ------------------------------------------------------------------ NE555
chip("ne555", "NE555 timer", "The most famous chip ever made: a timer that blinks, beeps or delays using just a resistor and a capacitor to set the time.",
     [G("GND", "GND", "Ground.", ["pin 1"]),
      pin("TRIG", "TRIG", "sig_in", "Trigger. When it drops below 1/3 of VCC the output goes high and the timing cycle starts.", ["pin 2"]),
      pin("OUT", "OUT", "sig_out", "Output. It can sink or source up to 200 mA, enough for an LED, a buzzer or a small relay coil directly.", ["pin 3", "200 mA"], drives_v="vcc"),
      pin("RESET", "RESET", "sig_in", "Active-low reset. Tie it to VCC unless you want to stop the timer from outside.", ["pin 4", "active low"]),
      pin("CONT", "CONT", "lead", "Control voltage (2/3 VCC inside). Usually just a 10 nF capacitor to ground for stability.", ["pin 5"]),
      pin("THRES", "THRES", "sig_in", "Threshold. When it rises above 2/3 of VCC the output goes low and the timing capacitor is discharged.", ["pin 6"]),
      pin("DISCH", "DISCH", "lead", "Discharge: an open-collector transistor that empties the timing capacitor at the end of each cycle.", ["pin 7", "open collector"]),
      pin("VCC", "VCC", "power", "Supply, 4.5 to 16 V for the NE555.", ["pin 8", "4.5-16 V"], accepts=[4.5, 16.0])],
     "NE555", "TI", "Two comparators, a flip-flop and a discharge transistor. The resistors you add set how fast the capacitor charges, and so the timing.",
     [["Supply", "4.5 to 16 V"], ["Output current", "200 mA, sink or source"], ["Astable frequency", "1.44 / ((R1 + 2 R2) x C)"], ["Package", "DIP-8"]],
     ["The classic NE555 draws a big current spike on every edge. Put 100 nF right across VCC and GND.",
      "It needs at least 4.5 V. For 3.3 V circuits use the CMOS TLC555 or LMC555.",
      "Leaving RESET floating makes it stop randomly. Tie it to VCC.",
      "Timing depends on the capacitor's tolerance, often +-20 %. Do not expect clock accuracy."],
     [S("TI NE555 datasheet (PDF)", TI + "ne555.pdf", "pinout, supply range, output current")],
     "Measure a 555's frequency", "measure_555", """
     // Measure the frequency of a 555 running in astable mode.
     // Wiring: 555 OUT (pin 3) -> D2; 555 GND -> GND; 555 VCC -> 5V

     const int IN = 2;

     void setup() {
       Serial.begin(9600);
       pinMode(IN, INPUT);
     }

     void loop() {
       unsigned long high = pulseIn(IN, HIGH, 1000000UL);
       unsigned long low = pulseIn(IN, LOW, 1000000UL);
       if (high && low) {
         float hz = 1e6 / (high + low);
         Serial.print(hz, 1);
         Serial.print(" Hz, duty ");
         Serial.print(100.0 * high / (high + low), 0);
         Serial.println(" %");
       } else {
         Serial.println("no signal");
       }
       delay(500);
     }
     """, interfaces=["Analog timing"],
     wiring=[dict(pin="OUT", to=f"{UNO}:D2"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ 74HC595
Q = lambda q, n, t="": pin(f"Q{q}", f"Q{q}", "sig_out", f"Parallel output {q}. Each output can drive about 6 mA; use a resistor per LED." + t, [f"pin {n}"], drives_v="vcc")
chip("74hc595", "74HC595 shift register", "Turns three Arduino pins into eight outputs, and chains for more: send bits one at a time, then latch them all out at once.",
     [Q("B", 1), Q("C", 2), Q("D", 3), Q("E", 4), Q("F", 5), Q("G", 6), Q("H", 7), G("GND", "GND", "Ground.", ["pin 8"]),
      pin("QH_", "QH'", "sig_out", "Serial out: the bit falling off the end. Connect it to SER of the next 74HC595 to chain them.", ["pin 9", "daisy chain"], drives_v="vcc"),
      pin("SRCLR", "SRCLR", "sig_in", "Shift register clear, active low. Tie it to VCC in normal use.", ["pin 10", "active low"]),
      pin("SRCLK", "SRCLK", "sig_in", "Shift clock: each rising edge shifts SER in by one bit.", ["pin 11", "clock"]),
      pin("RCLK", "RCLK", "sig_in", "Latch (storage) clock: a rising edge copies the shifted bits to the outputs all at once.", ["pin 12", "latch"]),
      pin("OE", "OE", "sig_in", "Output enable, active low. Tie it to GND, or PWM it to dim every output together.", ["pin 13", "active low"]),
      pin("SER", "SER", "sig_in", "Serial data in.", ["pin 14", "data"]),
      Q("A", 15), pin("VCC", "VCC", "power", "Supply, 2 to 6 V. Run it from the same voltage as your board's logic.", ["pin 16", "2-6 V"], accepts=[2.0, 6.0])],
     "74HC595", "TI", "An 8-bit shift register feeding an 8-bit storage register and eight output drivers.",
     [["Supply", "2 to 6 V"], ["Output drive", "+-6 mA at 5 V"], ["Outputs", "8, chainable"], ["Package", "DIP-16"]],
     ["Eight LEDs at 20 mA each is far over the chip's total current budget. Use about 5 mA per LED, or a driver.",
      "Forgetting to pulse RCLK means nothing changes on the outputs.",
      "QA is pin 15, not pin 1. The pinout trips everyone up.",
      "Put a 100 nF capacitor across VCC and GND close to the chip."],
     [S("TI SN74HC595 datasheet (PDF)", TI + "sn74hc595.pdf", "pinout, supply range, output drive")],
     "Count in binary on 8 LEDs", "binary", """
     // 74HC595: count 0-255 in binary on eight LEDs.
     // Wiring: SER -> D11, SRCLK -> D12, RCLK -> D8, OE -> GND, SRCLR -> 5V, VCC -> 5V, GND -> GND
     //         each output QA..QH -> 1 kOhm -> LED -> GND

     const int DATA = 11, CLOCK = 12, LATCH = 8;

     void setup() {
       pinMode(DATA, OUTPUT); pinMode(CLOCK, OUTPUT); pinMode(LATCH, OUTPUT);
     }

     void loop() {
       for (int n = 0; n < 256; n++) {
         digitalWrite(LATCH, LOW);
         shiftOut(DATA, CLOCK, MSBFIRST, n);
         digitalWrite(LATCH, HIGH);      // all eight outputs change together
         delay(120);
       }
     }
     """, interfaces=["Serial in, parallel out"],
     wiring=[dict(pin="SER", to=f"{UNO}:D11"), dict(pin="SRCLK", to=f"{UNO}:D12"), dict(pin="RCLK", to=f"{UNO}:D8"),
             dict(pin="OE", to=f"{UNO}:GND_1", tie=True), dict(pin="SRCLR", to=f"{UNO}:5V", tie=True),
             dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

# ------------------------------------------------------------------ 74HC165
D_ = lambda d, n: pin(d, d, "sig_in", f"Parallel input {d}. Read with the others in one go when SH/LD pulses low. Do not leave it floating.", [f"pin {n}"])
chip("74hc165", "74HC165 shift register (input)", "The 74HC595's opposite: reads eight buttons or switches into one Arduino pin, and chains for more.",
     [pin("SH_LD", "SH/LD", "sig_in", "Shift/load. Low = copy all eight inputs in at once; high = shift them out.", ["pin 1"]),
      pin("CLK", "CLK", "sig_in", "Clock: each rising edge moves the next bit to QH.", ["pin 2"]),
      D_("E", 3), D_("F", 4), D_("G", 5), D_("H", 6),
      pin("QH_N", "QH'", "sig_out", "Inverted serial output. Usually unused.", ["pin 7"], drives_v="vcc"),
      G("GND", "GND", "Ground.", ["pin 8"]),
      pin("QH", "QH", "sig_out", "Serial output: the bits come out here, one per clock.", ["pin 9"], drives_v="vcc"),
      pin("SER", "SER", "sig_in", "Serial input from the next 74HC165 in a chain. Tie it to GND on the last one.", ["pin 10"]),
      D_("A", 11), D_("B", 12), D_("C", 13), D_("D", 14),
      pin("CLK_INH", "CLK INH", "sig_in", "Clock inhibit. High freezes the shifting. Tie it to GND normally.", ["pin 15"]),
      pin("VCC", "VCC", "power", "Supply, 2 to 6 V.", ["pin 16", "2-6 V"], accepts=[2.0, 6.0])],
     "74HC165", "TI", "Eight parallel-load latches feeding an 8-bit shift register.",
     [["Supply", "2 to 6 V"], ["Inputs", "8 parallel, chainable"], ["Package", "DIP-16"]],
     ["Every input needs a pull-up or pull-down resistor. A floating input reads random values.",
      "The first bit appears on QH right after the load, before any clock. Read it before the first clock pulse.",
      "CLK INH must be low or nothing shifts."],
     [S("TI SN74HC165 datasheet (PDF)", TI + "sn74hc165.pdf", "pinout, supply range, operation")],
     "Read 8 switches", "read8", """
     // 74HC165: read eight switches on three pins.
     // Wiring: SH/LD -> D8, CLK -> D12, QH -> D11, CLK INH -> GND, SER -> GND, VCC -> 5V
     //         each input A..H -> switch to 5V, with 10 kOhm to GND

     const int LOAD = 8, CLOCK = 12, DATA = 11;

     void setup() {
       pinMode(LOAD, OUTPUT); pinMode(CLOCK, OUTPUT); pinMode(DATA, INPUT);
       digitalWrite(CLOCK, LOW);
       Serial.begin(9600);
     }

     void loop() {
       digitalWrite(LOAD, LOW);  delayMicroseconds(5);   // copy the inputs in
       digitalWrite(LOAD, HIGH); delayMicroseconds(5);
       byte v = shiftIn(DATA, CLOCK, MSBFIRST);         // H first
       for (int b = 7; b >= 0; b--) Serial.print(bitRead(v, b));
       Serial.println();
       delay(250);
     }
     """, interfaces=["Parallel in, serial out"],
     wiring=[dict(pin="SH_LD", to=f"{UNO}:D8"), dict(pin="CLK", to=f"{UNO}:D12"), dict(pin="QH", to=f"{UNO}:D11"),
             dict(pin="CLK_INH", to=f"{UNO}:GND_1", tie=True), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_2")])

# ------------------------------------------------------------------ ULN2003A
IN = lambda k: pin(f"IN{k}", f"{k}B", "sig_in", f"Input {k}. A logic high here turns output {k} on (it pulls to ground).", [f"pin {k}"])
OUT = lambda k, n: pin(f"OUT{k}", f"{k}C", "lead", f"Output {k}: an open-collector Darlington that sinks up to 500 mA to ground. The load goes between your supply and this pin.", [f"pin {n}", "sinks 500 mA"])
chip("uln2003a", "ULN2003A Darlington array", "Seven transistor switches in one chip, with flyback diodes built in. The standard way to drive relays, steppers and solenoids from logic pins.",
     [IN(1), IN(2), IN(3), IN(4), IN(5), IN(6), IN(7), G("E", "E (GND)", "Common emitter: ground for all seven channels.", ["pin 8"]),
      pin("COM", "COM", "lead", "Common cathode of the flyback diodes. Connect it to the load supply (for example +12 V) when driving coils.", ["pin 9", "to load supply"]),
      OUT(7, 10), OUT(6, 11), OUT(5, 12), OUT(4, 13), OUT(3, 14), OUT(2, 15), OUT(1, 16)],
     "ULN2003A", "TI", "Seven Darlington transistor pairs, each with a base resistor for 5 V logic and a clamp diode to COM.",
     [["Output current", "500 mA per channel"], ["Output voltage", "50 V max"], ["Inputs", "5 V TTL/CMOS compatible"], ["Package", "DIP-16"]],
     ["It only sinks current (switches to ground). The load's other end goes to the supply.",
      "Leaving COM unconnected loses the flyback protection for coils.",
      "A Darlington drops about 1 V when on, so it gets warm at high current. Several channels at 500 mA at once is too much for the package.",
      "The 28BYJ-48 stepper boards use this exact chip."],
     [S("TI ULN2003A datasheet (PDF)", TI + "uln2003a.pdf", "pinout, current and voltage ratings, clamp diodes")],
     "Step a 28BYJ-48", "stepper", """
     // Drive a 28BYJ-48 unipolar stepper through a ULN2003A (half-step sequence).
     // Wiring: IN1..IN4 -> D8..D11, E -> GND, COM -> motor supply (5 V),
     //         OUT1..OUT4 -> motor coils, motor red wire -> 5 V

     const int PINS[4] = {8, 9, 10, 11};
     const byte SEQ[8] = {0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001};

     void setup() {
       for (int i = 0; i < 4; i++) pinMode(PINS[i], OUTPUT);
     }

     void loop() {
       for (long s = 0; s < 4096; s++) {            // about one turn of the output shaft
         for (int i = 0; i < 4; i++) digitalWrite(PINS[i], bitRead(SEQ[s % 8], i));
         delayMicroseconds(1200);
       }
       delay(1000);
     }
     """, interfaces=["Low-side switch"],
     wiring=[dict(pin="IN1", to=f"{UNO}:D8"), dict(pin="IN2", to=f"{UNO}:D9"), dict(pin="IN3", to=f"{UNO}:D10"), dict(pin="IN4", to=f"{UNO}:D11"),
             dict(pin="E", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ LM358
chip("lm358", "LM358 dual op-amp", "Two general-purpose amplifiers in one chip that run from a single supply. Used to boost tiny sensor signals or to build comparators.",
     [pin("OUT1", "OUT1", "sig_out", "Output of amplifier 1. It swings from about 0 V to about 1.5 V below the supply.", ["pin 1"], drives_v="vcc"),
      pin("IN1M", "IN1-", "lead", "Inverting input of amplifier 1.", ["pin 2"]),
      pin("IN1P", "IN1+", "lead", "Non-inverting input of amplifier 1.", ["pin 3"]),
      G("GND", "GND", "Ground (or the negative supply).", ["pin 4"]),
      pin("IN2P", "IN2+", "lead", "Non-inverting input of amplifier 2.", ["pin 5"]),
      pin("IN2M", "IN2-", "lead", "Inverting input of amplifier 2.", ["pin 6"]),
      pin("OUT2", "OUT2", "sig_out", "Output of amplifier 2.", ["pin 7"], drives_v="vcc"),
      pin("VCC", "V+", "power", "Supply, 3 to 30 V (single supply; 32 V absolute maximum; LM358B up to 36 V).", ["pin 8", "3-30 V"], accepts=[3.0, 30.0])],
     "LM358P", "TI", "Two op-amps sharing one supply. Their inputs work all the way down to ground, which is what makes single-supply use easy.",
     [["Supply", "3 to 30 V single (32 V absolute maximum; 36 V for the LM358B)"], ["Amplifiers", "2"], ["Inputs", "include ground"], ["Package", "DIP-8"]],
     ["The output cannot reach the supply rail: on 5 V it tops out around 3.5 V.",
      "Unused amplifiers should be tied off (follower with input to ground), not left floating.",
      "It is slow (about 1 MHz). Fine for sensors, not for audio-quality or fast signals."],
     [S("TI LM358 datasheet (PDF)", TI + "lm358.pdf", "pinout, supply range, input range")],
     "Read an amplified sensor", "amp", """
     // Read an LM358 stage (for example a x11 non-inverting amplifier) on A0.
     // Wiring: OUT1 -> A0, V+ -> 5V, GND -> GND; sensor -> IN1+; 100 kOhm OUT1 -> IN1-, 10 kOhm IN1- -> GND

     const float GAIN = 1 + 100.0 / 10.0;

     void setup() {
       Serial.begin(9600);
     }

     void loop() {
       float vout = analogRead(A0) * 5.0 / 1023.0;
       Serial.print("out ");
       Serial.print(vout, 3);
       Serial.print(" V  ->  sensor ");
       Serial.print(vout / GAIN * 1000.0, 1);
       Serial.println(" mV");
       delay(300);
     }
     """, interfaces=["Analog"],
     wiring=[dict(pin="OUT1", to=f"{UNO}:A0"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ L293D
chip("l293d", "L293D motor driver", "Two H-bridges in one chip: run two DC motors forwards and backwards, or one stepper, with diodes already inside.",
     [pin("EN12", "1,2EN", "sig_in", "Enable for channels 1 and 2 (motor A). PWM this pin to set speed.", ["pin 1", "PWM"]),
      pin("A1", "1A", "sig_in", "Input for output 1Y.", ["pin 2"]),
      pin("Y1", "1Y", "lead", "Output 1: one motor A terminal.", ["pin 3", "600 mA"]),
      G("GND1", "GND", "Ground and heat sink. All four GND pins go to ground.", ["pin 4"]),
      G("GND2", "GND", "Ground and heat sink.", ["pin 5"]),
      pin("Y2", "2Y", "lead", "Output 2: the other motor A terminal.", ["pin 6"]),
      pin("A2", "2A", "sig_in", "Input for output 2Y.", ["pin 7"]),
      pin("VCC2", "VCC2", "power", "Motor supply, 4.5 to 36 V.", ["pin 8", "motor power"], accepts=[4.5, 36.0]),
      pin("EN34", "3,4EN", "sig_in", "Enable for channels 3 and 4 (motor B).", ["pin 9", "PWM"]),
      pin("A3", "3A", "sig_in", "Input for output 3Y.", ["pin 10"]),
      pin("Y3", "3Y", "lead", "Output 3: motor B.", ["pin 11"]),
      G("GND3", "GND", "Ground and heat sink.", ["pin 12"]),
      G("GND4", "GND", "Ground and heat sink.", ["pin 13"]),
      pin("Y4", "4Y", "lead", "Output 4: motor B.", ["pin 14"]),
      pin("A4", "4A", "sig_in", "Input for output 4Y.", ["pin 15"]),
      pin("VCC1", "VCC1", "power", "5 V logic supply.", ["pin 16", "logic 5 V"], accepts=[4.5, 7.0])],
     "L293D", "TI", "Four half-bridges, each a pair of transistors that can connect its output to the motor supply or to ground, plus clamp diodes.",
     [["Motor supply", "4.5 to 36 V"], ["Current", "600 mA per channel (1.2 A peak)"], ["Channels", "4 half-bridges = 2 motors"], ["Package", "DIP-16"]],
     ["600 mA is small. Many hobby motors stall at well over 1 A and will overheat it.",
      "It drops about 1.5 to 2 V, so a 6 V supply gives the motor around 4 V.",
      "The four GND pins in the middle are the heat sink. Solder them to a big copper area.",
      "Share ground between the motor supply and the Arduino."],
     [S("TI L293D datasheet (PDF)", TI + "l293d.pdf", "pinout, supply range, current, diodes")],
     "Forward, back, speed", "motor", """
     // One DC motor on an L293D (channels 1 and 2).
     // Wiring: 1,2EN -> D9 (PWM), 1A -> D7, 2A -> D8, VCC1 -> 5V, VCC2 -> motor supply,
     //         all GND -> GND, motor between 1Y and 2Y

     const int EN = 9, A1_ = 7, A2_ = 8;

     void drive(int speed) {             // -255 .. 255
       digitalWrite(A1_, speed > 0);
       digitalWrite(A2_, speed < 0);
       analogWrite(EN, abs(speed));
     }

     void setup() {
       pinMode(EN, OUTPUT); pinMode(A1_, OUTPUT); pinMode(A2_, OUTPUT);
     }

     void loop() {
       for (int s = 0; s <= 255; s += 5) { drive(s); delay(30); }
       delay(800);
       drive(0); delay(400);
       for (int s = 0; s >= -255; s -= 5) { drive(s); delay(30); }
       delay(800);
       drive(0); delay(400);
     }
     """, interfaces=["H-bridge"],
     wiring=[dict(pin="EN12", to=f"{UNO}:D9"), dict(pin="A1", to=f"{UNO}:D7"), dict(pin="A2", to=f"{UNO}:D8"),
             dict(pin="VCC1", to=f"{UNO}:5V"), dict(pin="GND1", to=f"{UNO}:GND_1")])

# ------------------------------------------------------------------ 4N35
chip("4n35", "4N35 optocoupler", "An LED and a light-sensitive transistor sealed in one package: it passes a signal across without any electrical connection between the two sides.",
     [pin("A", "Anode", "anode", "LED anode. Drive it through a resistor, about 10 mA (50 mA absolute max).", ["pin 1"]),
      pin("C", "Cathode", "cathode", "LED cathode.", ["pin 2"]),
      pin("NC", "NC", "nc", "Not connected.", ["pin 3"]),
      pin("E", "Emitter", "lead", "Phototransistor emitter, usually to the far side's ground.", ["pin 4"]),
      pin("COL", "Collector", "lead", "Phototransistor collector. With a pull-up resistor it gives a logic signal on the isolated side.", ["pin 5", "50 mA max"]),
      pin("B", "Base", "lead", "Phototransistor base. Leave it open, or add a large resistor to ground to speed up switching.", ["pin 6"])],
     "4N35", "Vishay", "An infrared LED shining across a clear insulating gap onto an NPN phototransistor.",
     [["Isolation", "5000 V RMS"], ["LED current", "50 mA max, reverse 6 V max"], ["Transistor", "70 V, 50 mA max"], ["Package", "DIP-6"]],
     ["The LED needs a series resistor, like any LED.",
      "It is slow: several microseconds to switch. Fine for buttons or 9600 baud serial, not for fast signals.",
      "The two sides must have separate grounds, or the isolation does nothing.",
      "Isolation ratings are only met with proper spacing on the board. Keep mains wiring well away from the low-voltage side."],
     [S("Vishay 4N35 datasheet (PDF)", "https://www.vishay.com/docs/81181/4n35.pdf", "pinout, isolation, LED and transistor ratings")],
     "Send a signal across the gap", "isolated", """
     // 4N35: pin 9 lights the LED side, pin 2 reads the isolated transistor side.
     // Wiring: D9 -> 1 kOhm -> A (pin 1); C (pin 2) -> GND
     //         collector (pin 5) -> D2 (with INPUT_PULLUP); emitter (pin 4) -> GND
     // (In a real isolated design the two sides would use separate grounds.)

     void setup() {
       pinMode(9, OUTPUT);
       pinMode(2, INPUT_PULLUP);
       Serial.begin(9600);
     }

     void loop() {
       digitalWrite(9, HIGH);
       delay(5);
       Serial.print("LED on  -> output reads ");
       Serial.println(digitalRead(2));     // 0: transistor conducting
       digitalWrite(9, LOW);
       delay(5);
       Serial.print("LED off -> output reads ");
       Serial.println(digitalRead(2));     // 1: pulled up
       delay(1000);
     }
     """, interfaces=["Isolation"],
     wiring=[dict(pin="A", to=f"{UNO}:D9", via="1 kOhm"), dict(pin="C", to=f"{UNO}:GND_1"), dict(pin="COL", to=f"{UNO}:D2"), dict(pin="E", to=f"{UNO}:GND_2")])

# ------------------------------------------------------------------ MCP3008
CH = lambda k: pin(f"CH{k}", f"CH{k}", "lead", f"Analog input {k}, 0 V to VREF.", [f"pin {k + 1}"])
chip("mcp3008", "MCP3008 ADC", "Eight 10-bit analog inputs over SPI. The usual way to give a Raspberry Pi (which has no analog inputs) a set of them.",
     [CH(0), CH(1), CH(2), CH(3), CH(4), CH(5), CH(6), CH(7),
      G("DGND", "DGND", "Digital ground.", ["pin 9"]),
      pin("CS", "CS/SHDN", "sig_in", "Chip select, active low. Each SPI transfer starts by pulling it low.", ["pin 10"]),
      pin("DIN", "DIN", "sig_in", "SPI data in (MOSI): the channel select bits.", ["pin 11"]),
      pin("DOUT", "DOUT", "sig_out", "SPI data out (MISO): the 10-bit result.", ["pin 12"], drives_v="vcc"),
      pin("CLK", "CLK", "sig_in", "SPI clock.", ["pin 13"]),
      G("AGND", "AGND", "Analog ground.", ["pin 14"]),
      pin("VREF", "VREF", "power", "Reference voltage: the input that reads 1023. Usually tied to VDD.", ["pin 15"], accepts=[0.25, 5.5]),
      pin("VDD", "VDD", "power", "Supply, 2.7 to 5.5 V.", ["pin 16", "2.7-5.5 V"], accepts=[2.7, 5.5])],
     "MCP3008", "Microchip", "An 8-channel multiplexer feeding a 10-bit successive-approximation converter with an SPI interface.",
     [["Supply", "2.7 to 5.5 V"], ["Resolution", "10 bit (0-1023)"], ["Speed", "200 ksps at 5 V"], ["Interface", "SPI"], ["Package", "DIP-16"]],
     ["Inputs above VREF just read 1023; above VDD they can damage the chip.",
      "On a Raspberry Pi, power it from 3.3 V, not 5 V, so DOUT stays at 3.3 V.",
      "Slower SPI clocks give more accurate readings at low supply voltages."],
     [S("Microchip MCP3004/3008 datasheet (PDF)", "https://ww1.microchip.com/downloads/en/DeviceDoc/21295d.pdf", "pinout, supply range, sample rate, SPI protocol")],
     "Read channel 0 over SPI", "read_ch0", """
     // MCP3008 over SPI: read channel 0.
     // Wiring: CLK -> D13, DOUT -> D12, DIN -> D11, CS -> D10, VDD and VREF -> 5V, AGND and DGND -> GND

     #include <SPI.h>

     const int CS = 10;

     int readMCP3008(byte ch) {
       digitalWrite(CS, LOW);
       SPI.transfer(0x01);                               // start bit
       byte hi = SPI.transfer((0x08 | ch) << 4);         // single-ended, channel
       byte lo = SPI.transfer(0x00);
       digitalWrite(CS, HIGH);
       return ((hi & 0x03) << 8) | lo;
     }

     void setup() {
       pinMode(CS, OUTPUT);
       digitalWrite(CS, HIGH);
       SPI.begin();
       SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
       Serial.begin(9600);
     }

     void loop() {
       Serial.println(readMCP3008(0));
       delay(200);
     }
     """, interfaces=["SPI", "ADC"],
     wiring=[dict(pin="CLK", to=f"{UNO}:D13"), dict(pin="DOUT", to=f"{UNO}:D12"), dict(pin="DIN", to=f"{UNO}:D11"), dict(pin="CS", to=f"{UNO}:D10"),
             dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VREF", to=f"{UNO}:5V"), dict(pin="AGND", to=f"{UNO}:GND_1"), dict(pin="DGND", to=f"{UNO}:GND_2")])

# ------------------------------------------------------------------ MCP23017
GP = lambda port, k, n: pin(f"GP{port}{k}", f"GP{port}{k}", "io", f"I/O {port}{k}: input or output, with an optional internal pull-up. Up to 25 mA.", [f"pin {n}"], drives_v="vcc")
chip("mcp23017", "MCP23017 I/O expander", "Sixteen extra input/output pins over I2C, using just two wires. Up to eight of them can share the same bus.",
     [GP("B", k, k + 1) for k in range(8)] +
     [pin("VDD", "VDD", "power", "Supply, 1.8 to 5.5 V.", ["pin 9"], accepts=[1.8, 5.5]),
      G("VSS", "VSS", "Ground.", ["pin 10"]),
      pin("NC11", "NC", "nc", "Not connected.", ["pin 11"]),
      pin("SCK", "SCL", "sig_in", "I2C clock. Needs a pull-up to VDD too: 4.7 kOhm is a typical choice (the datasheet gives no value). The example wiring adds it.", ["pin 12"]),
      pin("SDA", "SDA", "io", "I2C data. Needs a pull-up to VDD: 4.7 kOhm is a typical choice (the datasheet gives no value). The example wiring adds it. Many breakout boards already have one.", ["pin 13"], drives_v=0),
      pin("NC14", "NC", "nc", "Not connected.", ["pin 14"]),
      pin("A0", "A0", "sig_in", "Address bit 0. Tie to GND or VDD; with all three low the address is 0x20.", ["pin 15"]),
      pin("A1", "A1", "sig_in", "Address bit 1.", ["pin 16"]),
      pin("A2", "A2", "sig_in", "Address bit 2.", ["pin 17"]),
      pin("RESET", "RESET", "sig_in", "Reset, active low. Must be tied high, never left floating.", ["pin 18", "tie high"]),
      pin("INTB", "INTB", "sig_out", "Interrupt for port B: goes active when an input changes.", ["pin 19"], drives_v="vcc"),
      pin("INTA", "INTA", "sig_out", "Interrupt for port A.", ["pin 20"], drives_v="vcc")] +
     [GP("A", k, 21 + k) for k in range(8)],
     "MCP23017", "Microchip", "Two 8-bit I/O ports with direction, pull-up and interrupt registers, behind an I2C interface.",
     [["Supply", "1.8 to 5.5 V"], ["I/O", "16, 25 mA per pin"], ["I2C", "100 kHz, 400 kHz, 1.7 MHz"], ["Addresses", "8 (A0-A2)"], ["Package", "DIP-28"]],
     ["RESET floating makes it reset randomly. Tie it to VDD.",
      "Address pins must be tied to GND or VDD, never left open.",
      "Pins start as inputs after power-up. Write the IODIR register to make them outputs.",
      "Later datasheets say GPA7 and GPB7 work as outputs only; avoid them as inputs."],
     [S("Microchip MCP23017 datasheet (PDF)", "https://ww1.microchip.com/downloads/en/devicedoc/20001952c.pdf", "pinout, supply, current, I2C speeds, registers")],
     "Blink port A over I2C", "blink_ports", """
     // MCP23017 without a library: make port A outputs and walk a bit across it.
     // Wiring: SCL -> A5, SDA -> A4, VDD -> 5V, VSS -> GND, A0-A2 -> GND (address 0x20), RESET -> 5V
     //         GPA0..GPA7 -> 1 kOhm -> LEDs -> GND

     #include <Wire.h>

     const byte ADDR = 0x20;
     const byte IODIRA = 0x00, GPIOA = 0x12;

     void writeReg(byte reg, byte val) {
       Wire.beginTransmission(ADDR);
       Wire.write(reg);
       Wire.write(val);
       Wire.endTransmission();
     }

     void setup() {
       Wire.begin();
       writeReg(IODIRA, 0x00);           // all of port A to outputs
     }

     void loop() {
       for (int b = 0; b < 8; b++) {
         writeReg(GPIOA, 1 << b);
         delay(120);
       }
     }
     """, interfaces=["I2C", "GPIO"],
     wiring=[dict(pin="SCK", to=f"{UNO}:A5"), dict(pin="SDA", to=f"{UNO}:A4"), dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1"),
             dict(pin="A0", to=f"{UNO}:GND_2", tie=True), dict(pin="A1", to=f"{UNO}:GND_2", tie=True), dict(pin="A2", to=f"{UNO}:GND_2", tie=True),
             dict(pin="RESET", to=f"{UNO}:5V", tie=True),
             dict(pin="SCK", to=f"{UNO}:5V", via="4.7 kOhm"), dict(pin="SDA", to=f"{UNO}:5V", via="4.7 kOhm")])

# ------------------------------------------------------------------ ATmega328P
def avr(pid, name, text, tags, kind="io"):
    return pin(pid, name, kind, text, tags, drives_v="vcc") if kind in ("io", "sig_out") else pin(pid, name, kind, text, tags)
PD = ["RXD", "TXD", "INT0", "INT1 / PWM", "", "PWM", "PWM", ""]
m328 = [pin("PC6", "RESET (PC6)", "ctl", "Reset, active low. Needs a 10 kOhm pull-up to VCC; the Uno's reset button pulls this low.", ["pin 1"])]
for k, n in zip(range(0, 5), (2, 3, 4, 5, 6)):
    m328.append(avr(f"PD{k}", f"PD{k}", f"Port D bit {k} (Arduino D{k}).", [f"pin {n}", f"D{k}"] + ([PD[k]] if PD[k] else [])))
m328 += [pin("VCC", "VCC", "power", "Supply, 1.8 to 5.5 V depending on clock speed (16 MHz needs about 4.5 V or more).", ["pin 7"], accepts=[1.8, 5.5]),
         G("GND8", "GND", "Ground.", ["pin 8"]),
         pin("PB6", "XTAL1 (PB6)", "lead", "Crystal connection. With a 16 MHz crystal and two 22 pF capacitors here and on XTAL2, it runs like an Uno.", ["pin 9"]),
         pin("PB7", "XTAL2 (PB7)", "lead", "Crystal connection.", ["pin 10"])]
for k, n in zip((5, 6, 7), (11, 12, 13)):
    m328.append(avr(f"PD{k}", f"PD{k}", f"Port D bit {k} (Arduino D{k}).", [f"pin {n}", f"D{k}"] + ([PD[k]] if PD[k] else [])))
PB = ["D8", "D9 / PWM", "D10 / PWM / SS", "D11 / PWM / MOSI", "D12 / MISO", "D13 / SCK"]
for k, n in zip(range(6), (14, 15, 16, 17, 18, 19)):
    m328.append(avr(f"PB{k}", f"PB{k}", f"Port B bit {k} (Arduino {PB[k].split(' ')[0]}).", [f"pin {n}"] + PB[k].split(" / ")))
m328 += [pin("AVCC", "AVCC", "power", "Supply for the ADC and port C. Connect to VCC even if you never use analog.", ["pin 20"], accepts=[1.8, 5.5]),
         pin("AREF", "AREF", "lead", "ADC reference. Usually just a 100 nF capacitor to ground.", ["pin 21"]),
         G("GND22", "GND", "Ground.", ["pin 22"])]
for k, n in zip(range(6), (23, 24, 25, 26, 27, 28)):
    m328.append(avr(f"PC{k}", f"PC{k}", f"Port C bit {k} (Arduino A{k}). Also an analog input." + (" Also I2C SDA." if k == 4 else " Also I2C SCL." if k == 5 else ""), [f"pin {n}", f"A{k}"]))
chip("atmega328p", "ATmega328P (DIP)", "The chip at the heart of the Arduino Uno, on its own. Add a crystal and two capacitors and you have a 5-dollar Arduino on a breadboard.",
     m328, "ATMEGA328P", "-PU", "An 8-bit AVR core with 32 KB flash, 2 KB RAM, 1 KB EEPROM, timers, an ADC and serial, I2C and SPI ports.",
     [["Flash / SRAM / EEPROM", "32 KB / 2 KB / 1 KB"], ["Supply", "1.8 to 5.5 V"], ["Clock", "up to 20 MHz"], ["Package", "DIP-28"]],
     ["Both VCC and AVCC, and both GND pins, must be connected.",
      "A blank chip has no bootloader. Burn one (Uno as ISP) or program it over ICSP.",
      "Without a crystal it can run on its internal 8 MHz clock, but only after the fuses are set for it.",
      "Put 100 nF capacitors right at VCC and AVCC."],
     [S("Microchip ATmega328P datasheet (PDF)", "https://ww1.microchip.com/downloads/aemDocuments/documents/MCU08/ProductDocuments/DataSheets/ATmega48A-PA-88A-PA-168A-PA-328-P-DS-DS40002061B.pdf", "pinout, memory, supply, clock")],
     "Blink on a breadboard Arduino", "blink_bare", """
     // A bare ATmega328P with a 16 MHz crystal behaves like an Uno, so normal sketches work.
     // Wiring: VCC + AVCC -> 5V, both GND -> GND, 16 MHz crystal on pins 9/10 with 22 pF to GND,
     //         10 kOhm from RESET to 5V, LED + 1 kOhm on pin 19 (D13)

     void setup() {
       pinMode(13, OUTPUT);        // physical pin 19 (PB5)
     }

     void loop() {
       digitalWrite(13, HIGH); delay(500);
       digitalWrite(13, LOW);  delay(500);
     }
     """, interfaces=["UART", "I2C", "SPI", "ADC", "PWM"], logic=5.0, camera=(20, 50, 40))

# ------------------------------------------------------------------ ATtiny85
chip("attiny85", "ATtiny85", "A whole microcontroller in 8 pins: 8 KB of flash and six I/O pins, small enough for wearables and tiny gadgets.",
     [pin("PB5", "RESET (PB5)", "ctl", "Reset, active low. It can become a sixth I/O pin, but then you can no longer program it the normal way.", ["pin 1"]),
      pin("PB3", "PB3", "io", "I/O, analog input ADC3.", ["pin 2", "ADC3"], drives_v="vcc"),
      pin("PB4", "PB4", "io", "I/O, analog input ADC2, PWM.", ["pin 3", "ADC2", "PWM"], drives_v="vcc"),
      G("GND", "GND", "Ground.", ["pin 4"]),
      pin("PB0", "PB0", "io", "I/O, PWM, MOSI and I2C SDA (USI).", ["pin 5", "PWM", "SDA"], drives_v="vcc"),
      pin("PB1", "PB1", "io", "I/O, PWM, MISO.", ["pin 6", "PWM"], drives_v="vcc"),
      pin("PB2", "PB2", "io", "I/O, analog input ADC1, SCK and I2C SCL (USI).", ["pin 7", "ADC1", "SCL"], drives_v="vcc"),
      pin("VCC", "VCC", "power", "Supply, 2.7 to 5.5 V (1.8 V for the ATtiny85V).", ["pin 8"], accepts=[2.7, 5.5])],
     "ATTINY85", "-20PU", "An 8-bit AVR core with 8 KB flash, 512 bytes each of RAM and EEPROM, two timers and an ADC.",
     [["Flash / SRAM / EEPROM", "8 KB / 512 B / 512 B"], ["Supply", "2.7 to 5.5 V (V version 1.8 V)"], ["I/O", "6 (5 without giving up reset)"], ["Package", "DIP-8"]],
     ["It has no USB and no serial port. Program it with an Uno running 'Arduino as ISP'.",
      "Install a core (ATTinyCore) to compile for it from the Arduino IDE.",
      "Out of the box it runs at 1 MHz: the CKDIV8 fuse divides the 8 MHz RC clock by 8. Change the fuses with a programmer to run at 8 MHz.",
      "There is no hardware I2C; libraries use the USI unit instead."],
     [S("Microchip ATtiny25/45/85 datasheet (PDF)", "https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-2586-AVR-8-bit-Microcontroller-ATtiny25-ATtiny45-ATtiny85_Datasheet.pdf", "pinout, memory, supply")],
     "Fade an LED", "fade_tiny", """
     // ATtiny85: fade an LED on PB0 (physical pin 5).
     // Wiring: VCC -> 5V, GND -> GND, PB0 -> 1 kOhm -> LED -> GND
     // Compile with ATTinyCore (board: ATtiny25/45/85).

     const int LED = 0;              // PB0, a PWM pin

     void setup() {
       pinMode(LED, OUTPUT);
     }

     void loop() {
       for (int b = 0; b < 256; b++) { analogWrite(LED, b); delay(4); }
       for (int b = 255; b >= 0; b--) { analogWrite(LED, b); delay(4); }
     }
     """, fqbn="ATTinyCore:avr:attinyx5:chip=85,clock=8internal", interfaces=["ADC", "PWM", "USI"], logic=5.0)

# ------------------------------------------------------------------ CD4051B
CHX = lambda k, n: pin(f"CH{k}", f"CH{k}", "lead", f"Channel {k}: connected to COM when A, B and C select {k}. Works both ways, for analog or digital signals.", [f"pin {n}"])
chip("cd4051b", "CD4051B analog multiplexer", "An eight-way rotary switch you turn with three logic pins: lets one analog input read eight sensors.",
     [CHX(4, 1), CHX(6, 2), pin("COM", "COM", "lead", "The common terminal: connect it to your analog input.", ["pin 3"]), CHX(7, 4), CHX(5, 5),
      pin("INH", "INH", "sig_in", "Inhibit. High disconnects every channel. Tie it to GND normally.", ["pin 6"]),
      pin("VEE", "VEE", "lead", "Negative supply for the analog switches. Tie it to GND for signals between 0 V and VDD.", ["pin 7"]),
      G("VSS", "VSS", "Ground.", ["pin 8"]),
      pin("C", "C", "sig_in", "Channel select bit 2 (value 4).", ["pin 9"]),
      pin("B", "B", "sig_in", "Channel select bit 1 (value 2).", ["pin 10"]),
      pin("A", "A", "sig_in", "Channel select bit 0 (value 1).", ["pin 11"]),
      CHX(3, 12), CHX(0, 13), CHX(1, 14), CHX(2, 15),
      pin("VDD", "VDD", "power", "Positive supply, 3 to 20 V.", ["pin 16"], accepts=[3.0, 20.0])],
     "CD4051BE", "TI", "Eight CMOS analog switches and a 3-to-8 decoder that turns exactly one of them on.",
     [["Supply", "3 to 20 V"], ["On resistance", "about 125 Ohm typical"], ["Channels", "8 to 1, both directions"], ["Package", "DIP-16"]],
     ["Signals must stay between VEE and VDD.",
      "The switch adds about 125 Ohm. Fine for an ADC input, bad for anything carrying current.",
      "Give the selected channel a moment to settle before reading it."],
     [S("TI CD4051B datasheet (PDF)", TI + "cd4051b.pdf", "pinout, supply range, on resistance")],
     "Read 8 pots on one pin", "mux8", """
     // CD4051B: read eight analog sensors through A0.
     // Wiring: A -> D2, B -> D3, C -> D4, COM -> A0, INH, VEE, VSS -> GND, VDD -> 5V

     const int SEL[3] = {2, 3, 4};

     int readChannel(int ch) {
       for (int i = 0; i < 3; i++) digitalWrite(SEL[i], bitRead(ch, i));
       delayMicroseconds(50);                 // let the switch settle
       return analogRead(A0);
     }

     void setup() {
       for (int i = 0; i < 3; i++) pinMode(SEL[i], OUTPUT);
       Serial.begin(9600);
     }

     void loop() {
       for (int ch = 0; ch < 8; ch++) {
         Serial.print(readChannel(ch));
         Serial.print(ch < 7 ? '\\t' : '\\n');
       }
       delay(250);
     }
     """, interfaces=["Analog switch"],
     wiring=[dict(pin="A", to=f"{UNO}:D2"), dict(pin="B", to=f"{UNO}:D3"), dict(pin="C", to=f"{UNO}:D4"), dict(pin="COM", to=f"{UNO}:A0"),
             dict(pin="INH", to=f"{UNO}:GND_1", tie=True), dict(pin="VSS", to=f"{UNO}:GND_2"), dict(pin="VDD", to=f"{UNO}:5V")])

# ------------------------------------------------------------------ 24LC256
chip("24lc256", "24LC256 EEPROM", "32 KB of memory that keeps its contents with the power off, over I2C. For logs, settings and anything too big for the Arduino's own EEPROM.",
     [pin("A0", "A0", "sig_in", "Address bit 0. With A0-A2 low the address is 0x50.", ["pin 1"]),
      pin("A1", "A1", "sig_in", "Address bit 1.", ["pin 2"]),
      pin("A2", "A2", "sig_in", "Address bit 2.", ["pin 3"]),
      G("VSS", "VSS", "Ground.", ["pin 4"]),
      pin("SDA", "SDA", "io", "I2C data, open drain. Needs a pull-up to VCC: the datasheet's typical value is 10 kOhm at 100 kHz (2 kOhm at 400 kHz). The example wiring adds 10 kOhm.", ["pin 5"], drives_v=0),
      pin("SCL", "SCL", "sig_in", "I2C clock. Needs a pull-up to VCC too: 10 kOhm, the same as SDA, in the example wiring.", ["pin 6"]),
      pin("WP", "WP", "sig_in", "Write protect. High blocks all writes; tie to GND to allow them.", ["pin 7"]),
      pin("VCC", "VCC", "power", "Supply, 2.5 to 5.5 V.", ["pin 8"], accepts=[2.5, 5.5])],
     "24LC256", "-I/P", "A 256-kilobit (32 KB) EEPROM array with an I2C interface and a 64-byte write buffer.",
     [["Size", "256 Kbit = 32 KB"], ["Supply", "2.5 to 5.5 V"], ["I2C", "100 and 400 kHz"], ["Page write", "64 bytes, 5 ms"], ["Endurance", "1,000,000 write cycles"]],
     ["Each write takes up to 5 ms. Wait (or poll for an ACK) before the next one.",
      "A page write that crosses a 64-byte boundary wraps around and overwrites the start of the page.",
      "Writes wear it out eventually. Do not rewrite the same byte in a tight loop."],
     [S("Microchip 24AA256/24LC256/24FC256 datasheet (PDF)", "https://ww1.microchip.com/downloads/en/DeviceDoc/24AA256-24LC256-24FC256-Data-Sheet-20001203W.pdf", "pinout, supply, I2C speeds, page size, write time, endurance")],
     "Write and read back a byte", "eeprom_rw", """
     // 24LC256 over I2C: write a byte, wait for the write cycle, read it back.
     // Wiring: SDA -> A4, SCL -> A5, A0-A2 and WP -> GND, VCC -> 5V, VSS -> GND

     #include <Wire.h>

     const byte EEPROM_ADDR = 0x50;

     void writeByte(unsigned int addr, byte val) {
       Wire.beginTransmission(EEPROM_ADDR);
       Wire.write(addr >> 8);
       Wire.write(addr & 0xFF);
       Wire.write(val);
       Wire.endTransmission();
       delay(5);                         // write cycle time
     }

     byte readByte(unsigned int addr) {
       Wire.beginTransmission(EEPROM_ADDR);
       Wire.write(addr >> 8);
       Wire.write(addr & 0xFF);
       Wire.endTransmission();
       Wire.requestFrom(EEPROM_ADDR, (byte)1);
       return Wire.available() ? Wire.read() : 0xFF;
     }

     void setup() {
       Serial.begin(9600);
       Wire.begin();
       writeByte(1234, 42);
       Serial.print("read back: ");
       Serial.println(readByte(1234));     // 42, even after a power cycle
     }

     void loop() {}
     """, interfaces=["I2C"],
     wiring=[dict(pin="SDA", to=f"{UNO}:A4"), dict(pin="SCL", to=f"{UNO}:A5"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="VSS", to=f"{UNO}:GND_1"),
             dict(pin="WP", to=f"{UNO}:GND_2", tie=True), dict(pin="A0", to=f"{UNO}:GND_2", tie=True), dict(pin="A1", to=f"{UNO}:GND_2", tie=True), dict(pin="A2", to=f"{UNO}:GND_2", tie=True),
             dict(pin="SDA", to=f"{UNO}:5V", via="10 kOhm"), dict(pin="SCL", to=f"{UNO}:5V", via="10 kOhm")])

# ------------------------------------------------------------------ CD4017B
Qd = lambda k, n: pin(f"Q{k}", f"Q{k}", "sig_out", f"Decoded output {k}: high during count {k}, low otherwise.", [f"pin {n}"], drives_v="vcc")
chip("cd4017b", "CD4017B decade counter", "Counts clock pulses and lights one of ten outputs in turn. Paired with a 555 it makes the classic LED chaser.",
     [Qd(5, 1), Qd(1, 2), Qd(0, 3), Qd(2, 4), Qd(6, 5), Qd(7, 6), Qd(3, 7), G("VSS", "VSS", "Ground.", ["pin 8"]), Qd(8, 9), Qd(4, 10), Qd(9, 11),
      pin("CARRY", "CARRY OUT", "sig_out", "Goes high for counts 0-4 and low for 5-9: one pulse per ten clocks, to drive the next counter.", ["pin 12"], drives_v="vcc"),
      pin("INH", "CLOCK INHIBIT", "sig_in", "High stops counting. Tie it to VSS normally.", ["pin 13"]),
      pin("CLK", "CLOCK", "sig_in", "Each rising edge advances the count.", ["pin 14"]),
      pin("RST", "RESET", "sig_in", "High resets the count to 0. Connect an output here to count to less than 10.", ["pin 15"]),
      pin("VDD", "VDD", "power", "Supply, 3 to 18 V.", ["pin 16"], accepts=[3.0, 18.0])],
     "CD4017BE", "TI", "A 5-stage Johnson counter with decoding logic, so exactly one of ten outputs is high at a time.",
     [["Supply", "3 to 18 V"], ["Clock", "2.5 MHz at 5 V"], ["Outputs", "10 decoded + carry"], ["Package", "DIP-16"]],
     ["The outputs are weak CMOS outputs. LEDs need resistors and stay fairly dim; use a transistor for more.",
      "Pin numbers do not run in count order. Follow the pin map.",
      "Never leave RESET or CLOCK INHIBIT floating."],
     [S("TI CD4017B datasheet (PDF)", TI + "cd4017b.pdf", "pinout (terminal diagram), supply range, clock speed")],
     "Clock it from the Arduino", "chaser", """
     // Drive a CD4017B's clock from pin 7 to step an LED chaser.
     // Wiring: CLOCK -> D7, RESET -> D6, CLOCK INHIBIT and VSS -> GND, VDD -> 5V,
     //         Q0..Q9 -> 1 kOhm -> LEDs -> GND

     void setup() {
       pinMode(7, OUTPUT);
       pinMode(6, OUTPUT);
       digitalWrite(6, HIGH); delay(1); digitalWrite(6, LOW);    // start at Q0
     }

     void loop() {
       digitalWrite(7, HIGH);
       delay(5);
       digitalWrite(7, LOW);
       delay(95);                        // ten steps per second
     }
     """, interfaces=["Counter"],
     wiring=[dict(pin="CLK", to=f"{UNO}:D7"), dict(pin="RST", to=f"{UNO}:D6"), dict(pin="INH", to=f"{UNO}:GND_1", tie=True),
             dict(pin="VSS", to=f"{UNO}:GND_2"), dict(pin="VDD", to=f"{UNO}:5V")])

# ------------------------------------------------------------------ LM386
chip("lm386", "LM386 audio amplifier", "A tiny power amplifier that drives a small speaker straight from a sensor, a tone or a phone's headphone signal.",
     [pin("GAIN1", "GAIN", "lead", "Gain setting. Open = gain 20; a 10 uF capacitor to pin 8 = gain 200.", ["pin 1"]),
      pin("INM", "-INPUT", "lead", "Inverting input, usually to ground.", ["pin 2"]),
      pin("INP", "+INPUT", "lead", "Audio in, through a volume pot. Ground-referenced, so no biasing needed.", ["pin 3"]),
      G("GND", "GND", "Ground.", ["pin 4"]),
      pin("VOUT", "VOUT", "lead", "Output. Feed the speaker through a 250 uF capacitor, with 10 Ohm + 50 nF to ground for stability.", ["pin 5"]),
      pin("VS", "VS", "power", "Supply, 4 to 12 V for the LM386N-1.", ["pin 6"], accepts=[4.0, 12.0]),
      pin("BYP", "BYPASS", "lead", "Bypass: a capacitor to ground reduces hum from the supply.", ["pin 7"]),
      pin("GAIN8", "GAIN", "lead", "Gain setting (see pin 1).", ["pin 8"])],
     "LM386N-1", "TI", "A low-voltage audio power amplifier with a fixed internal gain of 20 that external parts can raise to 200.",
     [["Supply", "4 to 12 V (LM386N-1)"], ["Gain", "20 to 200"], ["Quiescent current", "4 mA"], ["Package", "DIP-8"]],
     ["It oscillates without the 10 Ohm + 50 nF network on the output.",
      "Gain 200 also amplifies every bit of noise. Start at 20.",
      "Never connect the speaker without the output capacitor: DC through the speaker heats it."],
     [S("TI LM386 datasheet (PDF)", TI + "lm386.pdf", "pinout, supply range, gain, application circuit")],
     "Play a tune through it", "tune", """
     // Play a short tune into an LM386.
     // Wiring: D8 -> 10 kOhm -> 10 kOhm pot -> +INPUT; -INPUT, GND -> GND; VS -> 5-9 V;
     //         VOUT -> 250 uF -> speaker -> GND

     const int NOTES[] = {262, 294, 330, 349, 392, 440, 494, 523};

     void setup() {}

     void loop() {
       for (int i = 0; i < 8; i++) { tone(8, NOTES[i], 180); delay(220); }
       noTone(8);
       delay(1000);
     }
     """, interfaces=["Audio"])
print("dip batch written")
