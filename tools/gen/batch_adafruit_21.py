"""Batch: Adafruit LM66200 dual ideal diodes, TPS61040 12V boost, UPDI Friend, MAX31856 thermocouple amplifier, STEMMA audio amp
(adafruit5 group, third run, round 15, batch 21).

Same method as batch_adafruit_6.py (whose helpers it imports): geometry from Adafruit's Eagle .brd files, pin labels from
the guides, silkscreen text and Eagle net names, pin texts from the adafruit.com product page and the learn.adafruit.com
guide named in each part's sources.

    python batch_adafruit_21.py <folder with <repo>/<file>.brd>
"""
from batch_adafruit_6 import add_board, srcs, part, GND, UNO, S, PRODUCT, GH, p_3vo
from batch_adafruit_17 import UPDI_SKETCH

NOTE_NETS = "Header pads are named from the guide and the Eagle net names where the silkscreen is drawn as shapes."

DIODE_SKETCH = """
// Read which supply the LM66200 chose: STATUS tells whether VIN1 or VIN2 is the selected supply.
// Wiring: VIN1 -> 5V, GND -> GND, ON -> D2 (low keeps the output enabled), STATUS -> D3.
// Pull ON high to disable the output completely.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  digitalWrite(2, LOW);        // output enabled
  pinMode(3, INPUT_PULLUP);
}

void loop() {
  Serial.print("STATUS pin: ");
  Serial.println(digitalRead(3) ? "high" : "low");
  delay(1000);
}
"""

BOOST_SKETCH = """
// Switch the TPS61040 12V boost on and off from a pin, once a second. Measure the 12V pin against G with a multimeter.
// Wiring: In -> 5V, G -> GND, En -> D2. Pulling En low disables the output.
// The board gives only about 40mA at 12V: do not use it for motors or solenoids.

const int PIN_EN = 2;

void setup() {
  pinMode(PIN_EN, OUTPUT);
}

void loop() {
  digitalWrite(PIN_EN, HIGH);
  delay(1000);
  digitalWrite(PIN_EN, LOW);
  delay(1000);
}
"""

TC_SKETCH = """
// Read the thermocouple through the MAX31856 over SPI, without a library: ask for the linearized temperature registers.
// Wiring: VIN -> 5V, GND -> GND, SCK -> D13, SDO -> D12, SDI -> D11, CS -> D10. The default thermocouple type is K.

#include <SPI.h>

const int PIN_CS = 10;

void writeReg(byte reg, byte val) {
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(reg | 0x80);
  SPI.transfer(val);
  digitalWrite(PIN_CS, HIGH);
}

void readRegs(byte reg, byte *buf, byte n) {
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(reg);
  for (byte i = 0; i < n; i++) buf[i] = SPI.transfer(0);
  digitalWrite(PIN_CS, HIGH);
}

void setup() {
  Serial.begin(9600);
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE1));
  writeReg(0x00, 0x80);          // CR0: automatic conversion on
}

void loop() {
  byte b[3];
  readRegs(0x0C, b, 3);          // LTCBH, LTCBM, LTCBL: linearized thermocouple temperature
  long raw = ((long)b[0] << 16) | ((long)b[1] << 8) | b[2];
  if (raw & 0x800000) raw |= 0xFF000000;      // sign extend 24 bits
  float t = (raw >> 5) * 0.0078125;           // 19 bits at 0.0078125 degrees C
  Serial.print("thermocouple: ");
  Serial.print(t);
  Serial.println(" C");
  delay(1000);
}
"""

AMP_SKETCH = """
// Play a 440 Hz beep through the STEMMA Audio Amp: the input takes a line level signal, a tone() square wave is enough.
// Wiring: VIN -> 5V, GND -> GND, SIGNAL -> D9. Connect a 4 to 8 ohm speaker to VO+ and VO- (never to another amplifier).

const int PIN_SIGNAL = 9;

void setup() {
}

void loop() {
  tone(PIN_SIGNAL, 440);
  delay(500);
  noTone(PIN_SIGNAL);
  delay(1000);
}
"""

