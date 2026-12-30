"""Batch analog_1: analog ICs in DIP packages. Pin numbers come from the datasheet pin tables
(text extracted with PyMuPDF). Supply ranges and output ratings come from the same datasheets.
Package geometry: KiCad Package_DIP footprints, via the fam.dip helper."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts

TI = "https://www.ti.com/lit/ds/symlink/"
FQBN = "arduino:avr:uno"
DIP = {8: "Package_DIP.pretty/DIP-8_W7.62mm.kicad_mod", 16: "Package_DIP.pretty/DIP-16_W7.62mm.kicad_mod"}
G = lambda pid="GND", name="GND", t="Ground.", tags=(): pin(pid, name, "gnd", t, list(tags))


def dip(cid, name, summary, pins, label, vendor, inside, specs, gotchas, sources, code_title, sketch_name, sketch,
        interfaces=(), sub="", note="", wiring=None):
    n = len(pins)
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces),
                camera=[14, 26, 30] if n <= 16 else [18, 34, 36], specs=specs, pins=pins,
                parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                             "The body outline and marking text are derived from that footprint; the lead shape is approximate. "
                             f"Pin names and numbers follow the {vendor} datasheet pin table. " + note).strip(),
                sources=sources + [kicad(DIP[n], "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn=FQBN, libraries=[]))
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


# =====================================================================================
# LM4562 dual audio op amp (DIP-8)
# =====================================================================================
dip("lm4562", "LM4562 dual audio op amp",
    "Two low-noise, low-distortion audio op amps in one DIP-8. Built for preamps, active filters and line drivers, not for reading sensors on a microcontroller.",
    [pin("OUTA", "OUT A", "sig_out", "Output of amplifier A. The output swings to within 1 V of each supply with a 2 kohm load (datasheet).", ["pin 1"], drives_v="vcc"),
     pin("INAN", "IN A-", "sig_in", "Inverting input of amplifier A.", ["pin 2"]),
     pin("INAP", "IN A+", "sig_in", "Non-inverting input of amplifier A.", ["pin 3"]),
     pin("VNEG", "V-", "power", "Negative supply, -2.5 V to -17 V (datasheet). This part is meant for a split supply.", ["pin 4", "-2.5 to -17 V"], accepts=[-17.0, -2.5]),
     pin("INBP", "IN B+", "sig_in", "Non-inverting input of amplifier B.", ["pin 5"]),
     pin("INBN", "IN B-", "sig_in", "Inverting input of amplifier B.", ["pin 6"]),
     pin("OUTB", "OUT B", "sig_out", "Output of amplifier B.", ["pin 7"], drives_v="vcc"),
     pin("VPOS", "V+", "power", "Positive supply, +2.5 V to +17 V (datasheet). The total supply (V+ minus V-) is 5 V to 34 V.", ["pin 8", "+2.5 to +17 V"], accepts=[2.5, 17.0])],
    "LM4562", "TI", "Dual audio op amp: 2.7 nV/rtHz noise, 20 V/us slew rate, +/-2.5 V to +/-17 V supply.",
    [["Supply", "+/-2.5 V to +/-17 V (datasheet key specifications)"], ["Noise density", "2.7 nV/rtHz typical (datasheet)"],
     ["Slew rate", "20 V/us typical (datasheet)"], ["Output current", "+/-26 mA (datasheet)"], ["Package", "DIP-8"]],
    ["It needs a split supply (V+ and V-, both referenced to ground). On a single 5 V Arduino supply the output will not reach the bottom rail.",
     "The output can drive only 26 mA (datasheet). Do not short it to a supply rail.",
     "Unused amplifier: tie its + input to a fixed voltage and leave its output open."],
    [S("TI LM4562 datasheet (PDF)", TI + "lm4562.pdf",
       "pin table (DIP-8 top view), supply range, noise, slew rate, output current")],
    "Audio op amp, not wired", "lm4562_note", """
// LM4562 dual audio op amp: this part needs a split supply (+/-2.5 V to +/-17 V).
// It is not wired to the Uno in this model. This sketch only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LM4562: needs a split supply. Read the datasheet before wiring it.");
}

