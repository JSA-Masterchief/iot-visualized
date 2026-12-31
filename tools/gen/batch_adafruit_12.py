"""Batch: Adafruit power monitor, load-cell ADC, I2C helpers and 3-pin STEMMA sensors (adafruit5 group, second run, round 15, batch 12).

Same method as batch_adafruit_6.py (whose helpers it imports): geometry from Adafruit's Eagle .brd files, pin
labels from the Eagle net names where the silkscreen is drawn as shapes, pin texts from the adafruit.com product
page and the learn.adafruit.com guide named in each part's sources.

    python batch_adafruit_12.py <folder with <repo>/<file>.brd>
"""
from batch_adafruit_6 import (add_board, srcs, scan_sketch, sensor_code, part, SENSOR_WIRING, GND, p_3vo, UNO)

if __name__ == "__main__":
    SCL35 = ("io", "I2C clock. 3-5V logic, with a 10K pullup (guide).", {})
    SDA35 = ("io", "I2C data. 3-5V logic, with a 10K pullup (guide).", {})
    NOTE_NETS = "Header pads are named from the Eagle net names because the silkscreen is drawn as shapes."

    # ============================================================= 1. INA228
    add_board(
        "adafruit-ina228", "Adafruit-INA228-PCB", "Adafruit INA228 I2C Power Monitor.brd",
        {"JP2": ["VIN", "GND", "SCL", "SDA", "VBUS", "VIN-", "VIN+", "ALRT"]}, {"VIN-": "VINM", "VIN+": "VINP"},
        "INA228 85V 20-bit power monitor (Adafruit, STEMMA QT)", "sensor",
        "A TI INA228 high or low side current, bus voltage and power monitor with a 20-bit ADC, on a STEMMA QT breakout with a screw terminal.",
        ["I2C", "analog"],
        [["Common-mode range", "up to 85VDC, high or low side (product page)"],
         ["ADC", "20-bit (product page)"],
         ["Accuracy", "better than 1% (product page)"],
         ["I2C address", "0x40 default; up to 4 boards with the A0 and A1 jumpers (guide)"],
         ["Supply", "3V or 5V on VIN (guide)"],
         ["Board", "25.8mm x 20.2mm x 10.1mm (product page)"]],
        ["Low-side by default: the VBUS jumper on the back is open. Close it to connect VBUS to VIN+ for high-side measurement (guide).",
         "For low-side measurement connect VIN- to ground and VIN+ to the load's lowest potential, and VBUS to the highest project voltage, up to 85V (guide).",
         "For high-side measurement connect VIN+ to VBUS (the highest project voltage) and VIN- to the load's highest potential (guide).",
         "ALRT is the alert pin; its default state is active low (guide).",
         "The measurement inputs also appear on the 3-pin terminal block on the top edge; its pads are drawn but not listed."],
        srcs("5832", "Adafruit INA228 - I2C 85V, 20-bit High or Low Side Power Monitor - STEMMA QT / Qwiic",
             "85VDC common-mode, 20-bit ADC, better than 1% accuracy, 3V or 5V logic, board dimensions",
             "adafruit-ina228-i2c-power-monitor", "pinouts", "Adafruit INA228 I2C Power Monitor: pinouts",
             "default I2C address 0x40, VIN, GND, SCL, SDA, VIN+, VIN-, VBUS, VBUS jumper, ALRT, A0 and A1 jumpers",
             "Adafruit-INA228-PCB", "Adafruit INA228 I2C Power Monitor.brd",
             "board outline, holes, the 8-pin header (labels from Eagle net names), the terminal block and the INA228 position"),
        {"VIN": ("power", "Power in, 3V or 5V; give it the same voltage as your microcontroller's logic (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND, "SCL": SCL35, "SDA": SDA35,
         "VBUS": ("analog", "Bus voltage input, up to 85V. The VBUS jumper on the back joins it to VIN+ for high-side measurement (guide).", {}),
         "VINM": ("analog", "Negative shunt input (VIN-): to ground for low-side measurement, or to the load's highest potential for high-side (guide).", {}),
         "VINP": ("analog", "Positive shunt input (VIN+) (guide).", {}),
         "ALRT": ("sig_out", "Alert / interrupt pin, active low by default (guide).", {})},
        [part("chip", "INA228 (Eagle file IC1, MSOP-10)", "The INA228 power monitor (Eagle file IC1, 10-pin MSOP).")],
        {"chip": "IC1"}, SENSOR_WIRING,
        sensor_code("Find the INA228 on the I2C bus"),
        "find_ina228", scan_sketch("INA228 breakout.", "Expect 0x40."), note=NOTE_NETS)

    # ============================================================= 2. HX711
    HX_SKETCH = """
// Read raw 24-bit counts from the HX711 (channel A, gain 128). Library-free: two digital pins.
// Wiring: VIN -> 5V, GND -> GND, SCK -> D3, DATA -> D2, bridge wires on A+ / A- / E+ / E-.
// Raw counts only: you tare and scale them yourself.

const int PIN_DATA = 2;
const int PIN_SCK = 3;

long readRaw() {
  while (digitalRead(PIN_DATA) == HIGH) {}   // low when a conversion is ready
  long v = 0;
  for (int i = 0; i < 24; i++) {
    digitalWrite(PIN_SCK, HIGH);
    delayMicroseconds(1);
    v = (v << 1) | digitalRead(PIN_DATA);
    digitalWrite(PIN_SCK, LOW);
    delayMicroseconds(1);
  }
  digitalWrite(PIN_SCK, HIGH);               // 25th pulse selects channel A, gain 128 for the next reading
  delayMicroseconds(1);
  digitalWrite(PIN_SCK, LOW);
  if (v & 0x800000L) v |= 0xFF000000L;       // sign extend
  return v;
}

void setup() {
  Serial.begin(9600);
  pinMode(PIN_DATA, INPUT);
  pinMode(PIN_SCK, OUTPUT);
  digitalWrite(PIN_SCK, LOW);
}

void loop() {
  Serial.println(readRaw());
  delay(200);
}
"""
    add_board(
        "adafruit-hx711", "Adafruit-HX711-24-bit-ADC-PCB", "Adafruit HX711 ADC Breakout.brd",
        {"JP1": ["VIN", "VIO", "GND", "SCK", "DATA", "RATE"], "JP2": ["E+", "B-", "B+", "A+", "A-", "E-"]},
        {"E+": "EXC_P", "E-": "EXC_N", "A+": "A_P", "A-": "A_N", "B+": "B_P", "B-": "B_N"},
        "HX711 24-bit load cell ADC (Adafruit)", "sensor",
        "An Avia HX711 24-bit differential ADC with gain amplifier for load cells and strain gauges, on a breakout with a 6-way terminal block.",
        ["analog", "GPIO"],
        [["Inputs", "two selectable differential input channels (product page)"],
         ["Gain", "32 on channel B, 64 or 128 on channel A (product page)"],
         ["Data rate", "selectable 10SPS or 80SPS (product page)"],
         ["Supply", "2.6 ~ 5.5V operation (product page)"],
         ["Current", "normal operation < 1.5mA, power down < 1uA (product page)"],
         ["Board", "25.5mm x 23.0mm x 12.1mm (product page)"]],
        ["The HX711 uses pseudo-SPI: any two digital pins work for SCK and DATA (guide).",
         "RATE low gives 10 SPS and high gives 80 SPS. The slide switch on the board labeled Rate (L or H) sets it (guide).",
         "Wire a strain gauge as E- black, E+ red, A+ green, A- white (guide).",
         "VIO is the output of the chip's regulator for its digital supply. Soldering the open jumper on the back closed connects VIN to VIO (guide).",
         "The sketch here gives raw counts; taring and scaling to units is up to you."],
        srcs("5974", "Adafruit HX711 24-bit ADC for Load Cells / Strain Gauges",
             "two differential channels, gains 32, 64, 128, 10SPS or 80SPS, 2.6 ~ 5.5V supply, current, board dimensions",
             "adafruit-hx711-24-bit-adc", "pinouts", "Adafruit HX711 24-bit ADC: pinouts",
             "VIN, VIO, GND, SCK, DATA, RATE (low 10 SPS, high 80 SPS), RATE switch, 6-pin terminal block E+ E- A+ A- B+ B-",
             "Adafruit-HX711-24-bit-ADC-PCB", "Adafruit HX711 ADC Breakout.brd",
             "board outline, holes, the 6-pin header and the 6-pin terminal block (labels from Eagle net names), the HX711 and switch positions"),
        {"VIN": ("power", "Power in; give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide). The chip runs on 2.6 ~ 5.5V (product page).", dict(accepts=[2.6, 5.5])),
         "VIO": ("analog", "Output of the HX711's on-chip regulator for its digital supply (guide). The guide gives no voltage. Do not feed power into it.", {}),
         "GND": GND,
         "SCK": ("sig_in", "Serial clock input (guide).", {}),
         "DATA": ("sig_out", "Serial data output (guide).", {}),
         "RATE": ("sig_in", "Output data rate control: low is 10 SPS, high is 80 SPS (guide). The Rate slide switch drives it.", {}),
         "EXC_P": ("analog", "E+: the analog power output for the strain gauge (red wire) (guide). Do not feed power into it.", {}),
         "EXC_N": ("gnd", "E-: common ground for the strain gauge (black wire) (guide).", {}),
         "A_P": ("analog", "Channel A positive input (green wire on a strain gauge) (guide).", {}),
         "A_N": ("analog", "Channel A negative input (white wire on a strain gauge) (guide).", {}),
         "B_P": ("analog", "Channel B positive input, the secondary input (guide).", {}),
         "B_N": ("analog", "Channel B negative input, the secondary input (guide).", {})},
        [part("chip", "HX711 ADC (Eagle file X3, SO-16)", "The HX711 24-bit ADC (Eagle file X3, 16-pin SOP).")],
        {"chip": "X3"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
         dict(pin="SCK", to=f"{UNO}:D3"), dict(pin="DATA", to=f"{UNO}:D2")],
        dict(title="Read raw HX711 counts", fqbn="arduino:avr:uno", libraries=[]),
        "read_hx711", HX_SKETCH,
        note=NOTE_NETS + " The terminal-block pads are named from the Eagle nets (VPP is E+, GND is E-).")

    # ============================================================= 3. LTC4316
    add_board(
        "adafruit-ltc4316", "Adafruit-LTC4316-PCB", "Adafruit LTC4316.brd",
        {"JP2": ["VIN", "GND", "SCI", "SDI", "SCO", "SDO", "RDY", "ENA"]}, {},
        "LTC4316 I2C address translator (Adafruit, STEMMA QT)", "sensor",
        "An LTC4316 that XORs the address on its output side, so a sensor with a fixed address can share a bus with an identical one. Two STEMMA QT ports, input and output.",
        ["I2C"],
        [["Translation", "DIP switch 1 flips A5 and switch 2 flips A4; A6 is always flipped (guide)"],
         ["Extra translation", "a through-hole resistor at XORL sets the 'bottom' 3 address bits (guide)"],
         ["Board", "25.2mm x 17.7mm x 5.8mm (product page)"]],
        ["The connector on the left, above VIN, is the input side; the connector on the right, above ENA, is the output side (guide).",
         "You need to reset the LTC4316 if you change the translation address: toggle ENA low (guide).",
         "RDY is an output that releases high when the chip has finished configuring the address translation byte (guide).",
         "XOR address math gets complicated fast: use an I2C scanner to debug (guide).",
         "All four I2C pins have 10K pullups (guide)."],
        srcs("5914", "Adafruit LTC4316 I2C Address Translator - Stemma QT / Qwiic",
             "I2C address translator, board dimensions",
             "adafruit-ltc4316-i2c-address-translator", "pinouts", "Adafruit LTC4316 I2C Address Translator: pinouts",
             "VIN, GND, SCI, SDI, SCO, SDO, RDY, ENA, DIP switches A5 / A4, XORL resistor spot, input and output STEMMA QT ports",
             "Adafruit-LTC4316-PCB", "Adafruit LTC4316.brd",
             "board outline, holes, the 8-pin header (labels from Eagle net names), the LTC4316 and DIP switch positions"),
        {"VIN": ("power", "Power in; give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND,
         "SCI": ("io", "I2C clock, input side: connect to your I2C controller's clock line. 10K pullup (guide).", {}),
         "SDI": ("io", "I2C data, input side: connect to your I2C controller's data line. 10K pullup (guide).", {}),
         "SCO": ("io", "I2C clock, output side: connect to the clock line of the sensor whose address you change. 10K pullup (guide).", {}),
         "SDO": ("io", "I2C data, output side: connect to the data line of the sensor whose address you change. 10K pullup (guide).", {}),
         "RDY": ("sig_out", "Ready output: releases high when the chip has finished configuring the address translation byte (guide).", {}),
         "ENA": ("sig_in", "Enable input: toggle it low to restart the configuration of the address translation byte (guide).", {})},
        [part("chip", "LTC4316 (Eagle file X1, DFN-10)", "The LTC4316 address translator (Eagle file X1, 10-pin DFN)."),
         part("dip", "Address DIP switch (Eagle file SW1)", "The two-position DIP switch at the top center that sets which address bits are flipped (guide).")],
        {"chip": "X1", "dip": "SW1"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
         dict(pin="SCI", to=f"{UNO}:SCL"), dict(pin="SDI", to=f"{UNO}:SDA")],
        sensor_code("Scan the input side of the LTC4316"),
        "find_ltc4316", scan_sketch("LTC4316 address translator.", "With a sensor on the output side you should see its address with the translated bits flipped; the translator itself does not answer."),
        note=NOTE_NETS)

    # ============================================================= 4. ADG728
    add_board(
        "adafruit-adg728", "Adafruit-ADG728-1-to-8-Analog-Matrix-Switch-PCB", "Adafruit ADG728 1-to-8 Analog Matrix Switch.brd",
        {"JP3": ["VIN", "GND", "SCL", "SDA", "A0", "A1", "RST", "D"], "JP2": ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"]}, {},
        "ADG728 1-to-8 analog matrix switch (Adafruit, STEMMA QT)", "sensor",
        "An Analog Devices ADG728 I2C analog switch with eight independent switches connecting channels S1-S8 to a common D pin, on a STEMMA QT breakout.",
        ["I2C", "analog"],
        [["Supply", "2.7 V to 5.5 V single supply (product page)"],
         ["On resistance", "2.5 Ω, flatness 0.75 Ω (product page)"],
         ["Leakage", "100 pA (product page)"],
         ["Switches", "single 8-to-1 matrix switch (product page)"],
         ["I2C address", "0x4C default; 0x4D-0x4F with the A0 / A1 jumpers (guide)"]],
        ["The switches are bidirectional: D can be an input to 8 outputs or 8 inputs to one output (guide).",
         "It is a matrix of 8 independent switches, so you can close several channels to merge signals (guide).",
         "Signals cannot go below ground: no negative voltages on the S or D pins (guide).",
         "Analog switches are for signals, not power: a few mA at most (guide).",
         "Tie RST to GND to open all channels at once (guide)."],
        srcs("5899", "Adafruit ADG728 1-to-8 Analog Matrix Switch - Stemma QT",
             "2.7 V to 5.5 V, 2.5 ohm on resistance, 0.75 ohm flatness, 100 pA leakage, 8-to-1 matrix switch",
             "adafruit-adg728-1-to-8-analog-matrix-switch", "pinouts", "Adafruit ADG728 1-to-8 Analog Matrix Switch: pinouts",
             "default I2C address 0x4C, VIN, GND, SCL, SDA, S1-S8, D, A0 and A1 pins and jumpers, RST",
             "Adafruit-ADG728-1-to-8-Analog-Matrix-Switch-PCB", "Adafruit ADG728 1-to-8 Analog Matrix Switch.brd",
             "board outline, holes, both 8-pin headers (labels from Eagle net names), the ADG728 position"),
        {"VIN": ("power", "Power in, 2.7-5.5V (product page); same voltage as your microcontroller's logic, and at least the highest signal you switch (guide).", dict(accepts=[2.7, 5.5])),
         "GND": GND, "SCL": SCL35, "SDA": SDA35,
         "A0": ("sig_in", "Address bit 0: connect to VIN to add 1 to the base address 0x4C (guide).", {}),
         "A1": ("sig_in", "Address bit 1: connect to VIN to add 2 to the base address 0x4C (guide).", {}),
         "RST": ("sig_in", "Reset: tie it to GND to open all switch channels immediately (guide).", {}),
         "D": ("analog", "The common analog pin of the switch, bidirectional (guide).", {}),
         **{f"S{i}": ("analog", f"Switch channel {i}, bidirectional; no negative voltages (guide).", {}) for i in range(1, 9)}},
        [part("chip", "ADG728 (Eagle file X1, TSSOP-16)", "The ADG728 analog switch (Eagle file X1, 16-pin TSSOP).")],
        {"chip": "X1"}, SENSOR_WIRING,
        sensor_code("Find the ADG728 on the I2C bus"),
        "find_adg728", scan_sketch("ADG728 breakout.", "Expect 0x4C (0x4D-0x4F with address jumpers)."), note=NOTE_NETS)

    # ============================================================= 5. ADG729
    add_board(
        "adafruit-adg729", "Adafruit-ADG729-Dual-1-to-4-Analog-Matrix-Switch-PCB", "Adafruit ADG729 Dual 1-to-4 Analog Switch.brd",
        {"JP3": ["VIN", "GND", "SCL", "SDA", "A0", "A1", "DB", "DA"], "JP2": ["1A", "2A", "3A", "4A", "1B", "2B", "3B", "4B"]}, {},
        "ADG729 dual 1-to-4 analog matrix switch (Adafruit, STEMMA QT)", "sensor",
        "An Analog Devices ADG729 I2C analog switch: two sets of four channels (1A-4A to DA, 1B-4B to DB), on a STEMMA QT breakout.",
        ["I2C", "analog"],
        [["Supply", "2.7 V to 5.5 V single supply (product page)"],
         ["On resistance", "2.5 Ω, flatness 0.75 Ω (product page)"],
         ["Leakage", "100 pA (product page)"],
         ["Switches", "dual 4-to-1 matrix switch (product page)"],
         ["I2C address", "0x44 default; 0x45-0x47 with the A0 / A1 jumpers (guide)"]],
        ["DA connects to channels 1A-4A and DB connects to 1B-4B; all pins are bidirectional (guide).",
         "It is a matrix of independent switches, so you can close several channels to merge signals (guide).",
         "Signals cannot go below ground: no negative voltages on the switch or D pins (guide).",
         "Analog switches are for signals, not power: a few mA at most (guide)."],
        srcs("5932", "Adafruit ADG729 Dual 1-to-4 Analog Matrix Switch",
             "2.7 V to 5.5 V, 2.5 ohm on resistance, 0.75 ohm flatness, 100 pA leakage, dual 4-to-1 matrix switch",
             "adafruit-adg729-dual-1-to-4-analog-matrix-switch", "pinouts", "Adafruit ADG729 Dual 1-to-4 Analog Matrix Switch: pinouts",
             "default I2C address 0x44, VIN, GND, SCL, SDA, 1A-4A, 1B-4B, DA, DB, A0 and A1 pins and jumpers",
             "Adafruit-ADG729-Dual-1-to-4-Analog-Matrix-Switch-PCB", "Adafruit ADG729 Dual 1-to-4 Analog Switch.brd",
             "board outline, holes, both 8-pin headers (labels from Eagle net names), the ADG729 position"),
        {"VIN": ("power", "Power in, 2.7-5.5V (product page); same voltage as your microcontroller's logic, and at least the highest signal you switch (guide).", dict(accepts=[2.7, 5.5])),
         "GND": GND, "SCL": SCL35, "SDA": SDA35,
         "A0": ("sig_in", "Address bit 0: connect to VIN to add 1 to the base address 0x44 (guide).", {}),
         "A1": ("sig_in", "Address bit 1: connect to VIN to add 2 to the base address 0x44 (guide).", {}),
         "DA": ("analog", "Common analog pin for channels 1A-4A, bidirectional (guide).", {}),
         "DB": ("analog", "Common analog pin for channels 1B-4B, bidirectional (guide).", {}),
         **{f"{n}{s}": ("analog", f"Switch channel {n}{s}, bidirectional; no negative voltages (guide).", {}) for s in "AB" for n in range(1, 5)}},
        [part("chip", "ADG729 (Eagle file X2, TSSOP-16)", "The ADG729 dual analog switch (Eagle file X2, 16-pin TSSOP).")],
        {"chip": "X2"}, SENSOR_WIRING,
        sensor_code("Find the ADG729 on the I2C bus"),
        "find_adg729", scan_sketch("ADG729 breakout.", "Expect 0x44 (0x45-0x47 with address jumpers)."), note=NOTE_NETS)

    # ============================================================= 6. S-35710
    add_board(
        "adafruit-s35710", "Adafruit-S-35710-Breakout-PCB", "Adafruit S-35710 Breakout.brd",
        {"JP1": ["VIN", "GND", "SCL", "SDA", "OUT", "!RST"]}, {},
        "S-35710 low-power wake-up timer (Adafruit, STEMMA QT)", "sensor",
        "An ABLIC S-35710 watchdog and wake-up timer that can be set from 1 second up to 194 days with a 24-bit second counter, on a STEMMA QT breakout.",
        ["I2C"],
        [["Timer range", "1 second up to 194 days, 24-bit second counter (product page)"],
         ["I2C address", "0x32 (guide)"]],
        ["On an I2C write of the timer register the chip starts counting from 0 seconds and OUT goes high; when the count matches, OUT goes low (product page, guide).",
         "On power-up OUT is low, so it suits watchdog-style use rather than a low-power sleep manager (guide).",
         "The slide switch at the top picks the OUT polarity: NOR for the default open-drain (high while counting), INV for inverted (guide).",
         "Three jumper pads labeled Pullups on the back connect the 10K pullups to SDA and SCL; cut them to remove the pullups (guide).",
         "A red OUT LED is on when OUT is low (guide)."],
        srcs("5959", "Adafruit S-35710 Low-Power Wake Up Timer Breakout - STEMMA QT / Qwiic",
             "watchdog timer, 1 second up to 194 days, 24-bit second counter",
             "adafruit-s-35710-low-power-wake-up-timer-breakout", "pinouts", "Adafruit S-35710 Low-Power Wake Up Timer Breakout: pinouts",
             "default I2C address 0x32, VIN, GND, SCL, SDA, OUT, !RST, output inverter switch, pullup jumpers",
             "Adafruit-S-35710-Breakout-PCB", "Adafruit S-35710 Breakout.brd",
             "board outline, holes, the 6-pin header (labels from Eagle net names), the chip, crystal and switch positions"),
        {"VIN": ("power", "Power in; give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND, "SCL": SCL35, "SDA": SDA35,
         "OUT": ("sig_out", "Timer output, open drain: high while counting and low when the count matches (default NOR setting); the INV switch position inverts it (guide).", {}),
         "RST_N": ("sig_in", "Reset pin: pulling it low resets the timer (guide).", {})},
        [part("chip", "S-35710 timer (Eagle file IC1, MSOP-8)", "The S-35710 wake-up timer (Eagle file IC1, 8-pin MSOP)."),
         part("crystal", "32.768 kHz crystal (Eagle file Y1)", "The watch crystal (Eagle file Y1)."),
         part("switch", "OUT polarity switch (Eagle file SW1)", "The NOR/INV slide switch at the top of the board (guide).")],
        {"chip": "IC1", "crystal": "Y1", "switch": "SW1"}, SENSOR_WIRING,
        sensor_code("Find the S-35710 on the I2C bus"),
        "find_s35710", scan_sketch("S-35710 breakout.", "Expect 0x32."), note=NOTE_NETS)

    # ============================================================= 7. TSSP77038
    IR_SKETCH = """
// Count the pulses coming out of the TSSP77038 38KHz IR demodulator.
// The output is the demodulated signal, with no remote-control filtering, so expect extra pulses.
// Wiring: VIN -> 5V, GND -> GND, SIG -> D2.

const int PIN_SIG = 2;
volatile unsigned long edges = 0;

void onEdge() { edges++; }

void setup() {
  Serial.begin(9600);
  pinMode(PIN_SIG, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_SIG), onEdge, CHANGE);
}

void loop() {
  noInterrupts();
  unsigned long n = edges;
  edges = 0;
  interrupts();
  Serial.print("edges in the last second: ");
  Serial.println(n);
  delay(1000);
}
"""
    add_board(
        "adafruit-tssp77038", "Adafruit-TSSP77038-IR-Demodulator-Breakout-PCB", "Adafruit TSSP77038 IR Demodulator Breakout.brd",
        {"JP2": ["SIG", "VIN", "GND"]}, {},
        "TSSP77038 38 kHz IR demodulator (Adafruit, STEMMA JST PH)", "sensor",
        "A Vishay TSSP77038 38 kHz infrared demodulator for proximity and break-beam projects, with a 3-pin STEMMA JST PH port and a 3-pin header.",
        ["GPIO"],
        [["Carrier", "38KHz demodulation (product page)"],
         ["Board", "25.4mm x 17.8mm x 7.2mm (product page)"]],
        ["This board is for proximity sensing and break-beam projects. It can receive 38KHz IR remote control signals but there is no filter system, so expect a lot of spurious signals (guide).",
         "The red LED lights when an IR signal is read; its jumper on the back cuts it (guide).",
         "The JST PH port carries GND (black), V+ (red) and Sig (white) (guide). The breadboard header and the JST port are the same three nets."],
        srcs("5940", "Adafruit TSSP77038 38KHz Infrared IR Demodulator Breakout - STEMMA JST PH 2mm",
             "Vishay TSSP series, demodulated 38KHz output, proximity and break-beam use, board dimensions",
             "adafruit-tssp77038-38khz-infrared-ir-demodulator-breakout", "pinouts", "Adafruit TSSP77038 38KHz Infrared IR Demodulator Breakout: pinouts",
             "VIN/V+, GND, SIG output, STEMMA JST PH port wire colors, signal and power LEDs",
             "Adafruit-TSSP77038-IR-Demodulator-Breakout-PCB", "Adafruit TSSP77038 IR Demodulator Breakout.brd",
             "board outline, holes, the 3-pin header (labels from Eagle net names) and the demodulator position"),
        {"SIG": ("sig_out", "Output of the infrared demodulator: when a 38KHz signal is received, it comes out on this pin (guide).", {}),
         "VIN": ("power", "Power in (VIN/V+); give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND},
        [part("chip", "TSSP77038 demodulator (Eagle file X1)", "The TSSP77038 infrared demodulator (Eagle file X1).")],
        {"chip": "X1"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIG", to=f"{UNO}:D2")],
        dict(title="Count IR demodulator edges", fqbn="arduino:avr:uno", libraries=[]),
        "count_tssp77038", IR_SKETCH,
        note="Header pads are named from the Eagle net names (SIGNAL, VIN, GND). The breadboard header (JP2) is modelled; the other through-hole pad row is drawn but not listed.")

    # ============================================================= 8. Reflective photo interrupt
    PI_SKETCH = """
// Read the STEMMA reflective photo interrupt sensor (TCRT1000).
// The SIG pin is high when no IR light is reflected back, and drops toward 0V when something is in front of the sensor.
// Wiring: VIN -> 5V, GND -> GND, SIG -> D2.

const int PIN_SIG = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_SIG, INPUT);
}

void loop() {
  Serial.println(digitalRead(PIN_SIG) == LOW ? "object detected" : "nothing in front");
  delay(200);
}
"""
    add_board(
        "adafruit-reflective-photo-interrupt", "Adafruit-STEMMA-Reflective-Photo-Interrupt-Sensor-PCB",
        "Adafruit STEMMA Reflective Photo Interrupt Sensor.brd",
        {"JP2": ["SIG", "VIN", "GND"]}, {},
        "STEMMA reflective photo interrupt sensor, TCRT1000 (Adafruit)", "sensor",
        "A Vishay TCRT1000 reflective optical sensor (IR LED plus phototransistor) with a sensitivity potentiometer, a 3-pin STEMMA JST PH port and a 3-pin header.",
        ["GPIO"],
        [["Emitter current", "about 10mA with the potentiometer all the way down, about 100mA all the way up (guide)"],
         ["Board", "25.5mm x 17.5mm x 8.0mm (product page)"]],
        ["SIG is high when no IR light comes back and drops toward 0V when an object reflects light (guide).",
         "The potentiometer sets the IR emitter brightness: about 10mA lowers sensitivity, about 100mA raises it (guide).",
         "The red LED lights when an object is detected; its jumper on the back cuts it (guide).",
         "The JST PH port carries GND (black), VIN/V+ (red) and SIG (white) (guide). The breadboard header and the JST port are the same three nets."],
        srcs("5913", "Adafruit STEMMA Reflective Photo Interrupt Sensor - TCRT1000",
             "IR LED plus phototransistor reflective sensor, board dimensions",
             "adafruit-stemma-reflective-photo-interrupt-sensor", "pinouts", "Adafruit STEMMA Reflective Photo Interrupt Sensor: pinouts",
             "VIN, GND, SIG output (high with no reflection), sensitivity potentiometer 10mA to 100mA, signal and power LEDs, JST PH wire colors",
             "Adafruit-STEMMA-Reflective-Photo-Interrupt-Sensor-PCB", "Adafruit STEMMA Reflective Photo Interrupt Sensor.brd",
             "board outline, holes, the 3-pin header (labels from Eagle net names) and the TCRT1000 pads"),
        {"SIG": ("sig_out", "Output signal from the TCRT1000 stage: high when no IR light is detected, dropping toward 0V when reflected light arrives (guide).", {}),
         "VIN": ("power", "Power in; give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND},
        [],
        {},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIG", to=f"{UNO}:D2")],
        dict(title="Read the reflective sensor", fqbn="arduino:avr:uno", libraries=[]),
        "read_reflective", PI_SKETCH,
        note="Header pads are named from the Eagle net names (SIGNAL, VIN, GND). The TCRT1000 is a through-hole part, drawn as pads and not modelled as a body.")