if __name__ == "__main__":
    # ============================================================= 1. LM66200
    add_board(
        "adafruit-lm66200-dual-diodes", "Adafruit-LM66200-PCB", "Adafruit LM66200 Ideal Diode Breakout.brd",
        {"JP3": ["STATUS", "ON", "VOUT", "GND", "VIN2", "VIN1"]}, {},
        "LM66200 ideal dual diodes breakout (Adafruit)", "module",
        "A TI LM66200 dual ideal diode power mux on a 6-pin breakout: it joins two 2~5V supplies, passes the higher one to VOUT with back-voltage protection, and has an enable input and a status output.",
        ["power"],
        [["Input voltage range", "1.6 V to 5.5 V (product page)"],
         ["Maximum continuous current", "2.5 A (product page)"],
         ["On-resistance", "40 mΩ typical (product page)"],
         ["Quiescent current", "1.32 μA typical; standby 50 nA typical (product page)"],
         ["Enable pulldown", "1 Megaohm (product page)"],
         ["Board", "16.5mm x 10.0mm x 2.2mm (product page)"]],
        ["Connect the two 2~5V supplies to VIN1 and VIN2: the higher of the two appears on VOUT (product page).",
         "Disable the output completely by pulling the ON (enable) pin high; a 1 Megaohm pulldown keeps it enabled by default (product page).",
         "The STATUS pin shows whether VIN1 or VIN2 is the selected supply (product page).",
         "The chip blocks reverse current when VOUT is higher than an input, and has thermal shutdown (product page)."],
        [S("Adafruit product 5830: Adafruit LM66200 Ideal Dual Diodes Breakout", PRODUCT + "5830",
           "dual ideal diodes, input range, maximum current, on-resistance, ON and STATUS behaviour, board dimensions"),
         S("Adafruit Eagle file (Adafruit-LM66200-PCB, Adafruit LM66200 Ideal Diode Breakout.brd)", GH + "Adafruit-LM66200-PCB",
           "board outline, holes, the 6-pin header (labels from the Eagle net names and the product page) and the chip position")],
        {"STATUS": ("io", "Status output: shows whether VIN1 or VIN2 is the selected supply (product page).", {}),
         "ON": ("sig_in", "Enable input: pull high to disable the output; a 1 Megaohm pulldown keeps it enabled (product page).", {}),
         "VOUT": ("analog", "Output: the higher of VIN1 and VIN2, up to 2.5 A continuous (product page).", {}),
         "GND": GND,
         "VIN2": ("power", "Second supply input, 1.6 V to 5.5 V (product page).", dict(accepts=[1.6, 5.5])),
         "VIN1": ("power", "First supply input, 1.6 V to 5.5 V (product page).", dict(accepts=[1.6, 5.5]))},
        [part("chip", "LM66200 dual ideal diode (Eagle file X1)", "The TI LM66200 in an 8-pad SOT-583 package (Eagle file X1).")],
        {"chip": "X1"},
        [dict(pin="VIN1", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="ON", to=f"{UNO}:D2"),
         dict(pin="STATUS", to=f"{UNO}:D3")],
        dict(title="Read the supply status pin", fqbn="arduino:avr:uno", libraries=[]),
        "lm66200_status", DIODE_SKETCH,
        note=NOTE_NETS)

    # ============================================================= 2. TPS61040
    add_board(
        "adafruit-tps61040-12v-boost", "Adafruit-TPS61040-PCB", "Adafruit TPS61040 Boost Converter.brd",
        {"JP1": ["En", "In", "12V", "G"]}, {"12V": "V12"},
        "12V bias voltage boost converter, TPS61040 (Adafruit)", "module",
        "A TI TPS61040 boost converter board that makes a fixed 12V from a 2 to 6V input, for OLED bias, LED backlights or memory programming, with an enable pad.",
        ["power"],
        [["Input", "2 to 6V DC on IN and G (product page)"],
         ["Chip input range", "1.8 V to 6 V (product page)"],
         ["Output", "fixed 12V, about 40mA max (product page)"],
         ["Internal switch current", "400 mA; this is not the output current, which is 40mA to 80mA (product page)"],
         ["Switching frequency", "up to 1 MHz (product page)"],
         ["Board", "15.2mm x 10.0mm x 2.9mm (product page)"]],
        ["The board is not for high power loads like solenoids, motors or long analog LED strips: you get about 40mA at most (product page).",
         "The En pad can be pulled low to disable the output (product page).",
         "The silkscreen labels the pads En, In, 12V and G (Eagle file)."],
        [S("Adafruit product 5644: Adafruit 12V Bias Voltage Boost Converter - TPS61040", PRODUCT + "5644",
           "fixed 12V output, input range, 40mA output, features and board dimensions"),
         S("Adafruit Eagle file (Adafruit-TPS61040-PCB, Adafruit TPS61040 Boost Converter.brd)", GH + "Adafruit-TPS61040-PCB",
           "board outline, hole, the 4-pin header (silkscreen labels) and the chip, inductor and diode positions")],
        {"En": ("sig_in", "Enable pad: pull low to disable the 12V output (product page).", {}),
         "In": ("power", "Power in, 2 to 6V DC (product page).", dict(accepts=[2.0, 6.0])),
         "V12": ("power", "Fixed 12V output, about 40mA max (product page). Do not feed power into it.", dict(volts=12.0)),
         "G": GND},
        [part("chip", "TPS61040 boost converter (Eagle file U1)", "The TI TPS61040 in a SOT-23-5 (Eagle file U1)."),
         part("inductor", "Boost inductor (Eagle file L1)", "The boost inductor (Eagle file L1)."),
         part("diode", "Schottky diode (Eagle file D1)", "The MBR120 Schottky diode (Eagle file D1).")],
        {"chip": "U1", "inductor": "L1", "diode": "D1"},
        [dict(pin="In", to=f"{UNO}:5V"), dict(pin="G", to=f"{UNO}:GND_1"), dict(pin="En", to=f"{UNO}:D2")],
        dict(title="Switch the 12V output with En", fqbn="arduino:avr:uno", libraries=[]),
        "tps61040_enable", BOOST_SKETCH,
        note="Header pads are named from the silkscreen text in the Eagle file.")

    # ============================================================= 3. UPDI Friend
    add_board(
        "adafruit-updi-friend", "Adafruit-UPDI-Friend-PCB", "Adafruit UPDI Friend.brd",
        {"JP1": ["UPDI", "PWR", "GND"]}, {},
        "UPDI Friend USB serial UPDI programmer (Adafruit)", "module",
        "A CH340E USB serial UPDI programmer for ATtiny chips with a 3V or 5V power and logic select switch, a JST SH cable port, a 3-pin 0.1 inch header and power and serial activity LEDs.",
        ["UART", "USB"],
        [["Logic and power", "3V or 5V, picked with a switch; the 3V regulator can source up to 500mA (guide, product page)"],
         ["Serial chip", "CH340E USB serial converter (product page)"],
         ["Board", "26.4mm x 17.8mm x 4.9mm (product page)"]],
        ["A 1K resistor links RX and TX on the board so the single UPDI line works with the serial port (product page).",
         "UPDI is the logic output to the target's UPDI pin; its level follows the 3V / 5V switch (guide).",
         "PWR is an output from the USB-C port at 3V or 5V, not an input (guide).",
         "In the Arduino IDE use the megaTinyCore package and the 'Serial UPDI' programmer: 230Kbps works, 56Kbps is also good (product page).",
         "The JST SH cable: red is PWR, black is GND, white is UPDI (guide).",
         "The Eagle net for the UPDI pad is called RXD (Eagle file)."],
        srcs("5879", "Adafruit UPDI Friend - USB Serial UPDI Programmer",
             "CH340E, 3V or 5V select, 500mA regulator, board dimensions",
             "adafruit-updi-friend", "pinouts", "Adafruit UPDI Friend: pinouts",
             "PWR, GND, UPDI pins, voltage selector switch, LEDs",
             "Adafruit-UPDI-Friend-PCB", "Adafruit UPDI Friend.brd",
             "board outline, holes, the 3-pin header (labels from the guide and Eagle nets) and the USB-C, CH340E, regulator and switch positions"),
        {"UPDI": ("sig_out", "Logic output to the UPDI data pin of the board you are programming; the level is 3V or 5V per the switch (guide).", dict(drives_v="vcc")),
         "PWR": ("power", "Power output from the USB-C port at 3V or 5V per the switch. Do not feed power into it (guide).", dict(volts=5.0)),
         "GND": GND},
        [part("usb", "USB Type C connector (Eagle file X2)", "The USB Type C receptacle (Eagle file X2)."),
         part("serial", "CH340E USB serial chip (Eagle file U1)", "The CH340E USB serial converter (Eagle file U1)."),
         part("reg", "3.3V regulator (Eagle file U2)", "The AP2112K-3.3 regulator for 3V mode (Eagle file U2)."),
         part("switch", "3V / 5V select switch (Eagle file SW1)", "The slide switch that picks 3V or 5V power and logic (guide).")],
        {"usb": "X2", "serial": "U1", "reg": "U2", "switch": "SW1"}, None,
        dict(title="Send a test byte (USB serial board, no wiring)", fqbn="arduino:avr:uno", libraries=[]),
        "updi_friend_test_byte", UPDI_SKETCH.replace("High Voltage UPDI Friend", "UPDI Friend"),
        note=NOTE_NETS + " No Uno wiring: this board talks to a computer over USB.")

    # ============================================================= 4. MAX31856
    add_board(
        "adafruit-max31856", "Adafruit-MAX31856-PCB", "Adafruit MAX31856.brd",
        {"JP1": ["DRDY", "FLT", "CS", "SDI", "SDO", "SCK", "GND", "3Vo", "VIN"]}, {},
        "Universal thermocouple amplifier MAX31856 breakout (Adafruit)", "module",
        "A MAX31856 thermocouple amplifier for K, J, N, R, S, T, E and B type thermocouples, with a 3.3V regulator and level shifting, over 4-wire SPI.",
        ["SPI"],
        [["Thermocouple types", "K, J, N, R, S, T, E or B (product page)"],
         ["Range and resolution", "-210°C to +1800°C output in 0.0078125° resolution (product page)"],
         ["Power and logic", "3.3 to 5v power supply and logic level (product page)"],
         ["Interface", "4-wire SPI (product page)"],
         ["Board", "25.0mm x 22.0mm x 3.0mm (product page)"]],
        ["The board does not include a thermocouple (product page).",
         "The accuracy of most thermocouples is only about +-2°C to +-6°C or worse, much coarser than the resolution (product page).",
         "FLT is the fault output: it goes low on a fault when the threshold notification is used. DRDY goes low when a started reading is ready; the library does not use it (guide).",
         "To share one SPI bus between several boards, share SDI, SDO and SCK and give each its own CS (guide).",
         "All input pins are level shifted for 3-5V logic: use the logic level of VIN (guide)."],
        srcs("3263", "Adafruit Universal Thermocouple Amplifier MAX31856 Breakout",
             "thermocouple types, temperature range and resolution, power supply, board dimensions",
             "adafruit-max31856-thermocouple-amplifier", "pinouts", "Adafruit MAX31856 Thermocouple Amplifier: pinouts",
             "Vin, 3Vo, GND, SCK, SDO, SDI, CS, FLT, DRDY",
             "Adafruit-MAX31856-PCB", "Adafruit MAX31856.brd",
             "board outline, holes, the 9-pin header (silkscreen labels), the terminal block and the chip position"),
        {"DRDY": ("sig_out", "Data ready output: goes low when a started reading is available (guide).", dict(drives_v=3.3)),
         "FLT": ("sig_out", "Fault output: goes low on a fault when the threshold notification is used (guide).", dict(drives_v=3.3)),
         "CS": ("sig_in", "SPI chip select: drop low to start a transaction (guide).", {}),
         "SDI": ("sig_in", "Serial data in: data from the microcontroller to the MAX31856 (guide).", {}),
         "SDO": ("sig_out", "Serial data out: data from the MAX31856 to the microcontroller (guide).", dict(drives_v=3.3)),
         "SCK": ("sig_in", "SPI clock input (guide).", {}),
         "GND": GND,
         "3Vo": p_3vo(),
         "VIN": ("power", "Power in, 3-5VDC: give it the same power as your microcontroller's logic level (guide).", dict(accepts=[3.0, 5.0]))},
        [part("chip", "MAX31856 amplifier (Eagle file U2)", "The MAX31856 in a TSSOP-14 (Eagle file U2)."),
         part("regulator", "3.3V regulator (Eagle file U1)", "The MIC5225-3.3 regulator (Eagle file U1).")],
        {"chip": "U2", "regulator": "U1"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SCK", to=f"{UNO}:D13"),
         dict(pin="SDO", to=f"{UNO}:D12"), dict(pin="SDI", to=f"{UNO}:D11"), dict(pin="CS", to=f"{UNO}:D10")],
        dict(title="Read the thermocouple temperature", fqbn="arduino:avr:uno", libraries=[]),
        "max31856_read", TC_SKETCH,
        note="Header pad labels are the silkscreen text in the Eagle file. The terminal block for the thermocouple is drawn as pads.")

    # ============================================================= 5. STEMMA audio amp
    add_board(
        "adafruit-stemma-audio-amp", "Adafruit-STEMMA-Audio-Amp-PCB", "Adafruit STEMMA Audio Amp.brd",
        {"JP2": ["GND", "VIN", "SIGNAL", "VO+", "VO-"]}, {"VO+": "VOP", "VO-": "VON"},
        "STEMMA audio amp, mono 2.5W class D, PAM8302 (Adafruit)", "module",
        "A PAM8302 mono class D amplifier that delivers up to 2.5W into a 4-8 ohm speaker, with a volume trimmer, a STEMMA JST PH input and a terminal block for the speaker.",
        ["audio"],
        [["Output power", "up to 2.5 Watts into 4-8 ohm speakers (product page)"],
         ["Supply", "chip runs from 2.0V-5.5VDC; the guide says provide 3 V-5VDC (product page, guide)"],
         ["Default gain", "24dB, adjustable down with the volume trimmer (product page)"],
         ["Input", "through 1.0uF capacitors, so a DC offset is fine; line level about 1Vpp (product page, guide)"],
         ["Output", "bridge tied, 250KHz PWM square wave (product page)"]],
        ["The output is bridge tied: connect the speaker directly to VO+ and VO-, never to another amplifier or to ground (guide).",
         "This is a simplified version of the breadboard-friendly Adafruit Mono 2.5W Class D Audio Amplifier: the input is not differential, it is referenced to the power and signal ground wire (product page).",
         "The STEMMA JST PH port carries SIGNAL (white), VIN (red) and GND (black) (guide).",
         "The terminal block carries the same VO+ and VO- as the pads (guide)."],
        srcs("5647", "Adafruit STEMMA Audio Amp - Mono 2.5W Class D - PAM8302",
             "PAM8302 class D, 2.5W into 4-8 ohm, 24dB default gain, bridge tied output",
             "stemma-audio-amp", "pinouts", "Adafruit STEMMA Audio Amp: pinouts",
             "VIN 3V-5VDC, GND, SIGNAL, VO+, VO-, STEMMA connector, terminal block",
             "Adafruit-STEMMA-Audio-Amp-PCB", "Adafruit STEMMA Audio Amp.brd",
             "board outline, holes, the 5-pin header (labels from the guide and Eagle nets) and the amplifier, connector and terminal positions"),
        {"GND": GND,
         "VIN": ("power", "Power in, 3 V-5VDC (guide).", dict(accepts=[3.0, 5.0])),
         "SIGNAL": ("sig_in", "Audio input: a line level (about 1Vpp) signal, AC coupled so a DC offset is fine (guide).", {}),
         "VOP": ("analog", "Speaker output +: connect the power wire of a 4-8 ohm speaker (guide).", {}),
         "VON": ("analog", "Speaker output -: connect the ground wire of a 4-8 ohm speaker (guide). Not a ground: bridge tied.", {})},
        [part("chip", "PAM8302 amplifier (Eagle file U2)", "The PAM8302 class D amplifier in an MSOP-8 (Eagle file U2)."),
         part("jst", "JST PH 3-pin port (Eagle file X4)", "The STEMMA JST PH port with SIGNAL, VIN and GND (guide).")],
        {"chip": "U2", "jst": "X4"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIGNAL", to=f"{UNO}:D9")],
        dict(title="Play a 440 Hz beep", fqbn="arduino:avr:uno", libraries=[]),
        "stemma_amp_beep", AMP_SKETCH,
        note=NOTE_NETS + " The terminal block is drawn as pads.")
