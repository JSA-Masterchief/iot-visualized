"""Batch analog_7: OPA350, TLV9061, TLV9062, INA226, INA228, DRV8833, TB6612FNG, A4988, DRV8825 and HX711 chips.
Helpers come from batch_analog_5.py. Pin numbers: TI pin function tables and drawings (rendered DRV8833, DRV8825),
Toshiba TB6612FNG pin table and block diagram (rendered), Allegro A4988 terminal list and pin-out diagram (rendered),
Avia HX711 pin drawing and table (rendered). Pad geometry: KiCad footprints."""
from batch_analog_5 import *  # noqa: F401,F403
from batch_analog_5 import P, ic, W, MCP, note_sketch, TI, S


def batch7():
    # ---------------------------------------------------------------- OPA350
    ic("opa350", "OPA350 38 MHz rail-to-rail CMOS op amp", "DIP-8",
       [P(1, "NC1", "NC", "nc", "No internal connection (datasheet pin functions)."),
        P(2, "INN", "-In", "sig_in", "Inverting input."),
        P(3, "INP", "+In", "sig_in", "Non-inverting input. Rail-to-rail input range."),
        P(4, "VNEG", "V-", "gnd", "Negative supply. Ground for a single supply."),
        P(5, "NC2", "NC", "nc", "No internal connection."),
        P(6, "OUT", "Output", "sig_out", "Output. Rail-to-rail, within 10 mV of the supply.", drives_v="vcc"),
        P(7, "VPOS", "V+", "power", "Positive supply, 2.7 V to 5.5 V (datasheet 6.3).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(8, "NC3", "NC", "nc", "No internal connection.")],
       "OPA350", "TI",
       "A fast single-supply rail-to-rail CMOS op amp: 38 MHz gain-bandwidth, 22 V/us slew rate and 5 nV/rtHz noise. Good for ADC drivers and video.",
       [["Supply", "2.7 V to 5.5 V (datasheet table 6.3)"], ["Gain bandwidth", "38 MHz (datasheet features)"], ["Slew rate", "22 V/us (datasheet features)"], ["Noise", "5 nV/rtHz (datasheet features)"]],
       ["Maximum supply voltage is 5.5 V (absolute maximum 7 V in the datasheet). Do not use a 9 V battery.",
        "At 38 MHz it oscillates easily on a breadboard: keep leads short and decouple V+ with 100 nF at the pin.",
        "The NC pins (1, 5 and 8) are not connected inside. Pin 7 is the supply."],
       [S("TI OPA350/OPA2350/OPA4350 datasheet SBOS099D (PDF)", TI + "opa350.pdf",
          "Pin Functions table (OPA350 P/D/DGK 8-pin: NC 1,5,8; -In 2; +In 3; V- 4; Output 6; V+ 7), table 6.3 power supply voltage 2.7 V to 5.5 V, features list")],
       "Op amp, not wired", "opa350_note", note_sketch("OPA350 op amp", "OPA350: single supply 2.7 V to 5.5 V."),
       "Single CMOS op amp with rail-to-rail input and output (TI datasheet).", sub="Fast rail-to-rail op amp (OPA350)")

    # ---------------------------------------------------------------- TLV9061
    ic("tlv9061", "TLV9061 10 MHz rail-to-rail op amp (SOT-23-5)", "SOT-23-5",
       [P(1, "OUT", "OUT", "sig_out", "Output. Rail-to-rail swing.", drives_v="vcc"),
        P(2, "VNEG", "V-", "gnd", "Negative supply, or ground for single-supply operation."),
        P(3, "INP", "IN+", "sig_in", "Non-inverting input. Rail-to-rail input range."),
        P(4, "INN", "IN-", "sig_in", "Inverting input."),
        P(5, "VPOS", "V+", "power", "Positive supply, 1.8 V to 5.5 V (datasheet 6.3).", ["1.8-5.5 V"], accepts=[1.8, 5.5])],
       "TLV9061", "TI",
       "A low-cost 10 MHz CMOS op amp with rail-to-rail input and output that runs from 1.8 V to 5.5 V.",
       [["Supply", "1.8 V to 5.5 V (datasheet table 6.3)"], ["Gain bandwidth", "10 MHz (datasheet features)"], ["Quiescent current", "538 uA (datasheet features)"], ["Input bias current", "0.5 pA (datasheet features)"]],
       ["The DBV SOT-23-5 order is OUT, V-, IN+, IN-, V+. The SC70 (DCK) package of the same part uses a different order (IN+, V-, IN-, OUT, V+): check the package.",
        "The TLV9061S in the same family has a shutdown pin in a 6-pin package; this model is the plain 5-pin TLV9061.",
        "Maximum supply 5.5 V. Do not use it at 9 V or 12 V."],
       [S("TI TLV9061/TLV9062/TLV9064 datasheet (PDF)", TI + "tlv9061.pdf",
          "Figure 5-1 and Table 5-1 TLV9061 pin functions (DBV/DRL 5-pin SOT-23: 1 OUT, 2 V-, 3 IN+, 4 IN-, 5 V+), table 6.3 supply range 1.8 V to 5.5 V, features list")],
       "Op amp, not wired", "tlv9061_note", note_sketch("TLV9061 op amp", "TLV9061: single supply 1.8 V to 5.5 V."),
       "Single CMOS op amp with rail-to-rail input and output (TI datasheet).",
       note="Pin order is for the DBV package (figure 5-1); the SC70 package of the same part has a different order.")

    # ---------------------------------------------------------------- TLV9062
    ic("tlv9062", "TLV9062 dual 10 MHz rail-to-rail op amp (SOIC-8)", "SOIC-8",
       [P(1, "OUT1", "OUT1", "sig_out", "Output of channel 1.", drives_v="vcc"),
        P(2, "IN1N", "IN1-", "sig_in", "Inverting input of channel 1."),
        P(3, "IN1P", "IN1+", "sig_in", "Non-inverting input of channel 1."),
        P(4, "VNEG", "V-", "gnd", "Negative supply, or ground for single-supply operation."),
        P(5, "IN2P", "IN2+", "sig_in", "Non-inverting input of channel 2."),
        P(6, "IN2N", "IN2-", "sig_in", "Inverting input of channel 2."),
        P(7, "OUT2", "OUT2", "sig_out", "Output of channel 2.", drives_v="vcc"),
        P(8, "VPOS", "V+", "power", "Positive supply, 1.8 V to 5.5 V (datasheet 6.3).", ["1.8-5.5 V"], accepts=[1.8, 5.5])],
       "TLV9062", "TI",
       "Two 10 MHz CMOS op amps with rail-to-rail input and output in one SOIC-8. Runs from 1.8 V to 5.5 V.",
       [["Supply", "1.8 V to 5.5 V (datasheet table 6.3)"], ["Gain bandwidth", "10 MHz (datasheet features)"], ["Quiescent current", "538 uA (datasheet features)"]],
       ["The SOIC-8 pin order is the standard dual op amp order, the same as an LM358 (V- on pin 4, V+ on pin 8), but the supply range is only 1.8 V to 5.5 V.",
        "Park the unused channel with its output tied to IN- and IN+ at mid-supply.",
        "Maximum supply 5.5 V. Do not use it at 9 V or 12 V."],
       [S("TI TLV9061/TLV9062/TLV9064 datasheet (PDF)", TI + "tlv9062.pdf",
          "Figure 5-6 and Table 5-3 TLV9062 pin functions (D/DGK/PW/DDF 8-pin: 1 OUT1, 2 IN1-, 3 IN1+, 4 V-, 5 IN2+, 6 IN2-, 7 OUT2, 8 V+), table 6.3 supply range 1.8 V to 5.5 V")],
       "Op amp, not wired", "tlv9062_note", note_sketch("TLV9062 dual op amp", "TLV9062: single supply 1.8 V to 5.5 V."),
       "Two CMOS op amps with rail-to-rail input and output (TI datasheet).")

    # ---------------------------------------------------------------- INA226
    ic("ina226", "INA226 36 V I2C current and power monitor (VSSOP-10 chip)", "MSOP-10",
       [P(1, "A1", "A1", "sig_in", "Address pin. Connect to GND, VS, SDA or SCL (datasheet table 4-1 and 6-2)."),
        P(2, "A0", "A0", "sig_in", "Address pin. Connect to GND, VS, SDA or SCL; GND and GND gives address 1000000 (datasheet table 6-2)."),
        P(3, "ALERT", "Alert", "sig_out", "Multi-function alert output, open drain. It needs a pull-up resistor (datasheet table 4-1)."),
        P(4, "SDA", "SDA", "io", "I2C data, open-drain input/output. Needs a pull-up resistor."),
        P(5, "SCL", "SCL", "io", "I2C clock, open-drain input. Needs a pull-up resistor."),
        P(6, "VS", "VS", "power", "Power supply, 2.7 V to 5.5 V (datasheet table 4-1).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(7, "GND", "GND", "gnd", "Ground."),
        P(8, "VBUS", "VBUS", "analog", "Bus voltage input. It measures the bus voltage up to 36 V (datasheet features)."),
        P(9, "INN", "IN-", "analog", "Connect to the load side of the shunt resistor."),
        P(10, "INP", "IN+", "analog", "Connect to the supply side of the shunt resistor.")],
       "INA226", "TI",
       "A 16-bit I2C monitor for current, bus voltage and power. It senses a shunt resistor on a bus from 0 V to 36 V and reports over I2C. The chip behind the common INA226 breakout boards.",
       [["Supply (VS)", "2.7 V to 5.5 V (datasheet table 4-1)"], ["Bus voltage", "0 V to 36 V (datasheet features)"], ["Resolution", "16-bit ADC (datasheet title)"], ["Interface", "I2C / SMBus compatible"]],
       ["The chip does not know the shunt value. You must write a calibration register so the current and power registers make sense.",
        "IN+ and IN- are the two ends of the shunt: IN+ on the supply side, IN- on the load side. Swapping them gives negative readings.",
        "The address pins can go to GND, VS, SDA or SCL: 16 addresses. A0 and A1 both on GND gives 0x40."],
       [S("TI INA226 datasheet SBOS547C (PDF)", TI + "ina226.pdf",
          "Figure 4-1 and Table 4-1 pin functions (DGS 10-pin VSSOP: 1 A1, 2 A0, 3 Alert, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+), table 6-2 addresses, manufacturer ID register FEh = 5449h, features list")],
       "Read the manufacturer ID", "ina226_id", """
// INA226 on the Uno I2C bus. A0 and A1 are tied to GND, so the address is 0x40 (datasheet table 6-2).
// Reads the manufacturer ID register (FEh), which holds 0x5449 on a genuine INA226.
#include <Wire.h>

const uint8_t ADDR = 0x40;

uint16_t readReg(uint8_t reg) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(ADDR, (uint8_t)2);
  uint16_t v = Wire.read() << 8;
  v |= Wire.read();
  return v;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  Serial.print("manufacturer ID = 0x");
  Serial.println(readReg(0xFE), HEX);
  delay(1000);
}
""", "Delta-sigma ADC with a shunt amplifier and calculation registers (TI datasheet).", interfaces=("I2C", "Analog"),
       wiring=[W("VS", "5V"), W("GND", "GND_1"), W("SDA", "SDA"), W("SCL", "SCL"), W("A0", "GND_2", True), W("A1", "GND_3", True)],
       logic_v=5.0, pkg_label="VSSOP-10 (DGS)",
       note="The KiCad MSOP-10 3 x 3 mm, 0.5 mm pitch footprint is used for the VSSOP-10 (DGS) package, which has the same outline.")

    # ---------------------------------------------------------------- INA228
    ic("ina228", "INA228 85 V 20-bit I2C power monitor (VSSOP-10 chip)", "MSOP-10",
       [P(1, "A1", "A1", "sig_in", "I2C address pin. Connect to GND, SCL, SDA or VS (datasheet table 5-1)."),
        P(2, "A0", "A0", "sig_in", "I2C address pin. Connect to GND, SCL, SDA or VS."),
        P(3, "ALERT", "ALERT", "sig_out", "Open-drain alert output, active low by default. Needs a pull-up resistor."),
        P(4, "SDA", "SDA", "io", "Open-drain bidirectional I2C data. Needs a pull-up resistor."),
        P(5, "SCL", "SCL", "io", "I2C clock input. Needs a pull-up resistor."),
        P(6, "VS", "VS", "power", "Power supply, 2.7 V to 5.5 V (datasheet table 5-1 and 6.3).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(7, "GND", "GND", "gnd", "Ground."),
        P(8, "VBUS", "VBUS", "analog", "Bus voltage input."),
        P(9, "INN", "IN-", "analog", "Negative input. For high-side sensing connect it to the load side of the sense resistor."),
        P(10, "INP", "IN+", "analog", "Positive input. For high-side sensing connect it to the power-supply side of the sense resistor.")],
       "INA228", "TI",
       "A 20-bit I2C monitor for current, voltage, power, energy and charge. It handles a bus voltage up to 85 V with 1 uV maximum offset.",
       [["Supply (VS)", "2.7 V to 5.5 V (datasheet table 6.3)"], ["Common-mode range", "-0.3 V to 85 V (datasheet table 6.3)"], ["Resolution", "20-bit delta-sigma ADC (datasheet features)"], ["Interface", "I2C"]],
       ["Common-mode input goes up to 85 V, but VS is only 2.7 V to 5.5 V. The logic and supply side must be kept at 5.5 V at most.",
        "A shunt calibration register must be set before the current and power registers are valid.",
        "The pin order of the INA228 matches the INA226 (A1, A0, ALERT, SDA, SCL, VS, GND, VBUS, IN-, IN+)."],
       [S("TI INA228 datasheet (PDF)", TI + "ina228.pdf",
          "Figure 5-1 and Table 5-1 pin functions (DGS 10-pin VSSOP: 1 A1, 2 A0, 3 ALERT, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+), table 6.3 supply and common-mode range, MANUFACTURER_ID register 3Eh = 5449h")],
       "Read the manufacturer ID", "ina228_id", """
// INA228 on the Uno I2C bus. A0 and A1 are tied to GND, which gives address 0x40.
// Reads MANUFACTURER_ID (register 3Eh), which holds 0x5449 on a genuine INA228.
#include <Wire.h>

const uint8_t ADDR = 0x40;

uint16_t readReg(uint8_t reg) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(ADDR, (uint8_t)2);
  uint16_t v = Wire.read() << 8;
  v |= Wire.read();
  return v;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  Serial.print("manufacturer ID = 0x");
  Serial.println(readReg(0x3E), HEX);
  delay(1000);
}
""", "Delta-sigma ADC with a shunt amplifier and energy accumulators (TI datasheet).", interfaces=("I2C", "Analog"),
       wiring=[W("VS", "5V"), W("GND", "GND_1"), W("SDA", "SDA"), W("SCL", "SCL"), W("A0", "GND_2", True), W("A1", "GND_3", True)],
       logic_v=5.0, pkg_label="VSSOP-10 (DGS)",
       note="The KiCad MSOP-10 3 x 3 mm, 0.5 mm pitch footprint is used for the VSSOP-10 (DGS) package, which has the same outline.")

    # ---------------------------------------------------------------- DRV8833
    ic("drv8833", "DRV8833 dual H-bridge motor driver (HTSSOP-16 chip)", "HTSSOP-16",
       [P(1, "NSLEEP", "nSLEEP", "sig_in", "Sleep input. Logic high enables the device; logic low enters sleep and resets the logic. Internal pulldown (datasheet pin functions)."),
        P(2, "AOUT1", "AOUT1", "analog", "Bridge A output 1. Connect to motor winding A."),
        P(3, "AISEN", "AISEN", "analog", "Bridge A ground / current sense. Connect to a sense resistor, or to GND if current control is not needed."),
        P(4, "AOUT2", "AOUT2", "analog", "Bridge A output 2."),
        P(5, "BOUT2", "BOUT2", "analog", "Bridge B output 2."),
        P(6, "BISEN", "BISEN", "analog", "Bridge B ground / current sense. Connect to a sense resistor, or to GND."),
        P(7, "BOUT1", "BOUT1", "analog", "Bridge B output 1. Connect to motor winding B."),
        P(8, "NFAULT", "nFAULT", "sig_out", "Fault output, open drain. Low during an overtemperature or overcurrent fault. Needs a pull-up."),
        P(9, "BIN1", "BIN1", "sig_in", "Bridge B input 1: controls BOUT1. Internal pulldown."),
        P(10, "BIN2", "BIN2", "sig_in", "Bridge B input 2: controls BOUT2. Internal pulldown."),
        P(11, "VCP", "VCP", "analog", "High-side gate drive voltage. Connect a 0.01 uF, 16 V capacitor to VM."),
        P(12, "VM", "VM", "power", "Motor power supply, 2.7 V to 10.8 V (datasheet recommended operating conditions). Bypass with a 10 uF ceramic capacitor to GND.", ["2.7-10.8 V"], accepts=[2.7, 10.8]),
        P(13, "GND", "GND", "gnd", "Device ground. The PowerPAD must also go to ground."),
        P(14, "VINT", "VINT", "analog", "Internal supply bypass. Connect a 2.2 uF, 6.3 V capacitor to GND."),
        P(15, "AIN2", "AIN2", "sig_in", "Bridge A input 2: controls AOUT2. Internal pulldown."),
        P(16, "AIN1", "AIN1", "sig_in", "Bridge A input 1: controls AOUT1. Internal pulldown."),
        P(17, "PPAD", "PowerPAD", "gnd", "Exposed thermal pad under the package. Connect it to ground (datasheet pin functions).")],
       "DRV8833", "TI",
       "A dual H-bridge driver for two brushed DC motors or one bipolar stepper from 2.7 V to 10.8 V. Each bridge handles 1.5 A RMS. The chip on the common DRV8833 breakout boards.",
       [["Motor supply (VM)", "2.7 V to 10.8 V (datasheet recommended operating conditions)"], ["Output current", "1.5 A per bridge (datasheet)"], ["Control", "Two inputs per bridge: IN1 and IN2 (PWM on either)"]],
       ["There is no enable or PWM pin: you drive both inputs of a bridge. A PWM on one input and low on the other controls speed.",
        "nSLEEP is active high and has an internal pulldown, so the chip stays asleep until you pull it high.",
        "The maximum supply is 10.8 V. A 12 V motor supply will damage it, and the common DRV8833 boards carry the same limit.",
        "The pin order is for the HTSSOP-16 (PWP) package; the WQFN version of the chip numbers its pins differently."],
       [S("TI DRV8833 datasheet SLVSAR1E (PDF)", TI + "drv8833.pdf",
          "Pin Configuration and Functions figure (PWP 16-pin HTSSOP, rendered: 1 nSLEEP, 2 AOUT1, 3 AISEN, 4 AOUT2, 5 BOUT2, 6 BISEN, 7 BOUT1, 8 nFAULT, 9 BIN1, 10 BIN2, 11 VCP, 12 VM, 13 GND, 14 VINT, 15 AIN2, 16 AIN1, PowerPAD), recommended operating conditions VM 2.7 V to 10.8 V")],
       "Spin one motor", "drv8833_motor", """
// DRV8833 on the Uno: drives bridge A (one DC motor). nSLEEP is tied to 5V so the chip is awake.
// AIN1 PWM + AIN2 low = forward at a speed, AIN1 low + AIN2 PWM = reverse.
const int AIN1 = 5;   // PWM pin
const int AIN2 = 6;   // PWM pin

void setup() {
  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
}

void loop() {
  analogWrite(AIN2, 0);
  analogWrite(AIN1, 150);   // forward
  delay(2000);
  analogWrite(AIN1, 0);     // coast
  delay(500);
  analogWrite(AIN1, 0);
  analogWrite(AIN2, 150);   // reverse
  delay(2000);
  analogWrite(AIN2, 0);
  delay(500);
}
""", "Two H-bridges built from power MOSFETs with a current regulator (TI datasheet).", interfaces=("PWM", "Motor"),
       wiring=[W("VM", "5V"), W("GND", "GND_1"), W("PPAD", "GND_2"), W("NSLEEP", "5V", True), W("AIN1", "D5"), W("AIN2", "D6")],
       logic_v=5.0, pkg_label="HTSSOP-16 (PWP) with PowerPAD",
       note="The exposed pad (pad 17) is drawn from the KiCad footprint and counted as pin 17.")

    # ---------------------------------------------------------------- TB6612FNG
    ic("tb6612fng", "TB6612FNG dual motor driver (SSOP-24 chip)", "SSOP-24",
       [P(1, "AO1A", "AO1", "analog", "Channel A output 1 (pins 1 and 2 are the same signal). Connect to motor A."),
        P(2, "AO1B", "AO1", "analog", "Channel A output 1, second pin. Connect to pin 1."),
        P(3, "PGND1A", "PGND1", "gnd", "Power ground 1 (pins 3 and 4)."),
        P(4, "PGND1B", "PGND1", "gnd", "Power ground 1, second pin."),
        P(5, "AO2A", "AO2", "analog", "Channel A output 2 (pins 5 and 6). Connect to motor A."),
        P(6, "AO2B", "AO2", "analog", "Channel A output 2, second pin."),
        P(7, "BO2A", "BO2", "analog", "Channel B output 2 (pins 7 and 8). Connect to motor B."),
        P(8, "BO2B", "BO2", "analog", "Channel B output 2, second pin."),
        P(9, "PGND2A", "PGND2", "gnd", "Power ground 2 (pins 9 and 10)."),
        P(10, "PGND2B", "PGND2", "gnd", "Power ground 2, second pin."),
        P(11, "BO1A", "BO1", "analog", "Channel B output 1 (pins 11 and 12). Connect to motor B."),
        P(12, "BO1B", "BO1", "analog", "Channel B output 1, second pin."),
        P(13, "VM2", "VM2", "power", "Motor supply, 2.5 V to 13.5 V (datasheet pin table). Pins 13, 14 and 24 are all VM and must be joined.", ["2.5-13.5 V"], accepts=[2.5, 13.5]),
        P(14, "VM3", "VM3", "power", "Motor supply, 2.5 V to 13.5 V.", ["2.5-13.5 V"], accepts=[2.5, 13.5]),
        P(15, "PWMB", "PWMB", "sig_in", "Channel B PWM input. 200 kohm internal pulldown."),
        P(16, "BIN2", "BIN2", "sig_in", "Channel B input 2. 200 kohm internal pulldown."),
        P(17, "BIN1", "BIN1", "sig_in", "Channel B input 1. 200 kohm internal pulldown."),
        P(18, "GND", "GND", "gnd", "Small-signal ground."),
        P(19, "STBY", "STBY", "sig_in", "Standby: low puts the chip in standby with the outputs off; high runs it. 200 kohm internal pulldown."),
        P(20, "VCC", "VCC", "power", "Logic supply, 2.7 V to 5.5 V (datasheet pin table).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(21, "AIN1", "AIN1", "sig_in", "Channel A input 1. 200 kohm internal pulldown."),
        P(22, "AIN2", "AIN2", "sig_in", "Channel A input 2. 200 kohm internal pulldown."),
        P(23, "PWMA", "PWMA", "sig_in", "Channel A PWM input. 200 kohm internal pulldown."),
        P(24, "VM1", "VM1", "power", "Motor supply, 2.5 V to 13.5 V.", ["2.5-13.5 V"], accepts=[2.5, 13.5])],
       "TB6612FNG", "Toshiba",
       "A dual brushed-DC motor driver with 1.2 A average (3.2 A peak) per channel and a 15 V maximum supply. It has separate PWM and direction inputs. The chip on the common TB6612 breakout boards.",
       [["Motor supply (VM)", "2.5 V to 13.5 V operating range (datasheet pin table); 15 V maximum (datasheet features)"], ["Logic supply (VCC)", "2.7 V to 5.5 V (datasheet pin table)"], ["Output current", "1.2 A average, 3.2 A peak per channel (datasheet features)"], ["On resistance", "0.5 ohm typical, upper plus lower (datasheet features)"]],
       ["Most outputs and grounds are on two pins each (AO1 on 1 and 2, PGND1 on 3 and 4, and so on). Join both pins of each pair, because the current is carried by both.",
        "VM1, VM2 and VM3 are three separate pins (24, 13 and 14) that all connect to the motor supply.",
        "STBY must be high or the outputs stay off. It has a 200 kohm pulldown, so an open pin means the chip is in standby.",
        "Mode per input pair: IN1 high / IN2 low is clockwise, IN1 low / IN2 high is counter-clockwise, both high is short brake, both low is stop."],
       [S("Toshiba TB6612FNG datasheet, 2007-06-30 (PDF, copy hosted by MSOE)", "https://faculty-web.msoe.edu/johnsontimoj/Common/FILES/TB6612FNG.pdf",
          "Block diagram and Pin Functions table on page 2 (24-pin SSOP: 1 and 2 AO1, 3 and 4 PGND1, 5 and 6 AO2, 7 and 8 BO2, 9 and 10 PGND2, 11 and 12 BO1, 13 VM2, 14 VM3, 15 PWMB, 16 BIN2, 17 BIN1, 18 GND, 19 STBY, 20 VCC, 21 AIN1, 22 AIN2, 23 PWMA, 24 VM1), features list")],
       "Spin one motor", "tb6612fng_motor", """
// TB6612FNG on the Uno: drives channel A (one DC motor). STBY is tied to 5V.
// AIN1 high + AIN2 low = clockwise, AIN1 low + AIN2 high = counter-clockwise; PWMA sets the speed.
const int AIN1 = 7;
const int AIN2 = 8;
const int PWMA = 9;   // PWM pin

void setup() {
  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
  pinMode(PWMA, OUTPUT);
}

void loop() {
  digitalWrite(AIN1, HIGH);
  digitalWrite(AIN2, LOW);
  analogWrite(PWMA, 180);
  delay(2000);
  digitalWrite(AIN1, HIGH);   // short brake
  digitalWrite(AIN2, HIGH);
  delay(500);
  digitalWrite(AIN1, LOW);
  digitalWrite(AIN2, HIGH);
  analogWrite(PWMA, 180);
  delay(2000);
  analogWrite(PWMA, 0);
  delay(500);
}
""", "Two H-bridges built from DMOS transistors with control logic (Toshiba datasheet).", interfaces=("PWM", "Motor"),
       wiring=[W("VCC", "5V"), W("VM1", "5V"), W("VM2", "5V"), W("VM3", "5V"), W("GND", "GND_1"), W("PGND1A", "GND_2"), W("PGND1B", "GND_2"),
               W("PGND2A", "GND_3"), W("PGND2B", "GND_3"),
               W("STBY", "5V", True), W("AIN1", "D7"), W("AIN2", "D8"), W("PWMA", "D9")], logic_v=5.0,
       pkg_label="SSOP24-P-300-0.65A",
       note="The KiCad SSOP-24 5.3 x 8.2 mm, 0.65 mm pitch footprint is used. Toshiba names the package SSOP24-P-300-0.65A (7.8 mm body including leads): the lead pitch matches, the body is the KiCad nominal.")

    # ---------------------------------------------------------------- A4988
    ic("a4988", "A4988 stepper motor driver (QFN-28 chip)", "QFN-28",
       [P(1, "OUT2B", "OUT2B", "analog", "DMOS full bridge 2 output B. Connect to stepper winding 2."),
        P(2, "ENABLE", "ENABLE", "sig_in", "Enable input, active low. Pull it low to enable the outputs (datasheet terminal list)."),
        P(3, "GND1", "GND", "gnd", "Ground. Tie both GND pins and the exposed pad together."),
        P(4, "CP1", "CP1", "analog", "Charge pump capacitor terminal."),
        P(5, "CP2", "CP2", "analog", "Charge pump capacitor terminal."),
        P(6, "VCP", "VCP", "analog", "Reservoir capacitor terminal."),
        P(7, "NC1", "NC", "nc", "No connection."),
        P(8, "VREG", "VREG", "analog", "Regulator decoupling terminal."),
        P(9, "MS1", "MS1", "sig_in", "Microstep select 1 (logic input)."),
        P(10, "MS2", "MS2", "sig_in", "Microstep select 2 (logic input)."),
        P(11, "MS3", "MS3", "sig_in", "Microstep select 3 (logic input)."),
        P(12, "RESET", "RESET", "sig_in", "Reset input, active low. Pull it high to run the translator."),
        P(13, "ROSC", "ROSC", "analog", "Timing set: a resistor to ground sets the off-time."),
        P(14, "SLEEP", "SLEEP", "sig_in", "Sleep input, active low. Pull it high to run."),
        P(15, "VDD", "VDD", "power", "Logic supply, 3.0 V to 5.5 V (datasheet operating range).", ["3.0-5.5 V"], accepts=[3.0, 5.5]),
        P(16, "STEP", "STEP", "sig_in", "Step input. Each rising edge moves the motor one microstep."),
        P(17, "REF", "REF", "analog", "Reference voltage input: sets the current limit together with the sense resistor."),
        P(18, "GND2", "GND", "gnd", "Ground."),
        P(19, "DIR", "DIR", "sig_in", "Direction input."),
        P(20, "NC2", "NC", "nc", "No connection."),
        P(21, "OUT1B", "OUT1B", "analog", "DMOS full bridge 1 output B. Connect to stepper winding 1."),
        P(22, "VBB1", "VBB1", "power", "Load supply, 8 V to 35 V (datasheet operating range). Join with VBB2 and add a 100 uF capacitor.", ["8-35 V"], accepts=[8.0, 35.0]),
        P(23, "SENSE1", "SENSE1", "analog", "Sense resistor terminal for bridge 1."),
        P(24, "OUT1A", "OUT1A", "analog", "DMOS full bridge 1 output A."),
        P(25, "NC3", "NC", "nc", "No connection."),
        P(26, "OUT2A", "OUT2A", "analog", "DMOS full bridge 2 output A."),
        P(27, "SENSE2", "SENSE2", "analog", "Sense resistor terminal for bridge 2."),
        P(28, "VBB2", "VBB2", "power", "Load supply, 8 V to 35 V (datasheet operating range).", ["8-35 V"], accepts=[8.0, 35.0]),
        P(29, "PAD", "PAD", "gnd", "Exposed pad for heat sinking. Tie it to the ground plane with the GND pins.")],
       "A4988", "Allegro",
       "A microstepping driver for bipolar stepper motors with a built-in translator: one pulse on STEP is one microstep. Up to 35 V and 2 A per winding. The chip on the Pololu A4988 boards and the RAMPS shields.",
       [["Load supply (VBB)", "8 V to 35 V (datasheet operating range)"], ["Logic supply (VDD)", "3.0 V to 5.5 V (datasheet operating range)"], ["Output", "Up to 35 V and +/-2 A (datasheet description)"], ["Step modes", "Full, 1/2, 1/4, 1/8 and 1/16 (datasheet features)"]],
       ["The bare QFN pin order here is for the ET package. The SOIC-24 (LP) version of the same chip has a different pin numbering.",
        "Do not connect or disconnect a motor while the load supply is on: the inductive spike can damage the outputs.",
        "RESET and SLEEP are active low and the chip does nothing while either is low. Tie RESET to SLEEP and pull both high.",
        "MS1 to MS3 set the microstep size; leaving them open or low gives full-step mode."],
       [S("Allegro A4988 datasheet (PDF, copy hosted by Pololu)", "https://www.pololu.com/file/0J450/a4988_DMOS_microstepping_driver_with_translator.pdf",
          "Pin-out diagram and terminal list table on page 18 (ET 28-pin QFN, rendered: 1 OUT2B, 2 ENABLE, 3 GND, 4 CP1, 5 CP2, 6 VCP, 7 NC, 8 VREG, 9 MS1, 10 MS2, 11 MS3, 12 RESET, 13 ROSC, 14 SLEEP, 15 VDD, 16 STEP, 17 REF, 18 GND, 19 DIR, 20 NC, 21 OUT1B, 22 VBB1, 23 SENSE1, 24 OUT1A, 25 NC, 26 OUT2A, 27 SENSE2, 28 VBB2, PAD), operating ranges, features")],
       "Step the motor", "a4988_step", """
// A4988 on the Uno: STEP on D3, DIR on D2. The motor supply (8 V to 35 V) is separate from the Uno.
// RESET and SLEEP are tied together and held high, MS1-MS3 are low (full step).
const int STEP_PIN = 3;
const int DIR_PIN = 2;

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
}

void stepMotor(int steps, bool dir, int us) {
  digitalWrite(DIR_PIN, dir);
  for (int i = 0; i < steps; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(us);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(us);
  }
}

void loop() {
  stepMotor(200, HIGH, 1000);   // one turn of a 200-step motor
  delay(500);
  stepMotor(200, LOW, 1000);
  delay(500);
}
""", "Two DMOS full bridges, a current regulator and a step translator (Allegro datasheet).", interfaces=("Motor", "Logic"),
       wiring=[W("VDD", "5V"), W("GND1", "GND_1"), W("GND2", "GND_1"), W("PAD", "GND_2"), W("STEP", "D3"), W("DIR", "D2"),
               W("RESET", "5V", True), W("SLEEP", "5V", True), W("ENABLE", "GND_3", True)], logic_v=5.0,
       pkg_label="QFN-28 with exposed pad (ET)", note="Exposed pad is pad 29 in the KiCad footprint and counted as pin 29.")

    # ---------------------------------------------------------------- DRV8825
    ic("drv8825", "DRV8825 stepper motor driver (HTSSOP-28 chip)", "HTSSOP-28",
       [P(1, "CP1", "CP1", "analog", "Charge pump flying capacitor. Connect a 0.01 uF, 50 V capacitor between CP1 and CP2."),
        P(2, "CP2", "CP2", "analog", "Charge pump flying capacitor."),
        P(3, "VCP", "VCP", "analog", "High-side gate drive voltage: a 0.1 uF ceramic capacitor and a 1 Mohm resistor to VM."),
        P(4, "VMA", "VMA", "power", "Bridge A motor supply, 8.2 V to 45 V (datasheet). Join with VMB.", ["8.2-45 V"], accepts=[8.2, 45.0]),
        P(5, "AOUT1", "AOUT1", "analog", "Bridge A output 1. Connect to stepper winding A."),
        P(6, "ISENA", "ISENA", "analog", "Bridge A ground and current sense: connect a sense resistor to ground."),
        P(7, "AOUT2", "AOUT2", "analog", "Bridge A output 2."),
        P(8, "BOUT2", "BOUT2", "analog", "Bridge B output 2."),
        P(9, "ISENB", "ISENB", "analog", "Bridge B ground and current sense: connect a sense resistor to ground."),
        P(10, "BOUT1", "BOUT1", "analog", "Bridge B output 1. Connect to stepper winding B."),
        P(11, "VMB", "VMB", "power", "Bridge B motor supply, 8.2 V to 45 V (datasheet).", ["8.2-45 V"], accepts=[8.2, 45.0]),
        P(12, "AVREF", "AVREF", "analog", "Bridge A current-set reference input. Normally tied with BVREF."),
        P(13, "BVREF", "BVREF", "analog", "Bridge B current-set reference input."),
        P(14, "GND1", "GND", "gnd", "Device ground (pins 14 and 28)."),
        P(15, "V3P3OUT", "V3P3OUT", "analog", "3.3 V regulator output. Bypass with 0.47 uF; it can supply the VREF pins."),
        P(16, "NRESET", "nRESET", "sig_in", "Reset input, active low: initializes the indexer and disables the outputs."),
        P(17, "NSLEEP", "nSLEEP", "sig_in", "Sleep input: high enables the device, low enters low-power sleep."),
        P(18, "NFAULT", "nFAULT", "sig_out", "Fault output, open drain: low on overtemperature or overcurrent. Needs a pull-up."),
        P(19, "DECAY", "DECAY", "sig_in", "Decay mode: low = slow decay, open = mixed decay, high = fast decay."),
        P(20, "DIR", "DIR", "sig_in", "Direction input."),
        P(21, "NENBL", "nENBL", "sig_in", "Enable input, active low: logic high disables the outputs."),
        P(22, "STEP", "STEP", "sig_in", "Step input. A rising edge moves the indexer one step."),
        P(23, "NC", "NC", "nc", "No connect. Leave unconnected."),
        P(24, "MODE0", "MODE0", "sig_in", "Microstep mode 0 (MODE0 to MODE2 select full to 1/32 step)."),
        P(25, "MODE1", "MODE1", "sig_in", "Microstep mode 1."),
        P(26, "MODE2", "MODE2", "sig_in", "Microstep mode 2."),
        P(27, "NHOME", "nHOME", "sig_out", "Home position output, open drain: low at the home state of the step table."),
        P(28, "GND2", "GND", "gnd", "Device ground."),
        P(29, "PPAD", "PowerPAD", "gnd", "Exposed thermal pad. Connect it to ground.")],
       "DRV8825", "TI",
       "A stepper driver with a built-in indexer and 1/32 microstepping, 8.2 V to 45 V and 2.5 A peak per winding. The chip on the DRV8825 breakout boards (the Pololu style, with a pin-compatible footprint to the A4988).",
       [["Motor supply (VMx)", "8.2 V to 45 V (datasheet recommended operating conditions)"], ["Output current", "2.5 A peak per bridge (datasheet features)"], ["Microstepping", "Full to 1/32 step (datasheet features)"]],
       ["The chip has no logic supply pin: its logic runs from an internal regulator, and V3P3OUT is an output you can use as a reference.",
        "nSLEEP and nRESET both need to be high for the driver to run. nENBL must be low.",
        "Setting the current: VREF and the sense resistor set it. This is the chip's pinout; the breakout board adds its own trimpot.",
        "Do not unplug a motor while the supply is on: the inductive spike can damage the outputs."],
       [S("TI DRV8825 datasheet SLVSA73F (PDF)", TI + "drv8825.pdf",
          "Pin Configuration and Functions figure (PWP 28-pin HTSSOP, rendered) and the Pin Functions table with its continuation (pins 1 CP1 to 28 GND, PowerPAD), recommended operating conditions V(VMx) 8.2 V to 45 V, features list")],
       "Step the motor", "drv8825_step", """
// DRV8825 on the Uno: STEP on D3, DIR on D2. The motor supply (8.2 V to 45 V) is separate from the Uno.
// nRESET and nSLEEP are tied high, nENBL low, MODE0-MODE2 low (full step).
const int STEP_PIN = 3;
const int DIR_PIN = 2;

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
}

void stepMotor(int steps, bool dir, int us) {
  digitalWrite(DIR_PIN, dir);
  for (int i = 0; i < steps; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(us);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(us);
  }
}

void loop() {
  stepMotor(200, HIGH, 1000);
  delay(500);
  stepMotor(200, LOW, 1000);
  delay(500);
}
""", "Two DMOS full bridges, a current regulator and a microstepping indexer (TI datasheet).", interfaces=("Motor", "Logic"),
       wiring=[W("GND1", "GND_1"), W("GND2", "GND_1"), W("PPAD", "GND_2"), W("STEP", "D3"), W("DIR", "D2"),
               W("NRESET", "5V", True), W("NSLEEP", "5V", True), W("NENBL", "GND_3", True)], logic_v=5.0,
       pkg_label="HTSSOP-28 (PWP) with PowerPAD", note="The exposed pad is pad 29 in the KiCad footprint and counted as pin 29.")

    # ---------------------------------------------------------------- HX711
    ic("hx711", "HX711 24-bit load cell ADC (SOP-16 chip)", "SOIC-16",
       [P(1, "VSUP", "VSUP", "power", "Regulator supply, 2.7 V to 5.5 V (datasheet pin table).", ["2.7-5.5 V"], accepts=[2.7, 5.5]),
        P(2, "BASE", "BASE", "analog", "Regulator control output. Leave it open when the on-chip regulator is not used."),
        P(3, "AVDD", "AVDD", "power", "Analog supply, 2.6 V to 5.5 V (datasheet pin table).", ["2.6-5.5 V"], accepts=[2.6, 5.5]),
        P(4, "VFB", "VFB", "analog", "Regulator control input. Connect to AGND when the regulator is not used."),
        P(5, "AGND", "AGND", "gnd", "Analog ground."),
        P(6, "VBG", "VBG", "analog", "Reference bypass output."),
        P(7, "INNA", "INA-", "analog", "Channel A negative input. Gain 128 or 64."),
        P(8, "INPA", "INA+", "analog", "Channel A positive input."),
        P(9, "INNB", "INB-", "analog", "Channel B negative input. Fixed gain 32."),
        P(10, "INPB", "INB+", "analog", "Channel B positive input."),
        P(11, "PDSCK", "PD_SCK", "sig_in", "Power-down control (high active) and the serial clock input."),
        P(12, "DOUT", "DOUT", "sig_out", "Serial data output. Goes low when a conversion is ready.", drives_v="vcc"),
        P(13, "XO", "XO", "io", "Crystal I/O. Leave it open when the internal oscillator is used."),
        P(14, "XI", "XI", "sig_in", "Crystal I/O and external clock input. Tie to ground to use the internal oscillator."),
        P(15, "RATE", "RATE", "sig_in", "Output data rate control: 0 gives 10 Hz, 1 gives 80 Hz (datasheet pin table)."),
        P(16, "DVDD", "DVDD", "power", "Digital supply, 2.6 V to 5.5 V (datasheet pin table). Use the same supply as the microcontroller.", ["2.6-5.5 V"], accepts=[2.6, 5.5])],
       "HX711", "Avia",
       "A 24-bit ADC with a programmable-gain amplifier built for load cells and weigh scales. It has no registers: you read it by clocking PD_SCK and reading DOUT. The chip on the HX711 breakout boards.",
       [["Supply", "2.6 V to 5.5 V (datasheet features)"], ["Resolution", "24 bit"], ["Gain", "128 or 64 on channel A, 32 on channel B (datasheet features)"], ["Data rate", "10 SPS or 80 SPS, selected by RATE (datasheet features)"]],
       ["The interface is not SPI or I2C: DOUT drops low when data is ready, then 24 pulses on PD_SCK shift the data out, and 1 to 3 extra pulses pick the next channel and gain.",
        "Holding PD_SCK high for more than 60 us powers the chip down.",
        "Channel A full scale is only +/-20 mV (gain 128) at a 5 V analog supply: this is a load cell amplifier, not a general ADC.",
        "XI tied to ground selects the on-chip oscillator (datasheet clock source options)."],
       [S("Avia HX711 datasheet (PDF, copy hosted by SparkFun)", "https://cdn.sparkfun.com/datasheets/Sensors/ForceFlex/hx711_english.pdf",
          "Page 2: SOP-16L pin drawing and Table 1 pin description (rendered: 1 VSUP, 2 BASE, 3 AVDD, 4 VFB, 5 AGND, 6 VBG, 7 INA-, 8 INA+, 9 INB-, 10 INB+, 11 PD_SCK, 12 DOUT, 13 XO, 14 XI, 15 RATE, 16 DVDD); features list")],
       "Read the raw count", "hx711_read", """
// HX711 on the Uno: DOUT on D2, PD_SCK on D3. Bit-banged read of channel A at gain 128 (25th pulse).
const int DOUT_PIN = 2;
const int SCK_PIN = 3;

long readRaw() {
  while (digitalRead(DOUT_PIN) == HIGH) {}   // DOUT goes low when a result is ready
  long value = 0;
  for (int i = 0; i < 24; i++) {
    digitalWrite(SCK_PIN, HIGH);
    delayMicroseconds(1);
    value = (value << 1) | digitalRead(DOUT_PIN);
    digitalWrite(SCK_PIN, LOW);
    delayMicroseconds(1);
  }
  digitalWrite(SCK_PIN, HIGH);               // 25th pulse: next conversion is channel A, gain 128
  delayMicroseconds(1);
  digitalWrite(SCK_PIN, LOW);
  if (value & 0x800000) value |= 0xFF000000; // sign-extend the 24-bit two's complement value
  return value;
}

void setup() {
  Serial.begin(9600);
  pinMode(DOUT_PIN, INPUT);
  pinMode(SCK_PIN, OUTPUT);
  digitalWrite(SCK_PIN, LOW);
}

void loop() {
  Serial.println(readRaw());
  delay(200);
}
""", "Low-noise programmable-gain amplifier feeding a 24-bit sigma-delta ADC (Avia datasheet).", interfaces=("Analog", "Logic"),
       wiring=[W("VSUP", "5V"), W("AVDD", "5V"), W("DVDD", "5V"), W("AGND", "GND_1"), W("XI", "GND_2", True), W("RATE", "GND_3", True),
               W("DOUT", "D2"), W("PDSCK", "D3")], logic_v=5.0,
       pkg_label="SOP-16L",
       note="The KiCad SOIC-16 3.9 x 9.9 mm footprint is used for the SOP-16L package (narrow-body, 1.27 mm pitch).")


if __name__ == "__main__":
    batch7()
