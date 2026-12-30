"""Batch analog_6: MCP4151, MCP4231, MCP4017, MCP4725, LMV321, LMV358, LMV324, OPA340, OPA2340, OPA344.
Helpers come from batch_analog_5.py. Pin numbers: Microchip package drawings (rendered and read) and TI pin function
tables (PDF text extracted with PyMuPDF); sources are named in each part."""
from batch_analog_5 import *  # noqa: F401,F403
from batch_analog_5 import P, ic, W, MCP, note_sketch, TI, S

POT_SPI_NOTE = ("The wiper register is volatile: after power-up the wiper sits at mid-scale and your setting is lost.",)


def pot_sketch(bits8):
    top = "256" if bits8 else "128"
    cmdnote = ("Value 0..256 needs 9 bits: bit 8 goes in the low bit of the first byte." if bits8 else "Value 0..128 fits in the second byte.")
    first = "(v >> 8) & 0x01" if bits8 else "0x00"
    step = 32 if bits8 else 16
    return f"""
// {'MCP4151 8-bit' if bits8 else 'MCP4131 7-bit'} digital pot on the Uno hardware SPI bus.
// Command byte 1 = address (0 = wiper 0) in the high nibble, write command (00) in bits 3..2, data bit 8 in bit 0.
// {cmdnote}
#include <SPI.h>

const int CS_PIN = 10;

void setWiper(int v) {{
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer({first});
  SPI.transfer(v & 0xFF);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
}}

void setup() {{
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}}

void loop() {{
  for (int v = 0; v <= {top}; v += {step}) {{
    setWiper(v);
    Serial.print("wiper = ");
    Serial.println(v);
    delay(500);
  }}
}}
"""