void loop() {
  delay(1000);
}
""", interfaces=("Analog",), sub="Dual audio op amp (LM4562)")

# =====================================================================================
# LF353 dual JFET-input op amp (DIP-8)
# =====================================================================================
dip("lf353", "LF353 dual JFET op amp",
    "Two JFET-input op amps in one DIP-8. The very high input impedance suits buffers and sensor front ends.",
    [pin("OUT1", "1OUT", "sig_out", "Output of amplifier 1.", ["pin 1"], drives_v="vcc"),
     pin("IN1N", "1IN-", "sig_in", "Inverting input of amplifier 1.", ["pin 2"]),
     pin("IN1P", "1IN+", "sig_in", "Non-inverting input of amplifier 1.", ["pin 3"]),
     pin("VNEG", "VCC-", "power", "Negative supply, -3.5 V to -18 V (datasheet). Split supply.", ["pin 4", "-3.5 to -18 V"], accepts=[-18.0, -3.5]),
     pin("IN2P", "2IN+", "sig_in", "Non-inverting input of amplifier 2.", ["pin 5"]),
     pin("IN2N", "2IN-", "sig_in", "Inverting input of amplifier 2.", ["pin 6"]),
     pin("OUT2", "2OUT", "sig_out", "Output of amplifier 2.", ["pin 7"], drives_v="vcc"),
     pin("VPOS", "VCC+", "power", "Positive supply, +3.5 V to +18 V (datasheet).", ["pin 8", "+3.5 to +18 V"], accepts=[3.5, 18.0])],
    "LF353", "TI", "Dual JFET-input op amp: high input impedance, low input bias current, 3.5 V to 18 V supplies.",
    [["Supply", "+3.5 V to +18 V and -3.5 V to -18 V (datasheet recommended operating conditions)"],
     ["Absolute maximum", "+/-18 V supplies (datasheet)"], ["Package", "DIP-8"]],
    ["Like most JFET op amps, the LF353 runs best from a split supply. Keep both rails within the recommended range.",
     "The absolute maximum supply is 18 V either way. Going above it can damage the part (datasheet).",
     "Unused amplifier: tie its + input to a fixed voltage and leave its output open."],
    [S("TI LF353 datasheet (PDF)", TI + "lf353.pdf",
       "pin table (DIP-8 top view), recommended and absolute supply ranges")],
    "Op amp, not wired", "lf353_note", """
// LF353 dual JFET op amp: this part needs a split supply (+/-3.5 V to +/-18 V).
// It is not wired to the Uno in this model. This sketch only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LF353: needs a split supply. Read the datasheet before wiring it.");
}

void loop() {
  delay(1000);
}
""", interfaces=("Analog",), sub="Dual JFET op amp (LF353)")

# =====================================================================================
# ULN2004A seven-channel Darlington array (DIP-16)
# =====================================================================================
dip("uln2004a", "ULN2004A Darlington array",
    "Seven Darlington transistors in one chip, each able to sink 500 mA. It lets a microcontroller pin switch a relay, a stepper coil or a lamp that needs more current than the pin can give.",
    [pin("IN1", "1B", "gpio", "Input for channel 1 (base). Logic-level input; a microcontroller pin drives it through the datasheet input circuit.", ["pin 1"]),
     pin("IN2", "2B", "gpio", "Input for channel 2.", ["pin 2"]),
     pin("IN3", "3B", "gpio", "Input for channel 3.", ["pin 3"]),
     pin("IN4", "4B", "gpio", "Input for channel 4.", ["pin 4"]),
     pin("IN5", "5B", "gpio", "Input for channel 5.", ["pin 5"]),
     pin("IN6", "6B", "gpio", "Input for channel 6.", ["pin 6"]),
     pin("IN7", "7B", "gpio", "Input for channel 7.", ["pin 7"]),
     pin("EMIT", "E", "gnd", "Common emitter, shared by all channels. Tie it to ground (datasheet).", ["pin 8"]),
     pin("COM", "COM", "io", "Common cathode of the clamp diodes. Connect it to the load supply when the outputs drive inductive loads (relay or motor coils), so the flyback diodes work.", ["pin 9", "flyback"]),
     pin("OUT7", "7C", "sig_out", "Collector output of channel 7. Sinks up to 500 mA when on (datasheet); outputs are rated 50 V.", ["pin 10", "500 mA", "50 V"]),
     pin("OUT6", "6C", "sig_out", "Collector output of channel 6.", ["pin 11"]),
     pin("OUT5", "5C", "sig_out", "Collector output of channel 5.", ["pin 12"]),
     pin("OUT4", "4C", "sig_out", "Collector output of channel 4.", ["pin 13"]),
     pin("OUT3", "3C", "sig_out", "Collector output of channel 3.", ["pin 14"]),
     pin("OUT2", "2C", "sig_out", "Collector output of channel 2.", ["pin 15"]),
     pin("OUT1", "1C", "sig_out", "Collector output of channel 1.", ["pin 16"])],
    "ULN2004A", "TI", "Seven-channel Darlington driver with clamp diodes, for relays, stepper coils and lamps. Each output sinks 500 mA.",
    [["Output current", "500 mA per channel, single output (datasheet features)"], ["Output voltage", "50 V (datasheet features)"],
     ["Input", "logic-compatible Darlington base inputs (datasheet)"], ["Package", "DIP-16"]],
    ["The outputs are open collectors: they can only pull a load to ground. The load goes between a supply and the output pin.",
     "Connect COM to the load supply when the load is a relay or motor coil. Without it the flyback diodes cannot clamp the spike.",
     "Several channels on at once share the package heat. Check the current against the datasheet thermal limits."],
    [S("TI ULN2002A/ULN2003A/ULN2004A datasheet (PDF)", TI + "uln2004a.pdf",
       "pin table (DIP-16 top view: channels 1B-7B, 1C-7C, COM, E), 500 mA per output, 50 V outputs")],
    "Switch a relay with ULN2004A", "uln2004a_switch", """
// Drive channel 1 of a ULN2004A from Uno pin D2.
// Output 1C (pin 16) pulls the load to ground: put the load between its supply and pin 16.
const int CH1_IN = 2;

