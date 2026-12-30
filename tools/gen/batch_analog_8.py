"""Batch analog_8: ADS1219, ADS1220, ACS712, PAM8403, TPA2005D1, ULN2803A, MIC2981, TDA2003, LM319, OPA2140.
Helpers come from batch_analog_5.py. Pin numbers: TI pin drawings and tables (ADS1219, ADS1220, ULN2803A drawing,
LM319 14-pin drawing, TPA2005D1, OPA2140 tables), Allegro ACS712 terminal list, Diodes PAM8403 pin descriptions and
application circuit, Micrel MIC2981 pin drawing, ST TDA2003 pin connection figure (all rendered and read where a drawing
exists). Pad geometry and DIP outlines: KiCad footprints."""
from batch_analog_5 import *  # noqa: F401,F403
from batch_analog_5 import P, ic, W, note_sketch, TI, S, TO220_5, FQBN, emit, part, kicad


def to220_5(cid, name, summary, pins, label, vendor, specs, gotchas, sources, code_title, sketch_name, sketch,
            tab_text, die_text, note="", interfaces=("Analog",)):
    data = dict(name=name, category="power", summary=summary, interfaces=list(interfaces), camera=[30, 26, 44],
                specs=specs, pins=pins,
                parts=[part("tab", "Metal tab", tab_text), part("die", "Amplifier chip", die_text)],
                gotchas=gotchas,
                model_notes=("Lead spacing and body outline follow KiCad's TO-220-5 footprint (1.7 mm pitch); the 5-lead package "
                             f"is the one the {vendor} datasheet draws (Pentawatt). The tab height and mounting hole are approximate. " + note).strip(),
                sources=sources + [TO220_5], code=dict(title=code_title, fqbn=FQBN, libraries=[]))
    text = f'''
    """{name}, TO-220-5 stand-in for Pentawatt. Units: mm. Lead spacing from KiCad TO-220-5_Vertical."""
    import kit, fam
    kit.start()
    fam.to220({[p["id"] for p in pins]!r}, {label!r}, pitch=1.7)
    kit.export()
    '''
    emit(cid, text, data, sketch_name, sketch)