def batch6():
    # ---------------------------------------------------------------- MCP4151
    ic("mcp4151", "MCP4151 8-bit SPI digital potentiometer", "DIP-8",
       [P(1, "CS", "CS", "sig_in", "Chip select, active low. Pull it low for the duration of each command."),
        P(2, "SCK", "SCK", "sig_in", "SPI clock (modes 0,0 and 1,1, up to 10 MHz)."),
        P(3, "SDISDO", "SDI/SDO", "io", "Serial data in and out on one pin (the MCP41X1 multiplexes them).", drives_v="vcc"),
        P(4, "VSS", "VSS", "gnd", "Ground."),
        P(5, "P0A", "P0A", "analog", "Terminal A of the potentiometer."),
        P(6, "P0W", "P0W", "analog", "Wiper. Its position is set by the 8-bit wiper register (0..256)."),
        P(7, "P0B", "P0B", "analog", "Terminal B of the potentiometer."),
        P(8, "VDD", "VDD", "power", "Supply, 2.7 V to 5.5 V specified; operation down to 1.8 V (datasheet features).", ["2.7-5.5 V"], accepts=[2.7, 5.5])],
       "MCP4151", "Microchip",
       "A digital potentiometer with 256 resistors (257 steps) controlled over SPI. It is the 8-bit version of the MCP4131.",
       [["Supply", "2.7 V to 5.5 V specified, 1.8 V to 5.5 V operation (datasheet features)"], ["Steps", "257 (8-bit, 256 resistors)"], ["Wiper resistance", "75 ohm typical (datasheet features)"], ["Interface", "SPI modes 0,0 and 1,1, up to 10 MHz"]],
       ["The wiper register is volatile: it resets to mid-scale at power-up.",
        "The value runs 0 to 256 (257 steps), so a write needs 9 data bits: the top bit goes in the first command byte.",
        "The suffix of the part number sets the resistance: -502 5k, -103 10k, -503 50k, -104 100k."],
       [MCP("22060b.pdf", "Microchip MCP413X/415X/423X/425X datasheet DS22060B (PDF)",
            "Package Types drawing on page 1 (MCP41X1 single potentiometer PDIP/SOIC/MSOP: 1 CS, 2 SCK, 3 SDI/SDO, 4 VSS, 5 P0A, 6 P0W, 7 P0B, 8 VDD), features list for 8-bit resolution")],
       "Set the wiper over SPI", "mcp4151_wiper", pot_sketch(True),
       "Resistor ladder with a wiper switch network and an SPI register (Microchip datasheet).", interfaces=("SPI", "Analog"),
       wiring=[W("VDD", "5V"), W("VSS", "GND_1"), W("CS", "D10"), W("SCK", "D13"), W("SDISDO", "D11")], logic_v=5.0, sub="8-bit SPI digital pot (MCP4151)")

    # ---------------------------------------------------------------- MCP4231
    ic("mcp4231", "MCP4231 dual 7-bit SPI digital potentiometer", "DIP-14",
       [P(1, "CS", "CS", "sig_in", "Chip select, active low."),
        P(2, "SCK", "SCK", "sig_in", "SPI clock (modes 0,0 and 1,1, up to 10 MHz)."),
        P(3, "SDI", "SDI", "sig_in", "SPI data in."),
        P(4, "VSS", "VSS", "gnd", "Ground."),
        P(5, "P1B", "P1B", "analog", "Terminal B of potentiometer 1."),
        P(6, "P1W", "P1W", "analog", "Wiper of potentiometer 1."),
        P(7, "P1A", "P1A", "analog", "Terminal A of potentiometer 1."),
        P(8, "P0A", "P0A", "analog", "Terminal A of potentiometer 0."),
        P(9, "P0W", "P0W", "analog", "Wiper of potentiometer 0."),
        P(10, "P0B", "P0B", "analog", "Terminal B of potentiometer 0."),
        P(11, "WP", "WP", "sig_in", "Write protect input (datasheet package drawing, MCP42X1)."),
        P(12, "SHDN", "SHDN", "sig_in", "Shutdown input, active low. It disconnects the resistor network terminals when pulled low (datasheet features)."),
        P(13, "SDO", "SDO", "sig_out", "SPI data out.", drives_v="vcc"),
        P(14, "VDD", "VDD", "power", "Supply, 2.7 V to 5.5 V specified; operation down to 1.8 V (datasheet features).", ["2.7-5.5 V"], accepts=[2.7, 5.5])],
       "MCP4231", "Microchip",
       "Two 7-bit digital potentiometers in one chip, controlled over SPI. Each has its own wiper, and a shutdown pin disconnects both resistor networks.",
       [["Supply", "2.7 V to 5.5 V specified, 1.8 V to 5.5 V operation (datasheet features)"], ["Steps", "129 per pot (7-bit)"], ["Wiper resistance", "75 ohm typical (datasheet features)"], ["Interface", "SPI modes 0,0 and 1,1, up to 10 MHz"]],
       ["Pins WP and SHDN are inputs with internal weak pull-ups, but tie them on purpose: SHDN low opens both resistor networks.",
        "Wiper 0 is address 0x00 and wiper 1 is address 0x10 (high nibble of the command byte).",
        "Unlike the single MCP4131, SDI and SDO are separate pins on the dual (pins 3 and 13)."],
       [MCP("22060b.pdf", "Microchip MCP413X/415X/423X/425X datasheet DS22060B (PDF)",
            "Package Types drawing on page 1 (MCP42X1 dual potentiometers PDIP/SOIC/TSSOP 14-pin: 1 CS, 2 SCK, 3 SDI, 4 VSS, 5 P1B, 6 P1W, 7 P1A, 8 P0A, 9 P0W, 10 P0B, 11 WP, 12 SHDN, 13 SDO, 14 VDD)")],
       "Set both wipers over SPI", "mcp4231_wipers", """
// MCP4231 dual 7-bit digital pot on the Uno hardware SPI bus.
// Command byte 1 = address (0x00 wiper 0, 0x10 wiper 1), write command (00); byte 2 = value 0..128.
#include <SPI.h>

const int CS_PIN = 10;

void setWiper(uint8_t pot, uint8_t value) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(pot << 4);
  SPI.transfer(value);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  for (int v = 0; v <= 128; v += 16) {
    setWiper(0, v);
    setWiper(1, 128 - v);
    Serial.print("pot0 = "); Serial.print(v);
    Serial.print("  pot1 = "); Serial.println(128 - v);
    delay(500);
  }
}
""", "Two resistor ladders with wiper switches and an SPI register (Microchip datasheet).", interfaces=("SPI", "Analog"),
       wiring=[W("VDD", "5V"), W("VSS", "GND_1"), W("CS", "D10"), W("SCK", "D13"), W("SDI", "D11"), W("SDO", "D12"),
               W("WP", "5V", True), W("SHDN", "5V", True)], logic_v=5.0, sub="Dual 7-bit SPI digital pot (MCP4231)")

    # ---------------------------------------------------------------- MCP4017
    ic("mcp4017", "MCP4017 7-bit I2C digital rheostat (SC-70-6)", "SC-70-6",
       [P(1, "VDD", "VDD", "power", "Supply, 2.7 V to 5.5 V specified; operation down to 1.8 V (datasheet features and device table).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(2, "VSS", "VSS", "gnd", "Ground."),
        P(3, "SCL", "SCL", "io", "I2C clock. Needs a pull-up resistor on the bus."),
        P(4, "SDA", "SDA", "io", "I2C data. Needs a pull-up resistor on the bus."),
        P(5, "B", "B", "analog", "Terminal B of the rheostat (resistor end)."),
        P(6, "W", "W", "analog", "Wiper. The rheostat resistance is measured between W and B.")],
       "MCP4017", "Microchip",
       "A tiny 7-bit digital rheostat (variable resistor) controlled over I2C. It has no address pins: one chip per bus unless you use a multiplexer.",
       [["Supply", "2.7 V to 5.5 V specified, 1.8 V to 5.5 V operation (datasheet features)"], ["Steps", "128 (7-bit, 127 resistors)"], ["Resistance options", "5, 10, 50 or 100 kohm (datasheet device table)"], ["Wiper resistance", "75 ohm typical (datasheet device table)"]],
       ["The MCP4017 is a rheostat: only W and B are brought out. The MCP4018 is the potentiometer version with A, W and B.",
        "There are no hardware address pins (datasheet section 5.2.9), so two MCP4017 on one I2C bus collide.",
        "The wiper register is RAM: it returns to mid-scale at power-up."],
       [MCP("22147a.pdf", "Microchip MCP4017/18/19 datasheet DS22147A (PDF)",
            "Package Types drawing on page 1 (MCP4017 SC70-6: 1 VDD, 2 VSS, 3 SCL, 4 SDA, 5 B, 6 W) and device features table")],
       "Scan for the I2C chip", "mcp4017_scan", """
// MCP4017 on the Uno I2C bus: scans the bus and prints every address that answers.
// The MCP4017 has a fixed 7-bit address (datasheet section 5.2.9), so the scan finds exactly one.
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("device at 0x");
      Serial.println(a, HEX);
    }
  }
  delay(2000);
}
""", "Resistor ladder with a wiper switch network and an I2C register (Microchip datasheet).", interfaces=("I2C", "Analog"),
       wiring=[W("VDD", "5V"), W("VSS", "GND_1"), W("SDA", "SDA"), W("SCL", "SCL")], logic_v=5.0, sub="I2C rheostat (MCP4017)",
       note="Pin order is from the Package Types drawing (rendered and read).")

    # ---------------------------------------------------------------- MCP4725
    ic("mcp4725", "MCP4725 12-bit I2C DAC (SOT-23-6 chip)", "SOT-23-6",
       [P(1, "VOUT", "VOUT", "sig_out", "Analog output, 0 V up to VDD (rail-to-rail). VDD is the reference.", drives_v="vcc"),
        P(2, "VSS", "VSS", "gnd", "Ground."),
        P(3, "VDD", "VDD", "power", "Supply, 2.7 V to 5.5 V (datasheet features). It is also the DAC reference.", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(4, "SDA", "SDA", "io", "I2C data. Needs a pull-up resistor on the bus."),
        P(5, "SCL", "SCL", "io", "I2C clock. Needs a pull-up resistor on the bus."),
        P(6, "A0", "A0", "sig_in", "Address bit 0. Connect to VDD or VSS to choose between two addresses (datasheet block diagram and section 6).")],
       "MCP4725", "Microchip",
       "A 12-bit voltage-output DAC with an EEPROM that remembers the output code across power cycles. The bare chip is a 6-pin SOT-23; the popular breakout boards carry this chip.",
       [["Supply", "2.7 V to 5.5 V (datasheet features)"], ["Resolution", "12 bit"], ["Settling time", "6 us typical (datasheet features)"], ["Interface", "I2C: 100 kbps, 400 kbps, 3.4 Mbps (datasheet features)"]],
       ["The reference is VDD, so the output range is 0 V to the supply voltage. A noisy supply means a noisy output.",
        "The address is 1100 plus A2 A1 A0: A2 and A1 are set at the factory (parts are sold as MCP4725A0, A1, A2), and only A0 is on a pin.",
        "Writing to the EEPROM takes about 50 ms and wears it out: use the fast-mode register write in loops, not the EEPROM write."],
       [MCP("22039d.pdf", "Microchip MCP4725 datasheet DS22039D (PDF)",
            "Package Type drawing on page 1 (SOT-23-6: 1 VOUT, 2 VSS, 3 VDD, 4 SDA, 5 SCL, 6 A0), features list, I2C address section 6")],
       "Output a ramp", "mcp4725_ramp", """
// MCP4725 12-bit DAC on the Uno I2C bus. Writes a rising ramp with the "fast mode" command
// (two bytes: 0 0 PD1 PD0 D11..D8, then D7..D0). A0 is tied to GND, so the address is 0x60 for an A0 part.
#include <Wire.h>

const uint8_t ADDR = 0x60;

void writeDac(uint16_t value) {
  Wire.beginTransmission(ADDR);
  Wire.write((value >> 8) & 0x0F);
  Wire.write(value & 0xFF);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  for (uint16_t v = 0; v < 4096; v += 256) {
    writeDac(v);
    Serial.print("code = ");
    Serial.println(v);
    delay(200);
  }
}
""", "12-bit DAC with an output buffer amplifier and an EEPROM (Microchip datasheet).", interfaces=("I2C", "Analog"),
       wiring=[W("VDD", "5V"), W("VSS", "GND_1"), W("SDA", "SDA"), W("SCL", "SCL"), W("A0", "GND_2", True)], logic_v=5.0,
       sub="12-bit I2C DAC (MCP4725)")

    # ---------------------------------------------------------------- LMV321
    lmv_src = lambda anchor: [S("TI LMV321/LMV358/LMV324 datasheet SLOS263Y (PDF)", TI + "lmv321.pdf", anchor)]
    ic("lmv321", "LMV321 low-voltage rail-to-rail op amp (SOT-23-5)", "SOT-23-5",
       [P(1, "INP", "IN+", "sig_in", "Non-inverting input."),
        P(2, "GND", "GND", "gnd", "Negative supply. Ground for a single supply."),
        P(3, "INN", "IN-", "sig_in", "Inverting input."),
        P(4, "OUT", "OUT", "sig_out", "Output. Rail-to-rail swing.", drives_v="vcc"),
        P(5, "VCC", "VCC+", "power", "Positive supply, 2.7 V to 5.5 V (datasheet 6.3).", ["2.7-5.5 V"], accepts=[2.7, 5.5])],
       "LMV321", "TI",
       "A single low-voltage op amp with rail-to-rail output. It works from 2.7 V to 5.5 V and is a low-voltage cousin of the LM358.",
       [["Supply", "2.7 V to 5.5 V (datasheet table 6.3)"], ["Supply current", "130 uA typical for the LMV321 (datasheet features)"], ["Output", "Rail-to-rail swing (datasheet features)"]],
       ["The positive supply is 5.5 V at most. Do not connect it to a 9 V or 12 V rail like an LM358.",
        "In the SOT-23-5 the pin order is IN+, GND, IN-, OUT, VCC+: the inputs are pins 1 and 3, and the ground is pin 2.",
        "The input common-mode range does not reach the positive rail: keep the inputs well below VCC+ for linear work."],
       lmv_src("Table 5-2 pin functions: LMV321 (DBV/DCK 5-pin: 1 IN+, 2 GND, 3 IN-, 4 OUT, 5 VCC+), table 6.3 supply 2.7 V to 5.5 V"),
       "Op amp, not wired", "lmv321_note", note_sketch("LMV321 op amp", "LMV321: supply 2.7 V to 5.5 V only."),
       "Single CMOS-style op amp with a rail-to-rail output stage (TI datasheet).")

    # ---------------------------------------------------------------- LMV358
    ic("lmv358", "LMV358 dual low-voltage rail-to-rail op amp (SOIC-8)", "SOIC-8",
       [P(1, "OUT1", "1OUT", "sig_out", "Output of amplifier 1.", drives_v="vcc"),
        P(2, "IN1N", "1IN-", "sig_in", "Inverting input of amplifier 1."),
        P(3, "IN1P", "1IN+", "sig_in", "Non-inverting input of amplifier 1."),
        P(4, "GND", "GND", "gnd", "Negative supply. Ground for a single supply."),
        P(5, "IN2P", "2IN+", "sig_in", "Non-inverting input of amplifier 2."),
        P(6, "IN2N", "2IN-", "sig_in", "Inverting input of amplifier 2."),
        P(7, "OUT2", "2OUT", "sig_out", "Output of amplifier 2.", drives_v="vcc"),
        P(8, "VCC", "VCC+", "power", "Positive supply, 2.7 V to 5.5 V (datasheet 6.3).", ["2.7-5.5 V"], accepts=[2.7, 5.5])],
       "LMV358", "TI",
       "Two low-voltage op amps with rail-to-rail output in one SOIC-8. Same pin order as an LM358, but for 2.7 V to 5.5 V only.",
       [["Supply", "2.7 V to 5.5 V (datasheet table 6.3)"], ["Supply current", "210 uA typical for the LMV358 (datasheet features)"], ["Output", "Rail-to-rail swing (datasheet features)"]],
       ["The pin order matches an LM358, so it drops into the same footprint, but VCC+ must stay at or below 5.5 V.",
        "The two amplifiers share one supply. Tie the inputs of an unused amplifier to a mid-supply level.",
        "This SOIC-8 is small: the pin 1 dot is at the top left, and the pins count counter-clockwise."],
       lmv_src("Table 5-1 pin functions: LMV358 (D/DGK/PW 8-pin: 1 OUT, 2 1IN-, 3 1IN+, 4 GND, 5 2IN+, 6 2IN-, 7 2OUT, 8 VCC+), table 6.3 supply 2.7 V to 5.5 V"),
       "Op amp, not wired", "lmv358_note", note_sketch("LMV358 dual op amp", "LMV358: supply 2.7 V to 5.5 V only."),
       "Two CMOS-style op amps with rail-to-rail output stages (TI datasheet).")

    # ---------------------------------------------------------------- LMV324
    ic("lmv324", "LMV324 quad low-voltage rail-to-rail op amp (SOIC-14)", "SOIC-14",
       [P(1, "OUT1", "1OUT", "sig_out", "Output of amplifier 1.", drives_v="vcc"),
        P(2, "IN1N", "1IN-", "sig_in", "Inverting input of amplifier 1."),
        P(3, "IN1P", "1IN+", "sig_in", "Non-inverting input of amplifier 1."),
        P(4, "VCC", "VCC+", "power", "Positive supply, 2.7 V to 5.5 V (datasheet 6.3).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(5, "IN2P", "2IN+", "sig_in", "Non-inverting input of amplifier 2."),
        P(6, "IN2N", "2IN-", "sig_in", "Inverting input of amplifier 2."),
        P(7, "OUT2", "2OUT", "sig_out", "Output of amplifier 2.", drives_v="vcc"),
        P(8, "OUT3", "3OUT", "sig_out", "Output of amplifier 3.", drives_v="vcc"),
        P(9, "IN3N", "3IN-", "sig_in", "Inverting input of amplifier 3."),
        P(10, "IN3P", "3IN+", "sig_in", "Non-inverting input of amplifier 3."),
        P(11, "GND", "GND", "gnd", "Negative supply. Ground for a single supply."),
        P(12, "IN4P", "4IN+", "sig_in", "Non-inverting input of amplifier 4."),
        P(13, "IN4N", "4IN-", "sig_in", "Inverting input of amplifier 4."),
        P(14, "OUT4", "4OUT", "sig_out", "Output of amplifier 4.", drives_v="vcc")],
       "LMV324", "TI",
       "Four low-voltage op amps with rail-to-rail output in one SOIC-14. Same pin order as an LM324, but for 2.7 V to 5.5 V only.",
       [["Supply", "2.7 V to 5.5 V (datasheet table 6.3)"], ["Supply current", "410 uA typical for the LMV324 (datasheet features)"], ["Output", "Rail-to-rail swing (datasheet features)"]],
       ["VCC+ is pin 4 and GND is pin 11, the same as an LM324, but the LMV324 maximum supply is 5.5 V.",
        "Park unused amplifiers as followers with the input at mid-supply.",
        "The LMV324S variant in the same datasheet has shutdown pins on a different pinout. This model is the plain LMV324."],
       lmv_src("Table 5-3 pin functions: LMV324 (D/PW 14-pin: 1 1OUT, 2 1IN-, 3 1IN+, 4 VCC+, 5 2IN+, 6 2IN-, 7 2OUT, 8 3OUT, 9 3IN-, 10 3IN+, 11 GND, 12 4IN+, 13 4IN-, 14 4OUT), table 6.3 supply"),
       "Op amp, not wired", "lmv324_note", note_sketch("LMV324 quad op amp", "LMV324: supply 2.7 V to 5.5 V only."),
       "Four CMOS-style op amps with rail-to-rail output stages (TI datasheet).")

    # ---------------------------------------------------------------- OPA340
    opa340_src = lambda anchor: [S("TI OPA340/OPA2340/OPA4340 datasheet SBOS073C (PDF)", TI + "opa340.pdf", anchor)]
    ic("opa340", "OPA340 5.5 MHz rail-to-rail CMOS op amp", "DIP-8",
       [P(1, "NC1", "NC", "nc", "No internal connection; can be left floating (datasheet pin functions)."),
        P(2, "INN", "-IN", "sig_in", "Inverting input."),
        P(3, "INP", "+IN", "sig_in", "Non-inverting input. Rail-to-rail input range."),
        P(4, "VNEG", "V-", "gnd", "Negative supply. Ground for a single supply."),
        P(5, "NC2", "NC", "nc", "No internal connection; can be left floating."),
        P(6, "OUT", "OUT", "sig_out", "Output. Rail-to-rail, within 1 mV of the supply with a light load.", drives_v="vcc"),
        P(7, "VPOS", "V+", "power", "Positive supply, 2.7 V to 5.5 V (datasheet 6.3).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(8, "NC3", "NC", "nc", "No internal connection; can be left floating.")],
       "OPA340", "TI",
       "A single-supply rail-to-rail CMOS op amp designed to drive ADC inputs. 5.5 MHz gain-bandwidth and a 6 V/us slew rate.",
       [["Supply", "2.7 V to 5.5 V (datasheet table 6.3)"], ["Gain bandwidth", "5.5 MHz (datasheet features)"], ["Slew rate", "6 V/us (datasheet features)"], ["Quiescent current", "750 uA per channel (datasheet features)"]],
       ["Maximum supply is 5.5 V (absolute maximum 5.5 V in the datasheet). A 6 V battery pack will damage it.",
        "Pins 1, 5 and 8 are no-connect on the 8-pin P/D package. The supply is on pin 7, not pin 8.",
        "Inputs are diode-clamped to the rails: limit any input that can go more than 0.5 V beyond the supply to 10 mA."],
       opa340_src("Pin Functions: OPA340 (P/D 8-pin: NC 1, -IN 2, +IN 3, V- 4, NC 5, OUT 6, V+ 7, NC 8), table 6.3 supply voltage 2.7 V to 5.5 V, features list"),
       "Op amp, not wired", "opa340_note", note_sketch("OPA340 op amp", "OPA340: single supply 2.7 V to 5.5 V."),
       "Single CMOS op amp with rail-to-rail input and output (TI datasheet).", sub="Rail-to-rail op amp (OPA340)")

    # ---------------------------------------------------------------- OPA2340
    ic("opa2340", "OPA2340 dual 5.5 MHz rail-to-rail CMOS op amp", "DIP-8",
       [P(1, "OUTA", "OUT A", "sig_out", "Output of channel A.", drives_v="vcc"),
        P(2, "INAN", "-IN A", "sig_in", "Inverting input of channel A."),
        P(3, "INAP", "+IN A", "sig_in", "Non-inverting input of channel A."),
        P(4, "VNEG", "V-", "gnd", "Negative supply. Ground for a single supply."),
        P(5, "INBP", "+IN B", "sig_in", "Non-inverting input of channel B."),
        P(6, "INBN", "-IN B", "sig_in", "Inverting input of channel B."),
        P(7, "OUTB", "OUT B", "sig_out", "Output of channel B.", drives_v="vcc"),
        P(8, "VPOS", "V+", "power", "Positive supply, 2.7 V to 5.5 V (datasheet 6.3).", ["2.7-5.5 V"], accepts=[2.7, 5.5])],
       "OPA2340", "TI",
       "Two OPA340 amplifiers in one 8-pin DIP: rail-to-rail input and output, 5.5 MHz gain-bandwidth.",
       [["Supply", "2.7 V to 5.5 V (datasheet table 6.3)"], ["Gain bandwidth", "5.5 MHz (datasheet features)"], ["Slew rate", "6 V/us (datasheet features)"], ["Quiescent current", "750 uA per channel (datasheet features)"]],
       ["The pin order is the usual dual op amp order (OUT A, -IN A, +IN A, V-, +IN B, -IN B, OUT B, V+), unlike the single OPA340 which has NC pins.",
        "Maximum supply 5.5 V. Do not use it on a 9 V or 12 V rail.",
        "Tie the inputs of an unused channel to mid-supply and its output to its inverting input."],
       opa340_src("Pin Functions: OPA2340 (P/D/DGK 8-pin: OUT A 1, -IN A 2, +IN A 3, V- 4, +IN B 5, -IN B 6, OUT B 7, V+ 8), table 6.3 supply"),
       "Op amp, not wired", "opa2340_note", note_sketch("OPA2340 dual op amp", "OPA2340: single supply 2.7 V to 5.5 V."),
       "Two CMOS op amps with rail-to-rail input and output (TI datasheet).", sub="Dual rail-to-rail op amp (OPA2340)")

    # ---------------------------------------------------------------- OPA344
    ic("opa344", "OPA344 low-power rail-to-rail CMOS op amp", "DIP-8",
       [P(1, "NC1", "NC", "nc", "No connection (datasheet package drawing)."),
        P(2, "INN", "-In", "sig_in", "Inverting input."),
        P(3, "INP", "+In", "sig_in", "Non-inverting input."),
        P(4, "VNEG", "V-", "gnd", "Negative supply. Ground for a single supply."),
        P(5, "NC2", "NC", "nc", "No connection."),
        P(6, "OUT", "Out", "sig_out", "Output. Rail-to-rail, within 1 mV of the rails with a light load.", drives_v="vcc"),
        P(7, "VPOS", "V+", "power", "Positive supply. Specified 2.7 V to 5.5 V, operation from 2.5 V (datasheet specifications).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(8, "NC3", "NC", "nc", "No connection.")],
       "OPA344", "TI",
       "A low-power rail-to-rail CMOS op amp (150 uA) for battery and sensor circuits. It is unity-gain stable with a 1 MHz gain-bandwidth.",
       [["Supply", "Specified 2.7 V to 5.5 V, operation 2.5 V to 5.5 V (datasheet specifications)"], ["Gain bandwidth", "1 MHz (datasheet features)"], ["Slew rate", "0.8 V/us (datasheet features)"], ["Quiescent current", "150 uA typical per amplifier (datasheet)"]],
       ["The OPA345 in the same datasheet has the same pins but is only stable for gains of 5 or more. The OPA344 is unity-gain stable.",
        "Maximum supply voltage is 5.5 V (absolute maximum 7.5 V). Do not run it from 9 V.",
        "Input common-mode goes 0.3 V beyond the supplies, but inputs that swing further should be current-limited to 10 mA."],
       [S("TI OPA344/OPA345 datasheet SBOS107A (PDF)", TI + "opa344.pdf",
          "Page 1 pin drawings (OPA344 SO-8 and 8-pin DIP: 1 NC, 2 -In, 3 +In, 4 V-, 5 NC, 6 Out, 7 V+, 8 NC), specifications table (specified voltage range 2.7 V to 5.5 V, operating 2.5 V to 5.5 V)")],
       "Op amp, not wired", "opa344_note", note_sketch("OPA344 op amp", "OPA344: single supply 2.7 V to 5.5 V (operates from 2.5 V)."),
       "Single CMOS op amp with rail-to-rail input and output (TI datasheet).", sub="Low-power op amp (OPA344)",
       note="Pin order is from the drawing on page 1 (rendered and read).")


if __name__ == "__main__":
    batch6()