void setup() {
  pinMode(CH1_IN, OUTPUT);
  digitalWrite(CH1_IN, LOW);
}

void loop() {
  digitalWrite(CH1_IN, HIGH);   // channel on: output 1C pulls its load low
  delay(1000);
  digitalWrite(CH1_IN, LOW);    // channel off
  delay(1000);
}
""", interfaces=("Digital",), sub="Seven-channel Darlington array (ULN2004A)")

# =====================================================================================
# PCF8591 8-bit ADC/DAC with I2C (DIP-16)
# =====================================================================================
dip("pcf8591", "PCF8591 ADC and DAC (I2C)",
    "Four 8-bit analog inputs, one 8-bit analog output and an I2C interface in one chip. Reads a few sensors and sets one voltage over two wires.",
    [pin("AIN0", "AIN0", "analog", "Analog input 0 (A/D converter).", ["pin 1"]),
     pin("AIN1", "AIN1", "analog", "Analog input 1.", ["pin 2"]),
     pin("AIN2", "AIN2", "analog", "Analog input 2.", ["pin 3"]),
     pin("AIN3", "AIN3", "analog", "Analog input 3.", ["pin 4"]),
     pin("A0", "A0", "input", "Hardware address bit 0. Tie to GND or VDD to set the I2C address (datasheet).", ["pin 5"]),
     pin("A1", "A1", "input", "Hardware address bit 1.", ["pin 6"]),
     pin("A2", "A2", "input", "Hardware address bit 2.", ["pin 7"]),
     pin("VSS", "VSS", "gnd", "Ground supply.", ["pin 8"]),
     pin("SDA", "SDA", "io", "I2C serial data. Needs a pull-up resistor to VDD on the bus.", ["pin 9"]),
     pin("SCL", "SCL", "io", "I2C serial clock. Needs a pull-up resistor to VDD.", ["pin 10"]),
     pin("OSC", "OSC", "analog", "Oscillator input/output for the conversion clock (datasheet).", ["pin 11"]),
     pin("EXT", "EXT", "strap", "Selects the internal or external oscillator (datasheet).", ["pin 12"]),
     pin("AGND", "AGND", "gnd", "Analog ground supply.", ["pin 13"]),
     pin("VREF", "VREF", "analog", "Voltage reference input. Sets the full-scale input range (datasheet).", ["pin 14"]),
     pin("AOUT", "AOUT", "analog", "Analog output (D/A converter).", ["pin 15"]),
     pin("VDD", "VDD", "power", "Supply voltage, 2.5 V to 6.0 V (datasheet features).", ["pin 16", "2.5-6.0 V"], accepts=[2.5, 6.0])],
    "PCF8591", "NXP", "Four 8-bit analog inputs, one 8-bit analog output, and an I2C interface. Single supply, 2.5 V to 6.0 V.",
    [["Supply", "2.5 V to 6.0 V (NXP datasheet features)"], ["Interface", "I2C-bus, 3 hardware address pins"],
     ["Inputs", "4 analog inputs, 8-bit"], ["Output", "1 analog output, 8-bit"], ["Package", "DIP-16"]],
    ["NXP lists the PCF8591 as no longer manufactured. Check stock before you design it in.",
     "The I2C address depends on A0 to A2. Two PCF8591s with the same address pins will clash on the bus.",
     "The analog output (AOUT) needs an external load or buffer to drive a voltage; check the datasheet output limits before loading it."],
    [S("NXP PCF8591 datasheet Rev. 7 (PDF, copy hosted by York University)",
       "https://www-users.york.ac.uk/~mjf5/shed_cam/Docs/PCF8591.pdf",
       "pin table (table 4, pin 1 to 16), supply range 2.5 V to 6.0 V, I2C address pins")],
    "Read ADC and set DAC", "pcf8591_read", """
// PCF8591 on the Uno I2C bus. Control byte bit 6 enables the analog output, bits 1..0 pick the input channel.
// The default address with A0..A2 tied to GND is 0x48.
#include <Wire.h>

const uint8_t PCF_ADDR = 0x48;

uint8_t readChannel(uint8_t ch) {
  Wire.beginTransmission(PCF_ADDR);
  Wire.write(ch & 0x03);          // control byte: analog input channel
  Wire.endTransmission();
  Wire.requestFrom(PCF_ADDR, (uint8_t)2);
  Wire.read();                    // first byte is the previous conversion; discard it
  return Wire.read();             // second byte is the new conversion, 0..255
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  uint8_t v = readChannel(0);
  Serial.print("AIN0 = ");
  Serial.println(v);
  delay(500);
}
""", interfaces=("I2C", "Analog"), sub="8-bit ADC/DAC (PCF8591)",
    wiring=[{"pin": "VDD", "to": "arduino-uno-r3:5V"},
            {"pin": "VSS", "to": "arduino-uno-r3:GND_1"},
            {"pin": "AGND", "to": "arduino-uno-r3:GND_1"},
            {"pin": "SDA", "to": "arduino-uno-r3:SDA"},
            {"pin": "SCL", "to": "arduino-uno-r3:SCL"}])