def batch8():
    # ---------------------------------------------------------------- ADS1219
    ic("ads1219", "ADS1219 4-channel 24-bit I2C ADC (TSSOP-16 chip)", "TSSOP-16",
       [P(1, "A0", "A0", "sig_in", "I2C address select 0. Connect to DGND, DVDD, SDA or SCL (datasheet table 5)."),
        P(2, "A1", "A1", "sig_in", "I2C address select 1. Connect to DGND, DVDD, SDA or SCL."),
        P(3, "NRESET", "RESET", "sig_in", "Reset input, active low."),
        P(4, "DGND", "DGND", "gnd", "Digital ground."),
        P(5, "AGND", "AGND", "gnd", "Negative analog supply (ground)."),
        P(6, "AIN3", "AIN3", "analog", "Analog input 3."),
        P(7, "AIN2", "AIN2", "analog", "Analog input 2."),
        P(8, "REFN", "REFN", "analog", "Negative reference input."),
        P(9, "REFP", "REFP", "analog", "Positive reference input."),
        P(10, "AIN1", "AIN1", "analog", "Analog input 1."),
        P(11, "AIN0", "AIN0", "analog", "Analog input 0."),
        P(12, "AVDD", "AVDD", "power", "Positive analog supply, 2.3 V to 5.5 V (datasheet recommended operating conditions). Put 100 nF to AGND.", ["2.3-5.5 V"], accepts=[2.3, 5.5]),
        P(13, "DVDD", "DVDD", "power", "Digital supply, 2.3 V to 5.5 V (datasheet recommended operating conditions).", ["2.3-5.5 V"], accepts=[2.3, 5.5]),
        P(14, "NDRDY", "DRDY", "sig_out", "Data ready, active low, open drain. Connect it to DVDD with a pull-up resistor."),
        P(15, "SDA", "SDA", "io", "I2C data. Needs a pull-up resistor."),
        P(16, "SCL", "SCL", "io", "I2C clock. Needs a pull-up resistor.")],
       "ADS1219", "TI",
       "A 24-bit delta-sigma ADC with four single-ended or two differential inputs, an I2C interface and a built-in 2.048 V reference. Up to 1000 samples per second.",
       [["Supply", "AVDD and DVDD 2.3 V to 5.5 V (datasheet recommended operating conditions)"], ["Resolution", "24 bit"], ["Data rate", "Up to 1 kSPS (datasheet title)"], ["Interface", "I2C, 16 addresses from two pins"]],
       ["DRDY is open drain: without a pull-up resistor it never reads high.",
        "The two address pins accept GND, DVDD, SDA or SCL, so a single chip can sit at 16 different addresses. With A0 and A1 both on DGND the address is 0x40.",
        "This is the TSSOP-16 (PW) pin order. The WQFN-16 (RTE) version numbers the same signals differently.",
        "There are no registers to read in single-shot mode until you send START/SYNC (0x08). RDATA (0x10) reads 3 bytes of data."],
       [S("TI ADS1219 datasheet SBAS924A (PDF)", TI + "ads1219.pdf",
          "Pin Configuration and Functions figure (PW 16-pin TSSOP, rendered: 1 A0, 2 A1, 3 RESET, 4 DGND, 5 AGND, 6 AIN3, 7 AIN2, 8 REFN, 9 REFP, 10 AIN1, 11 AIN0, 12 AVDD, 13 DVDD, 14 DRDY, 15 SDA, 16 SCL), recommended operating conditions, I2C address table 5, commands (RESET 06h, START/SYNC 08h, RDATA 10h)")],
       "Read one conversion", "ads1219_read", """
// ADS1219 on the Uno I2C bus (A0 and A1 on GND, address 0x40). Resets the chip, starts a single-shot conversion
// with the power-on defaults (AIN0 - AIN1, gain 1), then reads the 24-bit result with RDATA.
#include <Wire.h>

const uint8_t ADDR = 0x40;

void command(uint8_t c) {
  Wire.beginTransmission(ADDR);
  Wire.write(c);
  Wire.endTransmission();
}

long readData() {
  command(0x10);                       // RDATA
  Wire.requestFrom(ADDR, (uint8_t)3);
  long v = Wire.read();
  v = (v << 8) | Wire.read();
  v = (v << 8) | Wire.read();
  if (v & 0x800000) v |= 0xFF000000;   // sign-extend the 24-bit value
  return v;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  command(0x06);                       // RESET
  delay(1);
}

void loop() {
  command(0x08);                       // START/SYNC
  delay(100);
  Serial.println(readData());
  delay(500);
}
""", "Delta-sigma modulator with a digital filter and an I2C interface (TI datasheet).", interfaces=("I2C", "Analog"),
       wiring=[W("AVDD", "5V"), W("DVDD", "5V"), W("AGND", "GND_1"), W("DGND", "GND_2"), W("SDA", "SDA"), W("SCL", "SCL"),
               W("A0", "GND_3", True), W("A1", "GND_3", True), W("NRESET", "5V", True)], logic_v=5.0,
       pkg_label="TSSOP-16 (PW)")

    # ---------------------------------------------------------------- ADS1220
    ic("ads1220", "ADS1220 4-channel 24-bit SPI ADC (TSSOP-16 chip)", "TSSOP-16",
       [P(1, "SCLK", "SCLK", "sig_in", "SPI clock input."),
        P(2, "NCS", "CS", "sig_in", "Chip select, active low. Connect to DGND if not used."),
        P(3, "CLK", "CLK", "sig_in", "External clock source pin. Connect to DGND if not used."),
        P(4, "DGND", "DGND", "gnd", "Digital ground."),
        P(5, "AVSS", "AVSS", "gnd", "Negative analog supply (ground for a single supply)."),
        P(6, "AIN3", "AIN3/REFN1", "analog", "Analog input 3, also negative reference input 1. It has an internal low-side power switch to AVSS."),
        P(7, "AIN2", "AIN2", "analog", "Analog input 2."),
        P(8, "REFN0", "REFN0", "analog", "Negative reference input 0."),
        P(9, "REFP0", "REFP0", "analog", "Positive reference input 0."),
        P(10, "AIN1", "AIN1", "analog", "Analog input 1."),
        P(11, "AIN0", "AIN0/REFP1", "analog", "Analog input 0, also positive reference input 1."),
        P(12, "AVDD", "AVDD", "power", "Positive analog supply, 2.3 V to 5.5 V (datasheet recommended operating conditions). Put 100 nF to AVSS.", ["2.3-5.5 V"], accepts=[2.3, 5.5]),
        P(13, "DVDD", "DVDD", "power", "Digital supply, 2.3 V to 5.5 V (datasheet recommended operating conditions).", ["2.3-5.5 V"], accepts=[2.3, 5.5]),
        P(14, "NDRDY", "DRDY", "sig_out", "Data ready, active low. Leave it open or pull it up if not used.", drives_v="vcc"),
        P(15, "DOUT", "DOUT/DRDY", "sig_out", "SPI data out, combined with data ready (active low).", drives_v="vcc"),
        P(16, "DIN", "DIN", "sig_in", "SPI data in.")],
       "ADS1220", "TI",
       "A 24-bit delta-sigma ADC with four inputs, a programmable gain amplifier, a 2.048 V reference, two current sources and a temperature sensor, over SPI. Up to 2000 samples per second.",
       [["Supply", "AVDD and DVDD 2.3 V to 5.5 V (datasheet recommended operating conditions)"], ["Resolution", "24 bit"], ["Data rate", "Up to 2 kSPS (datasheet title)"], ["Interface", "SPI mode 1"]],
       ["The DOUT pin doubles as DRDY: it falls when a conversion is ready, and then clocking SCLK shifts the data out.",
        "Unused CLK and CS pins should be tied to DGND, as the datasheet pin table says.",
        "This is the PW (TSSOP-16) pin order; the RVA VQFN version numbers the pins differently.",
        "Run it in SPI mode 1: clock idles low and data is sampled on the falling edge."],
       [S("TI ADS1220 datasheet SBAS501D (PDF)", TI + "ads1220.pdf",
          "Figure 5-2 and Table 5-1 pin functions (PW 16-pin TSSOP, rendered: 1 SCLK, 2 CS, 3 CLK, 4 DGND, 5 AVSS, 6 AIN3/REFN1, 7 AIN2, 8 REFN0, 9 REFP0, 10 AIN1, 11 AIN0/REFP1, 12 AVDD, 13 DVDD, 14 DRDY, 15 DOUT/DRDY, 16 DIN), recommended operating conditions")],
       "Reset and read the ID bytes", "ads1220_reset", """
// ADS1220 on the Uno hardware SPI bus (SPI mode 1). Sends RESET (0x06), then reads configuration register 0
// with RREG (0x20) and prints it. The reset value of register 0 is 0x00.
#include <SPI.h>

const int CS_PIN = 10;

uint8_t readReg0() {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE1));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x20);              // RREG, start register 0, read 1 register
  uint8_t v = SPI.transfer(0x00);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  return v;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE1));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x06);              // RESET
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  delay(5);
}

void loop() {
  Serial.print("config register 0 = 0x");
  Serial.println(readReg0(), HEX);
  delay(1000);
}
""", "Delta-sigma modulator with a programmable-gain amplifier and an SPI interface (TI datasheet).", interfaces=("SPI", "Analog"),
       wiring=[W("AVDD", "5V"), W("DVDD", "5V"), W("AVSS", "GND_1"), W("DGND", "GND_2"), W("NCS", "D10"), W("DIN", "D11"),
               W("DOUT", "D12"), W("SCLK", "D13"), W("CLK", "GND_3", True)], logic_v=5.0, pkg_label="TSSOP-16 (PW)")

    # ---------------------------------------------------------------- ACS712
    ic("acs712", "ACS712 Hall-effect current sensor (SOIC-8 chip)", "SOIC-8",
       [P(1, "IP1P", "IP+", "lead", "Current path terminal, pins 1 and 2 are joined inside. The sampled current enters here (datasheet terminal list)."),
        P(2, "IP2P", "IP+", "lead", "Current path terminal, joined with pin 1."),
        P(3, "IP1N", "IP-", "lead", "Current path terminal, pins 3 and 4 are joined inside. The sampled current leaves here."),
        P(4, "IP2N", "IP-", "lead", "Current path terminal, joined with pin 3."),
        P(5, "GND", "GND", "gnd", "Signal ground terminal."),
        P(6, "FILTER", "FILTER", "analog", "A capacitor to ground here sets the bandwidth (1 nF in the datasheet circuit)."),
        P(7, "VIOUT", "VIOUT", "analog", "Analog output. It sits at half of VCC with no current and moves with the sampled current."),
        P(8, "VCC", "VCC", "power", "Supply, 4.5 V to 5.5 V (datasheet electrical characteristics). Put 0.1 uF to GND.", ["4.5-5.5 V"], accepts=[4.5, 5.5])],
       "ACS712", "Allegro",
       "A Hall-effect current sensor with a 1.2 milliohm copper conductor inside the chip. The current flows through pins 1-2 and 3-4, and the output is a voltage proportional to it. The chip on the common ACS712 breakout boards.",
       [["Supply", "5 V single supply, 4.5 V to 5.5 V (datasheet electrical characteristics)"], ["Conductor resistance", "1.2 milliohm (datasheet features)"], ["Isolation", "2.4 kVRMS minimum from pins 1-4 to pins 5-8 (datasheet features, this revision)"], ["Sensitivity", "185 mV/A (+/-5 A), 100 mV/A (+/-20 A) or 66 mV/A (+/-30 A) depending on the variant (datasheet selection guide)"], ["Bandwidth", "80 kHz, set by the FILTER pin (datasheet features)"]],
       ["The sensitivity depends on the variant of the chip: the ACS712-05B gives 185 mV/A, the -20A gives 100 mV/A and the -30A gives 66 mV/A. Use the value for the part you have.",
        "The output is ratiometric: zero current gives about half of VCC and the sensitivity scales with VCC. If you read it with the Uno ADC, power the chip from the same 5 V as the ADC reference.",
        "This is not a shunt: the current flows through the pins 1-2 to 3-4 inside the chip. Do not connect those pins to the logic side.",
        "Offset and noise are large for small currents: below about 100 mA you need heavy averaging."],
       [S("Allegro ACS712 datasheet (PDF)", "https://www.allegromicro.com/-/media/files/datasheets/acs712-datasheet.ashx",
          "Terminal List and pinout diagram on page 4 (SOIC-8: 1 and 2 IP+, 3 and 4 IP-, 5 GND, 6 FILTER, 7 VIOUT, 8 VCC), features list, common operating characteristics (VCC 4.5 V to 5.5 V), selection guide")],
       "Read the current", "acs712_read", """
// ACS712-05B on the Uno: VIOUT on A0. The output sits near VCC/2 at zero current and moves 185 mV per amp
// for the 05B variant (66 for the 30A, 100 for the 20A: change SENS accordingly).
const int PIN_OUT = A0;
const float SENS = 0.185;   // volts per amp

void setup() {
  Serial.begin(9600);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 200; i++) sum += analogRead(PIN_OUT);
  float volts = (sum / 200.0) * 5.0 / 1023.0;
  float amps = (volts - 2.5) / SENS;
  Serial.print("current = ");
  Serial.print(amps, 2);
  Serial.println(" A");
  delay(500);
}
""", "Hall element above a copper conductor, with a chopper-stabilized amplifier (Allegro datasheet).", interfaces=("Analog",),
       wiring=[W("VCC", "5V"), W("GND", "GND_1"), W("VIOUT", "A0")], logic_v=5.0)

    # ---------------------------------------------------------------- PAM8403
    ic("pam8403", "PAM8403 3 W stereo class-D amplifier (SOP-16 chip)", "SOIC-16",
       [P(1, "OUTLP", "+OUT_L", "analog", "Left channel positive output. The speaker goes between +OUT_L and -OUT_L."),
        P(2, "PGND1", "PGND", "gnd", "Power ground."),
        P(3, "OUTLN", "-OUT_L", "analog", "Left channel negative output."),
        P(4, "PVDD1", "PVDD", "power", "Power supply for the output stage, 2.5 V to 5.5 V (datasheet).", ["2.5-5.5 V"], accepts=[2.5, 5.5]),
        P(5, "NMUTE", "MUTE", "sig_in", "Mute control input, active low."),
        P(6, "VDD", "VDD", "power", "Analog supply, 2.5 V to 5.5 V (datasheet).", ["2.5-5.5 V"], accepts=[2.5, 5.5]),
        P(7, "INL", "INL", "analog", "Left channel audio input (through a coupling capacitor and input resistor)."),
        P(8, "VREF", "VREF", "analog", "Internal analog reference. Connect a bypass capacitor to GND."),
        P(9, "NC", "NC", "nc", "No connection."),
        P(10, "INR", "INR", "analog", "Right channel audio input."),
        P(11, "GND", "GND", "gnd", "Analog ground."),
        P(12, "NSHDN", "SHDN", "sig_in", "Shutdown control input, active low."),
        P(13, "PVDD2", "PVDD", "power", "Power supply for the output stage, 2.5 V to 5.5 V (datasheet).", ["2.5-5.5 V"], accepts=[2.5, 5.5]),
        P(14, "OUTRN", "-OUT_R", "analog", "Right channel negative output."),
        P(15, "PGND2", "PGND", "gnd", "Power ground."),
        P(16, "OUTRP", "+OUT_R", "analog", "Right channel positive output.")],
       "PAM8403", "Diodes Inc.",
       "A filterless class-D stereo amplifier: 3 W per channel into 4 ohm at 5 V. The speakers connect directly, with no output filter. The chip on the tiny PAM8403 amplifier boards.",
       [["Supply", "2.5 V to 5.5 V (datasheet)"], ["Output power", "3 W at 10% THD into 4 ohm at 5 V (datasheet features)"], ["Efficiency", "Up to 90% (datasheet features)"]],
       ["The outputs are bridge-tied: each speaker goes between its + and - output pins. Do not connect either speaker wire to ground.",
        "The datasheet says the recommended operating voltage is 5.5 V maximum. Four fresh AA cells (6 V) are too much for it.",
        "The datasheet marks the part 'not recommended for new design', but the chip is everywhere on cheap boards.",
        "Both PVDD pins (4 and 13), VDD (6) and the grounds (2, 11, 15) must all be connected."],
       [S("Diodes PAM8403 datasheet DS36439 Rev 2-3 (PDF)", "https://www.diodes.com/assets/Datasheets/PAM8403.pdf",
          "Pin Descriptions table and typical application circuit (SOP-16: 1 +OUT_L, 2 PGND, 3 -OUT_L, 4 PVDD, 5 MUTE, 6 VDD, 7 INL, 8 VREF, 9 NC, 10 INR, 11 GND, 12 SHDN, 13 PVDD, 14 -OUT_R, 15 PGND, 16 +OUT_R), features list, supply range 2.5 V to 5.5 V")],
       "Audio amp, not wired", "pam8403_note", note_sketch("PAM8403 class-D amplifier", "PAM8403: 2.5 V to 5.5 V supply, speakers across +/- outputs."),
       "Stereo class-D amplifier chip with PWM output stages (Diodes Inc. datasheet).", interfaces=("Analog",),
       pkg_label="SOP-16",
       note="The KiCad SOIC-16 3.9 x 9.9 mm footprint is used for the SOP-16 package (narrow-body, 1.27 mm pitch).")

    # ---------------------------------------------------------------- TPA2005D1
    ic("tpa2005d1", "TPA2005D1 1.4 W class-D mono amplifier (MSOP-8 PowerPAD chip)", "MSOP-8-EP",
       [P(1, "NSHUTDOWN", "SHUTDOWN", "sig_in", "Shutdown terminal, active low: low turns the amplifier off (datasheet pin functions)."),
        P(2, "NC", "NC", "nc", "No internal connection."),
        P(3, "INP", "IN+", "analog", "Positive differential input."),
        P(4, "INN", "IN-", "analog", "Negative differential input."),
        P(5, "VOP", "VO+", "analog", "Positive BTL output. The speaker goes between VO+ and VO-."),
        P(6, "VDD", "VDD", "power", "Power supply, 2.5 V to 5.5 V (datasheet recommended operating conditions).", ["2.5-5.5 V"], accepts=[2.5, 5.5]),
        P(7, "GND", "GND", "gnd", "High-current ground."),
        P(8, "VON", "VO-", "analog", "Negative BTL output."),
        P(9, "PAD", "Thermal Pad", "gnd", "Thermal pad. It must be soldered to a grounded pad on the PCB (datasheet pin functions).")],
       "TPA2005D1", "TI",
       "A filter-free class-D mono amplifier that delivers 1.4 W into 8 ohm from 5 V. Fully differential inputs and a shutdown pin.",
       [["Supply", "2.5 V to 5.5 V (datasheet recommended operating conditions)"], ["Output power", "1.4 W into 8 ohm from a 5 V supply (datasheet features)"]],
       ["The two outputs are a bridge: the speaker goes between VO+ and VO- and neither is ground.",
        "SHUTDOWN is active low, so the amplifier is off while it is held low. Do not leave it open.",
        "The thermal pad under the DGN package must be soldered to ground.",
        "The inputs are differential and need DC-blocking capacitors for single-ended audio sources."],
       [S("TI TPA2005D1 datasheet SLOS369G (PDF)", TI + "tpa2005d1.pdf",
          "Pin Functions table (DRB and DGN packages: 1 SHUTDOWN, 2 NC, 3 IN+, 4 IN-, 5 VO+, 6 VDD, 7 GND, 8 VO-, thermal pad), recommended operating conditions VDD 2.5 V to 5.5 V, features")],
       "Audio amp, not wired", "tpa2005d1_note", note_sketch("TPA2005D1 class-D amplifier", "TPA2005D1: 2.5 V to 5.5 V supply, SHUTDOWN active low."),
       "Class-D amplifier chip with a differential input stage and H-bridge outputs (TI datasheet).", interfaces=("Analog",),
       pkg_label="MSOP-8 PowerPAD (DGN)",
       note="The KiCad MSOP-8-1EP footprint is used for the DGN package. The exposed pad is pad 9 and is counted as pin 9.")

    # ---------------------------------------------------------------- ULN2803A
    ic("uln2803a", "ULN2803A 8-channel Darlington driver array", "DIP-18",
       [P(1, "B1", "1B", "sig_in", "Channel 1 darlington base input (5 V logic)."),
        P(2, "B2", "2B", "sig_in", "Channel 2 input."),
        P(3, "B3", "3B", "sig_in", "Channel 3 input."),
        P(4, "B4", "4B", "sig_in", "Channel 4 input."),
        P(5, "B5", "5B", "sig_in", "Channel 5 input."),
        P(6, "B6", "6B", "sig_in", "Channel 6 input."),
        P(7, "B7", "7B", "sig_in", "Channel 7 input."),
        P(8, "B8", "8B", "sig_in", "Channel 8 input."),
        P(9, "GND", "GND", "gnd", "Common emitter shared by all channels; connect it to ground."),
        P(10, "COM", "COM", "io", "Common cathode of the flyback diodes. Connect it to the positive supply of the loads when driving relays, solenoids or motors."),
        P(11, "C8", "8C", "sig_out", "Channel 8 open-collector output. It pulls LOW when the input is high; up to 50 V and 500 mA."),
        P(12, "C7", "7C", "sig_out", "Channel 7 output."),
        P(13, "C6", "6C", "sig_out", "Channel 6 output."),
        P(14, "C5", "5C", "sig_out", "Channel 5 output."),
        P(15, "C4", "4C", "sig_out", "Channel 4 output."),
        P(16, "C3", "3C", "sig_out", "Channel 3 output."),
        P(17, "C2", "2C", "sig_out", "Channel 2 output."),
        P(18, "C1", "1C", "sig_out", "Channel 1 output.")],
       "ULN2803A", "TI",
       "Eight Darlington transistor drivers in a DIP-18 with flyback diodes. Each channel sinks up to 500 mA at up to 50 V. It is the 18-pin sibling of the ULN2003A.",
       [["Output", "50 V, 500 mA per channel (datasheet)"], ["Input", "5 V TTL/CMOS compatible, recommended 0 V to 5 V (datasheet recommended operating conditions)"], ["Supply (outputs)", "0 V to 50 V (datasheet recommended operating conditions, VCC)"]],
       ["The datasheet pin table says GND is pin 7 and COM is pin 8, but the package drawing (and the real chip) has GND on pin 9 and COM on pin 10. The drawing is followed here.",
        "The outputs only sink current: the load goes between the supply and the output pin. They switch the load's low side.",
        "For inductive loads, connect COM to the load supply, so the built-in flyback diodes can clamp the spikes.",
        "A channel is on when its input is high. A Darlington drops about 1 V, so it is not a logic-level driver for small loads."],
       [S("TI ULN2803A datasheet SLRS049G (PDF, copy hosted by the Complutense University)", "https://www.fdi.ucm.es/profesor/mendias/DAS-ise-spartan/docs/uln2803a.pdf",
          "Pin Configuration and Functions drawing (DW or N 18-pin, rendered: 1B-8B on pins 1-8, GND 9, COM 10, 8C-1C on pins 11-18), recommended operating conditions")],
       "Switch eight outputs", "uln2803a_loads", """
// ULN2803A on the Uno: inputs 1B..8B on D2..D9. Each output pin pulls low when its input is high,
// so a LED or relay between the load supply and the output pin turns on.
void setup() {
  for (int pin = 2; pin <= 9; pin++) pinMode(pin, OUTPUT);
}

void loop() {
  for (int pin = 2; pin <= 9; pin++) {
    digitalWrite(pin, HIGH);
    delay(200);
    digitalWrite(pin, LOW);
  }
}
""", "Eight Darlington pairs with input resistors and flyback diodes (TI datasheet).", interfaces=("Logic", "Motor"),
       wiring=[W("GND", "GND_1"), W("B1", "D2"), W("B2", "D3"), W("B3", "D4"), W("B4", "D5"), W("B5", "D6"), W("B6", "D7"),
               W("B7", "D8"), W("B8", "D9")], logic_v=5.0, category="ic", sub="8-channel Darlington driver (ULN2803A)")

    # ---------------------------------------------------------------- MIC2981
    ic("mic2981", "MIC2981 8-channel high-side source driver", "DIP-18",
       [P(1, "IN1", "IN1", "sig_in", "Input 1: base drive of the driver input transistor."),
        P(2, "IN2", "IN2", "sig_in", "Input 2."), P(3, "IN3", "IN3", "sig_in", "Input 3."), P(4, "IN4", "IN4", "sig_in", "Input 4."),
        P(5, "IN5", "IN5", "sig_in", "Input 5."), P(6, "IN6", "IN6", "sig_in", "Input 6."), P(7, "IN7", "IN7", "sig_in", "Input 7."),
        P(8, "IN8", "IN8", "sig_in", "Input 8."),
        P(9, "VS", "VS", "power", "Supply input, 5 V to 50 V (datasheet operating ratings).", ["5-50 V"], accepts=[5.0, 50.0]),
        P(10, "GND", "GND", "gnd", "Ground."),
        P(11, "OUT8", "OUT8", "sig_out", "Output 8: emitter of a Darlington driver. It sources current from VS when IN8 is high."),
        P(12, "OUT7", "OUT7", "sig_out", "Output 7."), P(13, "OUT6", "OUT6", "sig_out", "Output 6."),
        P(14, "OUT5", "OUT5", "sig_out", "Output 5."), P(15, "OUT4", "OUT4", "sig_out", "Output 4."),
        P(16, "OUT3", "OUT3", "sig_out", "Output 3."), P(17, "OUT2", "OUT2", "sig_out", "Output 2."),
        P(18, "OUT1", "OUT1", "sig_out", "Output 1.")],
       "MIC2981", "Micrel",
       "Eight Darlington source drivers: each output connects the load to the positive supply when its input is high. Loads up to 50 V and 500 mA. The high-side counterpart of the ULN2803A.",
       [["Supply (VS)", "5 V to 50 V (datasheet operating ratings)"], ["Output", "Up to 50 V and 500 mA per channel (datasheet features)"], ["Inputs", "5 V TTL and 5 V to 15 V CMOS or PMOS compatible (datasheet general description)"]],
       ["It is a source driver (high side): the load goes between the output pin and ground. The ULN2803A is the opposite: a sink driver.",
        "The MIC2981 and MIC2982 share one datasheet and pinout; the dual-marked chip replaces the UDN2981 and UDN2982.",
        "VS (pin 9) is the load supply and the chip's own supply: an output cannot rise above VS minus about 2 V because of the Darlington drop.",
        "Both VS and GND are on the middle pins (9 and 10): inputs are on pins 1 to 8 and outputs on 11 to 18, in reverse order."],
       [S("Micrel MIC2981/2982 datasheet, June 2005 (PDF)", "https://ww1.microchip.com/downloads/en/DeviceDoc/mic2981.pdf",
          "Pin Configuration (18-pin DIP, rendered: IN1 to IN8 on pins 1-8, VS 9, GND 10, OUT8 to OUT1 on pins 11-18), operating ratings (VS 5 V to 50 V), features")],
       "Switch eight loads", "mic2981_loads", """
// MIC2981 on the Uno: inputs IN1..IN8 on D2..D9. An output goes high (to VS) while its input is high.
void setup() {
  for (int pin = 2; pin <= 9; pin++) pinMode(pin, OUTPUT);
}

void loop() {
  for (int pin = 2; pin <= 9; pin++) {
    digitalWrite(pin, HIGH);
    delay(200);
    digitalWrite(pin, LOW);
  }
}
""", "Eight Darlington source stages with input buffers and clamp diodes (Micrel datasheet).", interfaces=("Logic", "Motor"),
       wiring=[W("VS", "5V"), W("GND", "GND_1"), W("IN1", "D2"), W("IN2", "D3"), W("IN3", "D4"), W("IN4", "D5"), W("IN5", "D6"),
               W("IN6", "D7"), W("IN7", "D8"), W("IN8", "D9")], logic_v=5.0, sub="8-channel source driver (MIC2981)")

    # ---------------------------------------------------------------- TDA2003
    to220_5("tda2003", "TDA2003 10 W car radio audio amplifier",
            "A 10 W audio power amplifier made for car radios. It runs from a single 8 V to 18 V supply, with short-circuit and thermal protection, in a 5-lead Pentawatt package.",
            [P(1, "INP", "Non-inverting input", "analog", "Non-inverting input (datasheet pin connection figure)."),
             P(2, "INN", "Inverting input", "analog", "Inverting input."),
             P(3, "GND", "Ground", "gnd", "Ground. The metal tab is connected to this pin."),
             P(4, "OUT", "Output", "analog", "Amplifier output. Drives the speaker through a coupling capacitor."),
             P(5, "VS", "Supply voltage", "power", "Supply, 8 V to 18 V (datasheet DC characteristics). Absolute maximum 28 V DC.", ["8-18 V"], accepts=[8.0, 18.0])],
            "TDA2003", "STMicroelectronics",
            [["Supply", "8 V to 18 V (datasheet DC characteristics); operating supply voltage 18 V maximum"], ["Output current", "3.5 A repetitive peak (datasheet absolute maximum ratings)"], ["Package", "Pentawatt, 5 leads"]],
            ["The tab is ground (pin 3), so it can sit on a grounded heatsink without an insulator, unlike the TDA2030.",
             "Single supply only: it needs a coupling capacitor on the output and a bias network on the inputs. It does not run from split supplies.",
             "It needs a heatsink at anything above a watt or two: the power dissipation rating is quoted at a case temperature of 90 degrees C.",
             "Do not exceed 18 V in normal use (the datasheet notes the maximum operating supply voltage is 18 V)."],
            [S("ST TDA2003 datasheet, October 1998 (PDF, copy hosted by the University of Valencia)", "https://www.uv.es/~esanchis/cef/Caracteristicas/TDA2003.pdf",
               "PIN CONNECTION figure on page 2 (top view, rendered: 1 non-inverting input, 2 inverting input, 3 ground with the tab, 4 output, 5 supply voltage), DC characteristics Vs 8 V to 18 V, absolute maximum ratings")],
            "Audio amp, not wired", "tda2003_note", note_sketch("TDA2003 audio amplifier", "TDA2003: 8 V to 18 V single supply, tab is ground, needs a heatsink."),
            tab_text="Connected to pin 3 (ground). Bolts to a heatsink.", die_text="10 W audio power amplifier chip (ST datasheet).",
            note="Pin order and tab connection are from the pin connection figure (rendered and read). The package outline is the TO-220-5 stand-in; the real package is a Pentawatt.")

    # ---------------------------------------------------------------- LM319
    ic("lm319", "LM319 high-speed dual comparator", "DIP-14",
       [P(1, "NC1", "NC", "nc", "No connect. Do not connect to ground (datasheet pin functions)."),
        P(2, "NC2", "NC", "nc", "No connect."),
        P(3, "GND1", "GND 1", "gnd", "Comparator 1 ground connection (the output transistor's emitter)."),
        P(4, "INP1", "INPUT 1+", "sig_in", "Comparator 1 non-inverting input."),
        P(5, "INN1", "INPUT 1-", "sig_in", "Comparator 1 inverting input."),
        P(6, "VNEG", "V-", "power", "Negative supply. Ground for a single supply; up to -15 V for a split supply.", ["-15 to 0 V"], accepts=[-15.0, 0.0]),
        P(7, "OUT2", "OUTPUT 2", "sig_out", "Comparator 2 output. Open collector: needs a pull-up resistor."),
        P(8, "GND2", "GND 2", "gnd", "Comparator 2 ground connection."),
        P(9, "INP2", "INPUT 2+", "sig_in", "Comparator 2 non-inverting input."),
        P(10, "INN2", "INPUT 2-", "sig_in", "Comparator 2 inverting input."),
        P(11, "VPOS", "V+", "power", "Positive supply: from a single 5 V supply up to +15 V (datasheet electrical characteristics notes).", ["5-15 V"], accepts=[5.0, 15.0]),
        P(12, "OUT1", "OUTPUT 1", "sig_out", "Comparator 1 output. Open collector: needs a pull-up resistor."),
        P(13, "NC3", "NC", "nc", "No connect."),
        P(14, "NC4", "NC", "nc", "No connect.")],
       "LM319", "TI",
       "A fast dual comparator: 80 ns response, a single 5 V supply or up to +/-15 V, with open-collector outputs that can drive TTL or a lamp or relay.",
       [["Supply", "Single 5 V up to +/-15 V (datasheet electrical characteristics)"], ["Response time", "80 ns typical at +/-15 V (datasheet features)"], ["Outputs", "Open collector, up to 25 mA for lamps and relays (datasheet description)"]],
       ["The datasheet pin table lists the 14-pin numbers in a different column order; the package drawing is followed here: OUTPUT 1 is pin 12 and V+ is pin 11.",
        "Each comparator has its own GND pin (3 and 8), separate from V-. For a single supply, tie GND and V- together to ground.",
        "The outputs are open collector: add a pull-up resistor to the logic supply or the output never goes high.",
        "Pins 1, 2, 13 and 14 are NC. The datasheet says not to connect them to ground."],
       [S("TI LM119/LM219/LM319 datasheet SNOSBJ2B (PDF)", TI + "lm119.pdf",
          "Pin Configuration and Functions drawing (D, J or NFF 14-pin PDIP, rendered at 3.5x: 3 GND 1, 4 +INPUT 1, 5 -INPUT 1, 6 V-, 7 OUTPUT 2, 8 GND 2, 9 +INPUT 2, 10 -INPUT 2, 11 V+, 12 OUTPUT 1), features and electrical characteristics notes")],
       "Comparator, not wired", "lm319_note", note_sketch("LM319 dual comparator", "LM319: open-collector outputs need a pull-up resistor."),
       "Two high-speed comparators with open-collector outputs (TI datasheet).", sub="Dual comparator (LM319)",
       note="The pin order follows the drawing; the pin table in the datasheet mixes the 14-pin and 10-pin numbering.")

    # ---------------------------------------------------------------- OPA2140
    ic("opa2140", "OPA2140 dual precision JFET op amp (SOIC-8)", "SOIC-8",
       [P(1, "OUTA", "OUT A", "sig_out", "Output of channel A. Rail-to-rail output."),
        P(2, "INAN", "-IN A", "sig_in", "Inverting input of channel A."),
        P(3, "INAP", "+IN A", "sig_in", "Non-inverting input of channel A."),
        P(4, "VNEG", "V-", "power", "Negative supply. Ground for a single supply; down to -18 V for a dual supply (datasheet 6.3).", ["-18 to 0 V"], accepts=[-18.0, 0.0]),
        P(5, "INBP", "+IN B", "sig_in", "Non-inverting input of channel B."),
        P(6, "INBN", "-IN B", "sig_in", "Inverting input of channel B."),
        P(7, "OUTB", "OUT B", "sig_out", "Output of channel B."),
        P(8, "VPOS", "V+", "power", "Positive supply: +2.25 V to +18 V for a dual supply, or 4.5 V to 36 V total for a single supply (datasheet 6.3).", ["2.25-36 V"], accepts=[2.25, 36.0])],
       "OPA2140", "TI",
       "Two high-precision JFET-input op amps: 120 uV offset, 11 MHz bandwidth, 20 V/us slew rate and low noise. Single supply 4.5 V to 36 V or dual +/-2.25 V to +/-18 V.",
       [["Supply", "4.5 V to 36 V single, or +/-2.25 V to +/-18 V dual (datasheet table 6.3)"], ["Gain bandwidth", "11 MHz (datasheet description)"], ["Slew rate", "20 V/us (datasheet features)"], ["Offset", "120 uV (datasheet features)"], ["Noise", "5.1 nV/rtHz (datasheet features)"]],
       ["The V- pin is not ground in a dual-supply design. Check which supply you use before connecting pin 4 to 0 V.",
        "The pin order is the standard dual op amp order (OUT A, -IN A, +IN A, V-, +IN B, -IN B, OUT B, V+).",
        "A low input bias current needs clean boards: leakage across a dirty PCB can swamp it.",
        "Use the OPA140 if you only need one amplifier: it has the NC pins of a single-channel part."],
       [S("TI OPA140/OPA2140/OPA4140 datasheet SBOS498F (PDF)", TI + "opa2140.pdf",
          "Table 5-2 pin functions: OPA2140 (D, DGK, DRG: OUT A 1, -IN A 2, +IN A 3, V- 4, +IN B 5, -IN B 6, OUT B 7, V+ 8), table 6.3 supply voltage, features list")],
       "Op amp, not wired", "opa2140_note", note_sketch("OPA2140 dual op amp", "OPA2140: 4.5 V to 36 V single or +/-2.25 V to +/-18 V dual."),
       "Two JFET-input precision op amps (TI datasheet).")


if __name__ == "__main__":
    batch8()
