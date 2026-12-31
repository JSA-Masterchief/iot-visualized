"""Batch: SparkFun power, motor, current and RS-485 boards (sparkfun4 group, second run, round 15): ProDriver stepper driver,
buck-boost converter, USB-C power delivery board, RS-485 transceiver, two ACS723 current sensors, TEMT6000 light sensor,
two 5 V buck regulators.

    python batch_sparkfun_13.py <folder with <product id>.brd files>

Same method as batch_sparkfun_7.py. Where the silkscreen is garbled the pad names come from the net names in SparkFun's own
Eagle schematic (.sch) at the same commit as the .brd, and are written with '=' so the reader does not match them against silkscreen text.
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401
from common import UNO

EG.update({
    16836: ("SparkFun_ProDriver_TC78H670FTG", "fdb838258660af9c383c6d4891626c59fbfcd573", "Hardware/SparkFun_ProDriver_TC78H670FTG.brd"),
    15208: ("Buck-Boost", "977d85b82b2e424d27c7dbc94ec67f9917fcc6e6", "Hardware/SparkFun_Buck-Boost.brd"),
    15801: ("Power_Delivery_Board-USB-C", "42134985243912d4803d1ff985458e44d11f1ee0", "Hardware/SparkFun_STUSB4500_USB-PD.brd"),
    10124: ("RS-485_Breakout", "08f1d60e6739cf89f001febbcf19147ea7988cf7", "Hardware/RS485_Breakout.brd"),
    13679: ("Current_Sensor_Breakout-ACS723", "3778a458eb5a48f8fab10be27c9621891a34d2aa", "Hardware/SparkFun_ACS723_Current_Sensor_Breakout.brd"),
    14544: ("Current_Sensor_Breakout-ACS723-Low_Current", "c62d3ea9b7b65640b8cddc8e674154a8a5e71b63", "Hardware/ACS723_Low_Current_Sensor.brd"),
    8688: ("Ambient_Light_Sensor_Breakout-TEMT6000", "e330459795e7a05b63107fdf66340e42b33b1c33", "Hardware/SparkFun_TEMT6000_Breakout-v12.brd"),
    21255: ("SparkFun_Buck_Regulator_AP63357DV-7", "2daeae4799b416ed27fc1dfa3123d6cc68747f38", "Hardware/Buck5V/SparkFun_Buck_Regulator_AP63357DV-7_Buck5V.brd"),
    21256: ("SparkFun_Buck_Regulator_AP63357DV-7", "2daeae4799b416ed27fc1dfa3123d6cc68747f38", "Hardware/BabyBuck5V/SparkFun_Buck_Regulator_AP63357DV-7_BabyBuck5V.brd"),
})

PRODRIVER_SKETCH = """
// SparkFun ProDriver (TC78H670FTG): step a motor in clock-in mode, no library.
// Wiring: MODE2 (CLK) -> D2, MODE3 (CW-CCW) -> D3, STBY -> D4, EN -> D5, GND -> GND.
// Motor supply (VM) 3.3 V to 16 V from its own supply with a common ground. Set the current limit with the on-board pot first.
// The chip picks clock-in mode from the MODE pins when STBY is released: any state except all four LOW (datasheet section 7).
// MODE0 and MODE1 are pulled up on the board, so they are left alone here.

const int CLK = 2;
const int DIR = 3;
const int STBY = 4;
const int EN = 5;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(DIR, OUTPUT);
  pinMode(STBY, OUTPUT);
  pinMode(EN, OUTPUT);
  digitalWrite(STBY, LOW);        // standby: motor released
  digitalWrite(EN, LOW);
  digitalWrite(CLK, HIGH);        // MODE2 high, MODE3 high: not all low, so clock-in mode
  digitalWrite(DIR, HIGH);        // MODE3 is the direction pin in this mode: high = clockwise
  delay(10);
  digitalWrite(STBY, HIGH);       // release standby: the mode is read now
  delay(10);
  digitalWrite(EN, HIGH);         // motor outputs on
}

void step() {
  digitalWrite(CLK, LOW);
  delayMicroseconds(500);
  digitalWrite(CLK, HIGH);        // the rising edge moves the motor one step
  delayMicroseconds(500);
}

void loop() {
  digitalWrite(DIR, HIGH);
  for (int i = 0; i < 200; i++) step();
  delay(500);
  digitalWrite(DIR, LOW);
  for (int i = 0; i < 200; i++) step();
  delay(500);
}
"""

BUCKBOOST_SKETCH = """
// SparkFun Buck-Boost (TPS63070): turn the output on and off with EN and watch PG, no library.
// Wiring: EN -> D3, PG -> D2, GND -> GND. Power the board's VIN from 3 V to 16 V first.
// EN is pulled up to VIN by a 10 kOhm resistor on the board (guide), so this sketch never drives it high:
// it pulls it low to switch the output off, and lets go of it to switch the output on.
// PG is an open-drain output (guide), so it needs a pull-up: the Uno's internal one is used here.

const int EN = 3;
const int PG = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PG, INPUT_PULLUP);
}

void loop() {
  pinMode(EN, OUTPUT);
  digitalWrite(EN, LOW);          // output off
  delay(2000);
  pinMode(EN, INPUT);             // let the board's pull-up enable the output
  delay(500);
  Serial.print("power good: ");
  Serial.println(digitalRead(PG) ? "yes" : "no");
  delay(2000);
}
"""

RS485_SKETCH = """
// SparkFun RS-485 breakout (SP3485): send a line of text on the A/B pair, no library.
// Wiring: 3-5V -> 3V3, GND -> GND, RX-I -> D3 (this sketch's TX), TX-O -> D2 (this sketch's RX), RTS -> D4.
// RX-I feeds the chip's driver input (DI) and TX-O is its receiver output (RO). RTS drives DE and /RE together:
// high = transmit, low = receive.

#include <SoftwareSerial.h>

SoftwareSerial rs485(2, 3);       // RX = D2 (from TX-O), TX = D3 (to RX-I)
const int RTS = 4;

void setup() {
  pinMode(RTS, OUTPUT);
  digitalWrite(RTS, LOW);         // listen by default
  rs485.begin(9600);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RTS, HIGH);        // transmit
  rs485.println("hello from the Uno");
  rs485.flush();                  // wait until the last bit has left
  digitalWrite(RTS, LOW);         // back to listening
  unsigned long t = millis();
  while (millis() - t < 1000) {
    if (rs485.available()) Serial.write(rs485.read());
  }
}
"""

ACS723_SKETCH = """
// SparkFun ACS723 current sensor: turn the analog output into amps, no library.
// Wiring: VCC -> 5V, GND -> GND, VOUT -> A0. The sensed current goes through the IP+ and IP- pads, NOT through the Uno.
// At 5 V the output sits at half the supply (2.5 V) with no current and changes by 400 mV per amp (datasheet, 05AB part).
// The board's reading is ratiometric, so a different supply voltage shifts both numbers.

const int SENSE = A0;
const float VCC = 5.0;
const float SENS = 0.400;         // volts per amp

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(SENSE) * VCC / 1023.0;
  float amps = (v - VCC / 2.0) / SENS;
  Serial.print(v, 3);
  Serial.print(" V   ");
  Serial.print(amps, 2);
  Serial.println(" A");
  delay(200);
}
"""

ACS723LC_SKETCH = """
// SparkFun ACS723 Low Current sensor: read the amplified analog output, no library.
// Wiring: VCC -> 5V, GND -> GND, VO -> A0. The sensed current goes through the IP+ and IP- pads, NOT through the Uno.
// The on-board op amp has a Vref pot (zero level) and a gain pot (sensitivity). Set Vref with NO current flowing, then
// measure a known current and work out your volts per amp from the two readings.

const int SENSE = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(SENSE) * 5.0 / 1023.0;
  Serial.print(v, 3);
  Serial.println(" V   (subtract your zero-current reading, divide by your volts per amp)");
  delay(300);
}
"""

TEMT_SKETCH = """
// SparkFun TEMT6000 ambient light sensor: read how bright it is, no library.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0.
// SIG is a voltage divider with the phototransistor: more light means a higher voltage.

const int SIG = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(SIG);      // 0 to 1023
  Serial.print("light: ");
  Serial.print(raw);
  Serial.print("  (");
  Serial.print(raw * 5.0 / 1023.0, 2);
  Serial.println(" V)");
  delay(300);
}
"""

BUCK_SKETCH = """
// SparkFun 5 V buck regulator (AP63357): switch the 5 V output with the EN pin, no library.
// Wiring: EN -> D2, GND -> GND. Power the board's VIN from 6 V to 32 V; do NOT power the Uno from the board's 5 V while it is
// also on USB (two supplies fight).
// On this board the EN pin is already set by a divider from VIN (guide), so the output is on by default.
// This sketch pulls it low to switch the output off, and lets go to switch it on.

const int EN = 2;

void setup() {
  pinMode(EN, INPUT);             // let the board's divider enable the output
}

void loop() {
  pinMode(EN, OUTPUT);
  digitalWrite(EN, LOW);          // output off
  delay(3000);
  pinMode(EN, INPUT);             // output on
  delay(3000);
}
"""


def run():
    # ------------------------------------------------------------ 1. ProDriver
    bd(16836, "sparkfun-prodriver-tc78h670ftg", "ProDriver stepper driver TC78H670FTG (SparkFun)", "TC78H670",
       "A bipolar stepper motor driver board with microstepping down to 1/128 of a step. You can move it with a plain clock pulse per step, or set phase, torque and current limit with serial commands.",
       [["Motor supply", "3.3 V to 16 V, at least 2 A available (guide)"], ["Output current", "2.0 A maximum (guide)"], ["Step size", "full step down to 1/128 step (guide)"],
        ["Clock-in rate", "up to 400 kHz (guide)"], ["Serial clock", "1 MHz to 15 MHz (guide)"], ["Current limit", "Iout(max) = 1.1 x Vref, Vref 0 to 1.8 V, set by a 10 kOhm pot (guide)"],
        ["Control inputs", "3.3 V or 5 V logic, 5.5 V maximum (guide)"]],
       ["Do not connect or disconnect the motor while the board is powered: the guide says it can damage the driver chip.",
        "The control mode is chosen when STBY is released: all four MODE pins low gives serial mode, any other state gives clock-in mode (datasheet). The board pulls the MODE pins up to 3.3 V, so clock-in mode is the default.",
        "EN and ERR are two pins on the board, but the same pin on the chip. Drive EN as an input and read ERR, and do not hold EN against an error flag (guide).",
        "The 3V3 pin is the output of a small regulator fed from the motor supply. It sets the logic level of the pulled-up pins; do not use it as a power source (guide)."],
       [("J6", ["=VREF@VREF", "=3V3@3V3", "=MODE3@MODE3", "=MODE2@MODE2", "=MODE1@MODE1", "=MODE0@MODE0", "=EN@EN", "=ERR@ERR", "=STBY@STBY", "=GND@GND"]),
        ("J8", ["=B+@B_P", "=B-@B_N", "=A-@A_N", "=A+@A_P"]), ("J3", ["=GND PWR@GND_PWR", "=VM@VM"])],
       {"VREF": ("analog", "Current threshold reference: connected to the 10 kOhm pot that sets the maximum coil current, Iout(max) = 1.1 x Vref, Vref 0 to 1.8 V (guide). Leave it unconnected unless you know what you are doing."),
        "3V3": ("power", "3.3 V from the board's regulator, powered by the motor supply (guide). It supplies the pull-ups and the VREF divider; it is an output, not a supply input.", {"volts": 3.3}),
        "MODE3": ("sig_in", "MODE3 / CW-CCW. In clock-in mode this is the direction: low is counter-clockwise, high is clockwise (guide). Serial mode does not use it."),
        "MODE2": ("sig_in", "MODE2 / CLK / S_CLK. In clock-in mode this is the step clock: each rising edge moves one step (guide). In serial mode it is the serial clock."),
        "MODE1": ("sig_in", "MODE1 / SET_EN / LATCH. In serial mode it is the latch that ends a command; in clock-in mode it enables step-size changes (guide). Pulled high on the board."),
        "MODE0": ("sig_in", "MODE0 / UP-DW / S_DATA. In serial mode it is the serial data input; in clock-in mode it moves the step size up or down (guide). Pulled high on the board."),
        "EN": ("sig_in", "Enable (clock-in mode): high turns the motor outputs on, low switches all of them off (guide). It shares one chip pin with ERR."),
        "ERR": ("sig_out", "Error flag: pulled low when thermal shutdown, over-current or an open motor load is detected; otherwise it follows the EN level (guide).", {"drives_v": 3.3}),
        "STBY": ("sig_in", "Standby: low puts the driver in standby and releases the motor; the rising edge reads the MODE pins to choose the control method (guide)."),
        "B+": ("lead", "Motor coil B, positive end (net OUT_B+). Connect one coil of a bipolar stepper between B+ and B-."),
        "B-": ("lead", "Motor coil B, negative end (net OUT_B-)."),
        "A-": ("lead", "Motor coil A, negative end (net OUT_A-)."),
        "A+": ("lead", "Motor coil A, positive end (net OUT_A+). Connect the other coil between A+ and A-."),
        "GND PWR": ("gnd", "Ground next to the motor supply pin (net GND)."),
        "VM": ("power", "Motor power supply in (net RAW on the schematic, label VM): 3.3 V to 16 V, at least 2 A available (guide).", {"accepts": [3.3, 16.0]})},
       guide=LEARN + "sparkfun-prodriver-and-mini-stepper-motor-driver-hookup-guide/hardware-overview---prodriver", accepts=(3.3, 16.0), category="module",
       interfaces=("Clock-in step/dir", "Serial (3-wire)"), logic_v=3.3, drives=3.3,
       datasheet=("Toshiba TC78H670FTG datasheet (SparkFun copy)", CDN + "9/9/6/d/1/TC78H670FTG_datasheet.pdf", "control mode selection by the MODE pins, pin functions"),
       extra_sources=[("SparkFun ProDriver Eagle schematic", gh(16836, "Hardware/SparkFun_ProDriver_TC78H670FTG.sch"), "net names of the pads (OUT_A+, OUT_A-, OUT_B+, OUT_B-, RAW, MODE0 to MODE3, EN, !ERR, !STBY, VREF, 3.3V)"),
                      ("SparkFun ProDriver schematic (PDF)", CDN + "a/c/a/a/5/SparkFun_ProDriver_TC78H670FTG_schematic.pdf", "board circuit")],
       wiring=[dict(pin="MODE2", to=f"{UNO}:D2"), dict(pin="MODE3", to=f"{UNO}:D3"), dict(pin="STBY", to=f"{UNO}:D4"),
               dict(pin="EN", to=f"{UNO}:D5"), dict(pin="GND", to=f"{UNO}:GND_1")],
       sketch=PRODRIVER_SKETCH, sketch_name="clock_in_step", code_title="Step a motor in clock-in mode", max_input_v=5.5,
       chip_text="The TC78H670FTG from Toshiba: a two-phase bipolar stepping motor driver with a built-in clock-in decoder and a serial command mode (guide).",
       guide_used_for="power, the pin table, control pins and the chip's characteristics (the hardware overview page of the hookup guide)",
       note="Only the 0.1 inch through-hole pins are modelled (J6, J8 and J3). The four latch terminals carry the same signals and are drawn as plain parts. The J3 power pins are shown with the board's own labels (GND, VM).")

    # ------------------------------------------------------------ 2. Buck-Boost
    bd(15208, "sparkfun-buck-boost-tps63070", "Buck-Boost converter TPS63070 (SparkFun)", "TPS63070",
       "A switching converter that makes a steady 3.3 V, 5 V or custom voltage from an input that can be above or below it, with enable, power-save and power-good pins.",
       [["Input voltage", "3 V to 16 V (product page)"], ["Output voltage", "2.5 V to 9 V, three positions: 3.3 V, 5 V or custom (product page)"], ["Efficiency", "up to 95% (product page)"],
        ["Die temperature", "-40 to +125 C (product page)"], ["Feedback resistor", "68.1 kOhm fixed, the switch picks the second one (guide)"]],
       ["The output voltage is set by a three-position switch on the back (3.3 V, 5 V or CUST). Check it before you connect a load. The output pins in this model show 5 V, which is only one of the switch positions.",
        "Maximum output current depends on the input voltage and the chip gets hot under load (guide); check the guide's graph before you draw more than a small current.",
        "EN is pulled up to VIN through 10 kOhm and PS is pulled up through 10 kOhm (guide). Do not drive them from a pin that is higher than VIN.",
        "PG is an open-drain output (guide): it needs a pull-up, and it is low when the output is not in regulation."],
       [("J3", ["VOUT", "PG", "GND", "PS", "GND", "EN", "VIN"]), ("J4", ["=VIN IN@VIN_IN", "=GND IN@GND_IN"]), ("J1", ["=GND OUT@GND_OUT", "=VOUT OUT@VOUT_OUT"])],
       {"VOUT": ("power", "Output pin of the converter, on the control header (schematic net VOUT). The voltage is set by the switch on the back: 3.3 V, 5 V or a custom value from 2.5 V to 9 V (product page).", {"volts": 5}),
        "PG": ("sig_out", "Power good: open-drain output (guide).", {"drives_v": 0}),
        "GND": ("gnd", "Ground. The guide says it can also be used to set an I/O pin low."),
        "PS": ("sig_in", "Power save: pull low for forced PWM, pull high for power-save mode (guide). Pulled up to VIN by 10 kOhm."),
        "EN": ("sig_in", "Enable: pull high to enable the converter, low to disable it (guide). Pulled up to VIN by 10 kOhm."),
        "VIN": ("power", "Supply input of the power stage (guide); also usable to pass the input power on to the rest of the project.", {"accepts": [3.0, 16.0]}),
        "VIN IN": ("power", "Screw terminal power input (schematic net VIN): 3 V to 16 V (product page).", {"accepts": [3.0, 16.0]}),
        "GND IN": ("gnd", "Screw terminal ground on the input side (schematic net GND)."),
        "GND OUT": ("gnd", "Screw terminal ground on the output side (schematic net GND)."),
        "VOUT OUT": ("power", "Screw terminal output (schematic net VOUT): the voltage set by the switch (3.3 V, 5 V or custom).", {"volts": 5})},
       guide=LEARN + "buck-boost-hookup-guide", accepts=(3.0, 16.0), category="power",
       interfaces=("DC power",), logic_v=5.0, drives=0,
       datasheet=("TI TPS63070 datasheet (SparkFun copy)", CDN + "e/4/a/1/4/TPS63070_DataSheet.pdf", "the converter chip"),
       extra_sources=[("SparkFun Buck-Boost Eagle schematic", gh(15208, "Hardware/SparkFun_Buck-Boost.sch"), "net names of the screw terminals (VIN, GND, VOUT)"),
                      ("SparkFun Buck-Boost schematic (PDF)", CDN + "4/b/1/e/9/SparkFun_Buck-Boost_Schematic.pdf", "board circuit")],
       wiring=[dict(pin="EN", to=f"{UNO}:D3"), dict(pin="PG", to=f"{UNO}:D2"), dict(pin="GND", to=f"{UNO}:GND_1")],
       sketch=BUCKBOOST_SKETCH, sketch_name="enable_and_pg", code_title="Switch the output with EN and read PG",
       chip_text="The TPS63070 from Texas Instruments: a buck-boost converter that steps the voltage up or down (guide).",
       note="The control header J3 and the two screw terminals J4 and J1 are modelled; the output select switch is drawn as a simple part.")

    # ------------------------------------------------------------ 3. Power Delivery board
    bd(15801, "sparkfun-power-delivery-stusb4500", "Power Delivery board STUSB4500 (SparkFun Qwiic)", "STUSB4500",
       "A USB-C sink board that negotiates a higher voltage (5 V to 20 V) from a USB power-delivery adapter and passes it to your project on the VSNK pin, with Qwiic I2C to set the voltages.",
       [["Input and output voltage", "5 V to 20 V (product page)"], ["Output current", "up to 5 A (product page)"], ["Profiles", "three configurable power profiles (product page)"],
        ["I2C address", "0x28 default; 0x29, 0x2A, 0x2B with the ADDR0/ADDR1 jumpers (guide)"], ["Logic supply (VDD)", "3.0 V to 5.5 V, optional (guide)"],
        ["Chip", "USB Type-C rev 1.2 and USB PD rev 2.0 sink controller (product page)"]],
       ["The board powers its own chip from USB. The Qwiic 3.3 V is only needed if you want to change the settings without a USB adapter plugged in (guide).",
        "The profile (voltage, current) is stored in the chip's memory and stays after power loss, so you only need I2C to change it (guide). PDO1 is fixed at 5 V.",
        "Check what voltage the adapter advertises before you set a profile: the controller tries the next profile if the adapter cannot meet one (guide).",
        "VSNK is switched on only after a successful negotiation. A wrong profile, such as 20 V, goes straight to your circuit: do not connect a 5 V project to it until you are sure (guide)."],
       [("J3", ["SCL", "SDA", "VDD", "GND", "=PDO2@PDO2", "=PDO3@PDO3"]), ("J7", ["VIN", "GND", "D-", "D+", "=ALERT@ALERT", "RESET", "=GPIO@GPIO"]),
        ("J5", ["=VSNK@VSNK", "=GND SNK@GND_SNK"])],
       {"SCL": ("sig_in", "I2C clock input (guide)."),
        "VDD": ("power", "Optional logic power input, 3.0 V to 5.5 V (guide). The Qwiic 3.3 V connects here.", {"accepts": [3.0, 5.5]}),
        "PDO2": ("sig_out", "Power contract flag for PDO2: active-low open-drain output (guide).", {"drives_v": 0}),
        "PDO3": ("sig_out", "Power contract flag for PDO3: active-low open-drain output (guide).", {"drives_v": 0}),
        "VIN": ("power", "Input power, connected to VBUS on the Type-C connector (guide). 5 V to 20 V from the adapter.", {"accepts": [5.0, 20.0]}),
        "D-": ("io", "USB 2.0 differential data pair, negative (guide)."),
        "D+": ("io", "USB 2.0 differential data pair, positive (guide)."),
        "ALERT": ("sig_out", "I2C interrupt, active-low open drain (guide).", {"drives_v": 0}),
        "RESET": ("sig_in", "Reset input, active high (guide)."),
        "GPIO": ("sig_out", "General purpose output, active-low open drain (guide).", {"drives_v": 0}),
        "VSNK": ("power", "Power output, enabled after a successful negotiation (guide). The voltage is the profile you set: 5 V to 20 V.", {"volts": 5}),
        "GND SNK": ("gnd", "Ground beside the VSNK pin (schematic net GND).")},
       guide=LEARN + "power-delivery-board---usb-c-qwiic-hookup-guide", accepts=(3.0, 5.5), category="power", interfaces=("I2C", "USB-C PD"),
       datasheet=("ST STUSB4500 datasheet (SparkFun copy)", CDN + "b/6/e/8/9/DS-15801-STUSB4500.pdf", "the controller: supply range, ADDR pins, VBUS control"),
       extra_sources=[("SparkFun Power Delivery Board Eagle schematic", gh(15801, "Hardware/SparkFun_STUSB4500_USB-PD.sch"), "net names of the pins (SCL, SDA, VDD, GND, POWER_PDO2, POWER_PDO3, VIN, D-, D+, !ALERT, RESET, GPIO, VSNK)"),
                      ("SparkFun Power Delivery board schematic (PDF)", CDN + "9/2/6/8/6/SparkFun_PowerDeliveryBoardSchematic.pdf", "board circuit")],
       expect="Expect 0x28.",
       chip_text="The STUSB4500 from STMicroelectronics: a USB Type-C and power-delivery sink controller (guide).",
       guide_used_for="power, the pin table, address jumpers and power negotiation (the hookup guide)",
       note="The USB-C connector and the two VSNK terminals are drawn as simple boxes. The pad names of J3, J7 and J5 come from the net names in the Eagle schematic and the guide's pin table.")

    # ------------------------------------------------------------ 4. RS-485
    bd(10124, "sparkfun-rs485-sp3485", "RS-485 transceiver breakout SP3485 (SparkFun)", "SP3485",
       "Converts a UART serial stream to RS-485 (a two-wire A and B differential pair that works over long cables) and back, using the SP3485 half-duplex transceiver.",
       [["Chip supply", "+3.3 V single supply (SP3485 datasheet)"], ["Data rate", "up to 10 Mbps (SP3485 datasheet)"], ["Bus size", "up to 32 transceivers on the bus (SP3485 datasheet)"],
        ["Common-mode range", "-7 V to +12 V (SP3485 datasheet)"]],
       ["The chip is a 3.3 V part: its datasheet gives a single +3.3 V supply, and it says its inputs work with 5.0 V logic. SparkFun's silkscreen on the supply pin says 3-5V, so check the product page before you feed it 5 V.",
        "It is half-duplex: one pair carries data both ways, so RTS (driver and receiver enable) must be high only while you transmit.",
        "RS-485 needs a 120 Ohm termination at each end of a long bus. This board does not have one switched in beyond its resistors, so add your own for long runs.",
        "The RX-I and TX-O names are the transceiver's inputs and outputs, not your microcontroller's: RX-I is the data into the driver (connect your TX), TX-O is the data out of the receiver (connect your RX)."],
       [("JP9", ["3-5V@VCC", "RX-I@RX_I", "TX-O@TX_O", "RTS", "GND"]), ("JP3", ["G@G", "A", "B"])],
       {"3-5V": ("power", "Supply for the SP3485. The silkscreen says 3-5V; the SP3485 datasheet gives +3.3 V (plus or minus 5 percent). Use 3.3 V.", {"accepts": [3.1, 3.5]}),
        "RX-I": ("sig_in", "Data into the driver (schematic net RX-I goes to DI of the SP3485). Connect your microcontroller's TX here."),
        "TX-O": ("sig_out", "Data out of the receiver (schematic net TX-O goes to RO of the SP3485). Connect your microcontroller's RX here.", {"drives_v": "vcc"}),
        "RTS": ("sig_in", "Request to send: drives the DE and /RE pins of the SP3485 together (schematic). High enables the driver, low enables the receiver."),
        "G": ("gnd", "Ground of the bus connection (net GND). Often joined to the other end's ground."),
        "A": ("io", "RS-485 line A, non-inverting (schematic net A, the SP3485 pin A)."),
        "B": ("io", "RS-485 line B, inverting (schematic net B, the SP3485 pin B).")},
       guide=None, accepts=(3.1, 3.5), category="module", interfaces=("UART", "RS-485"), logic_v=3.3, drives=3.3,
       datasheet=("Sipex SP3481/SP3485 datasheet (SparkFun copy)", "http://www.sparkfun.com/datasheets/Components/General/sp3485CN-LTR.pdf", "supply, data rate, bus size, receiver and driver pins"),
       extra_sources=[("SparkFun RS-485 Eagle schematic", gh(10124, "Hardware/RS485_Breakout.sch"), "net names of the headers (VCC, RX-I, TX-O, RTS, GND, A, B)")],
       wiring=[dict(pin="VCC", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="RX_I", to=f"{UNO}:D3"),
               dict(pin="TX_O", to=f"{UNO}:D2"), dict(pin="RTS", to=f"{UNO}:D4")],
       sketch=RS485_SKETCH, sketch_name="send_text", code_title="Send text on an RS-485 bus", max_input_v=5.0,
       chip_text="The SP3485 from Sipex (now MaxLinear): a +3.3 V half-duplex RS-485 and RS-422 transceiver (datasheet).",
       note="The JP9 header and the JP3 3-pin header are modelled. The screw terminal and RJ45 carry the same A, B and G signals and are not repeated.")

    # ------------------------------------------------------------ 5. ACS723
    bd(13679, "sparkfun-acs723-current-sensor", "ACS723 current sensor breakout (SparkFun)", "ACS723",
       "Measures AC or DC current up to 5 A with a Hall-effect chip, so the circuit you measure stays electrically separate from your microcontroller. The output is an analog voltage.",
       [["Current range", "up to 5 A, AC or DC (product page)"], ["Sensitivity", "400 mV per amp, 05AB version (ACS723 datasheet)"], ["Supply", "4.5 V to 5.5 V single supply (ACS723 datasheet)"],
        ["Bandwidth", "20 kHz default, 80 kHz with the JP1 jumper closed (product page)"], ["Conductor resistance", "1.2 mOhm (product page)"], ["Chip isolation", "2.4 kV RMS (product page)"]],
       ["The chip is isolated to 2.4 kV RMS, but the board is not designed for such voltage (product page safety note). Do not use it on mains without proper insulation and enclosure.",
        "The SparkFun product page lists 185 mV/A in its feature list and 400 mV/A in its overview; the ACS723 datasheet gives 400 mV/A for the 05AB part on this board. Calibrate it against a known current.",
        "The output sits at half the supply with no current and goes up or down for current in either direction. The reading is ratiometric: change the supply voltage and the zero level moves.",
        "The sensed current flows through the IP+ and IP- pads, not through the Uno. Wire them in series with the load."],
       [("J1", ["VCC", "VOUT", "GND"]), ("J3", ["=IP-@IP_N", "=IP+@IP_P"])],
       {"VCC": ("power", "5 V supply in: the ACS723 datasheet gives 4.5 V to 5.5 V.", {"accepts": [4.5, 5.5]}),
        "VOUT": ("analog", "Analog output (schematic net VOUT): about half the supply at zero current, changing 400 mV per amp (datasheet)."),
        "IP-": ("lead", "Current input pad IP- (schematic): the sensed current leaves here. Wire it in series with the load."),
        "IP+": ("lead", "Current input pad IP+ (schematic): the sensed current enters here. Wire it in series with the load.")},
       guide=LEARN + "current-sensor-breakout-acs723-hookup-guide", accepts=(4.5, 5.5), category="sensor", interfaces=("Analog",), logic_v=5.0, drives=5.0,
       datasheet=("Allegro ACS723 datasheet (SparkFun copy)", CDN + "d/0/0/5/e/ACS723-Datasheet.pdf", "supply, sensitivity, bandwidth pin"),
       extra_sources=[("SparkFun ACS723 Eagle schematic", gh(13679, "Hardware/SparkFun_ACS723_Current_Sensor_Breakout.sch"), "net names of the pads (VCC, VOUT, GND, IP+, IP-)"),
                      ("SparkFun ACS723 schematic (PDF)", CDN + "c/f/4/a/1/SparkFun_ACS723_Current_Sensor_Breakout.pdf", "board circuit")],
       wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="VOUT", to=f"{UNO}:A0")],
       sketch=ACS723_SKETCH, sketch_name="read_amps", code_title="Read current in amps",
       chip_text="The ACS723 from Allegro: a Hall-effect current sensor with an isolated current path and an analog output (product page).",
       note="The 2-pad IP+/IP- screw-terminal pads are drawn as pads; the standoff soldering points J2 and J4 carry the same current and are not modelled as pins.")

    # ------------------------------------------------------------ 6. ACS723 Low Current
    bd(14544, "sparkfun-acs723-low-current", "ACS723 low current sensor breakout (SparkFun)", "ACS723",
       "The ACS723 Hall-effect current sensor with an op amp after it, so you can raise the gain and measure currents as small as 10 mA as well as up to 5 A, as an analog voltage.",
       [["Current range", "10 mA to 5 A (product page)"], ["Amplifier gain", "2.2 to 22 V/V, set by a pot (product page)"], ["Supply", "4.5 V to 5.5 V single supply (ACS723 datasheet)"],
        ["Bandwidth", "20 kHz default, 80 kHz with the JP1 jumper closed (product page)"], ["Chip isolation", "2.4 kV RMS (product page)"]],
       ["Two pots set the output: Vref sets the zero level and the gain pot sets the sensitivity. Set Vref with no current flowing, then calibrate the gain with a known current (guide).",
        "With a high gain a large current clips the output at 0 V or 5 V (guide).",
        "The chip is isolated to 2.4 kV RMS, but the board is not designed for such voltage (product page). Keep mains away from it.",
        "The sensed current goes through the IP+ and IP- pads, not through the Uno. Wire them in series with the load."],
       [("JP3", ["VCC", "VO", "GND"]), ("J3", ["=IP-@IP_N", "=IP+@IP_P"])],
       {"VCC": ("power", "5 V supply in: the ACS723 datasheet gives 4.5 V to 5.5 V. The schematic net is named 5V.", {"accepts": [4.5, 5.5]}),
        "VO": ("analog", "Amplified analog output (schematic net VO). Zero-current level is set by the Vref pot, sensitivity by the gain pot (guide)."),
        "IP-": ("lead", "Current input pad IP- (schematic): wire it in series with the load."),
        "IP+": ("lead", "Current input pad IP+ (schematic): wire it in series with the load.")},
       guide=LEARN + "current-sensor-breakout-acs723-hookup-guide", accepts=(4.5, 5.5), category="sensor", interfaces=("Analog",), logic_v=5.0, drives=5.0,
       datasheet=("Allegro ACS723 datasheet (SparkFun copy)", CDN + "d/0/0/5/e/ACS723-Datasheet.pdf", "supply, sensitivity, bandwidth pin"),
       extra_sources=[("SparkFun ACS723 Low Current Eagle schematic", gh(14544, "Hardware/ACS723_Low_Current_Sensor.sch"), "net names of the pads (5V, VO, GND, IP+, IP-)"),
                      ("SparkFun ACS723 Low Current schematic (PDF)", CDN + "2/3/c/8/7/ACS723_Low_Current_Sensor.pdf", "board circuit")],
       wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="VO", to=f"{UNO}:A0")],
       sketch=ACS723LC_SKETCH, sketch_name="read_output", code_title="Read the amplified output",
       chip_text="The ACS723 from Allegro: a Hall-effect current sensor, followed on this board by an op amp with a gain pot and a Vref pot (guide).",
       note="The two pots are drawn as simple boxes.")

    # ------------------------------------------------------------ 7. TEMT6000
    bd(8688, "sparkfun-temt6000-light", "TEMT6000 ambient light sensor breakout (SparkFun)", "TEMT6000",
       "A small ambient light sensor board whose phototransistor reacts to light about the way the eye does, giving an analog voltage that goes up with brightness.",
       [["Spectral bandwidth", "440 nm to 800 nm (product page)"], ["Peak sensitivity", "570 nm (Vishay datasheet)"], ["Supply", "works at 3.3 V and 5 V; VCC should not exceed 6 V (product page)"],
        ["Board", "1 cm x 1 cm (product page)"]],
       ["The output is a voltage from a divider: how much it changes with light depends on the supply voltage and on your ADC, so there is no lux scale until you calibrate it.",
        "Only visible light changes the reading. The guide says infrared and ultraviolet have no effect (390 nm to 700 nm).",
        "VCC should not exceed 6 V (product page). The sensor chip's own collector-emitter limit is 6 V (Vishay datasheet), so do not feed it more.",
        "SIG is an analog output. Read it with analogRead; it is not I2C."],
       [("JP4", ["VCC", "GND", "SIG"])],
       {"VCC": ("power", "Supply in (the collector voltage of the phototransistor): the product page says it works from 3.3 V or 5 V and VCC should not exceed 6 V.", {"accepts": [3.3, 5.5]}),
        "SIG": ("analog", "Analog output from the voltage divider the sensor sits in: more light, higher voltage (guide).")},
       guide=LEARN + "temt6000-ambient-light-sensor-hookup-guide", accepts=(3.3, 5.5), category="sensor", interfaces=("Analog",), logic_v=5.0, drives=5.0,
       datasheet=("Vishay TEMT6000 datasheet (SparkFun copy)", CDN + "learn_tutorials/2/5/9/temt6000.pdf", "peak sensitivity, collector-emitter voltage"),
       wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIG", to=f"{UNO}:A0")],
       sketch=TEMT_SKETCH, sketch_name="read_light", code_title="Read the light level",
       chip_text="The TEMT6000 from Vishay: a small surface-mount NPN phototransistor tuned to visible light (product page).",
       note="The sensor is a very small part and is drawn as a box.")

    # ------------------------------------------------------------ 8/9. Buck regulators
    for pid, cid, nm, rows, pins_note, extra in (
            (21255, "sparkfun-buck-5v-ap63357", "Buck regulator breakout 5 V AP63357 (SparkFun)",
             [("J2", ["=EN@EN", "=VIN@VIN", "=GND@GND", "=GND 2@GND_2", "=5V@V5"])],
             "The 5-pin PTH header (J2) is modelled. The 4-pin screw terminal J1 carries VIN, GND, GND and 5V in parallel with it, and the barrel jack slots are not modelled.",
             "The full-size board has a screw terminal, a power LED, and slots for a barrel jack (input only); the guide says the barrel jack and screw terminal are not on the BabyBuck."),
            (21256, "sparkfun-babybuck-5v-ap63357", "BabyBuck regulator breakout 5 V AP63357 (SparkFun)",
             [("J1", ["=EN@EN", "=VIN@VIN", "=GND@GND", "=5V@V5"])],
             "The 4-pin PTH header (J1) is modelled.",
             "The BabyBuck is the minimal board: four pins, no power LED, no screw terminal (product page).")):
        bd(pid, cid, nm, "AP63357",
           "A switching step-down regulator that turns 6 V to 32 V into a steady 5 V at up to about 3 A, with an enable pin. It wastes much less heat than a linear regulator.",
           [["Input voltage", "6 V to 32 V; the chip accepts 3.8 V to 32 V (guide)"], ["Output voltage", "5 V regulated (product page)"], ["Output current", "3.5 A rated by the chip; expect 3 A maximum with cooling (product page)"],
            ["Enable threshold", "typical 1.18 V; EN rated up to 32 V (guide)"], ["Switching frequency", "450 kHz (guide)"], ["Quiescent current", "about 365 uA maximum on this board (guide)"]],
           ["It only steps down. The guide says the board needs 6 V or more at VIN to hold 5 V out, and it cannot boost.",
            "These boards can get very hot above 2 A (guide). With a heat sink the guide expects up to 2.5 A; without cooling it recommends no more than 1.5 A.",
            "EN is already set by a divider from VIN, so the output is on by default (guide). Pull it low to switch the output off; do not hold it above 32 V.",
            extra],
           rows,
           {"EN": ("sig_in", "Enable: pull above 1.18 V to enable the 5 V output, low to disable it. On this board a divider from VIN already sets it, so the output is on by default (guide)."),
            "VIN": ("power", "Power supply input: 6 V to 32 V (guide). The undervoltage lockout engages intermittently below 6 V.", {"accepts": [6.0, 32.0]}),
            "GND": ("gnd", "Common ground, the 0 V reference (guide)."),
            "GND 2": ("gnd", "Second ground pin of the header (schematic net GND)."),
            "5V": ("power", "Regulated 5 V output, up to 3.5 A by the chip's rating and about 3 A on the board (guide).", {"volts": 5})},
           guide=RAWGH + EG[pid][0] + "/" + EG[pid][1] + "/docs/hardware_overview.md", accepts=(6.0, 32.0), category="power", interfaces=("DC power",), logic_v=5.0, drives=0,
           datasheet=("Diodes Inc. AP63356/AP63357 datasheet (SparkFun copy)", "https://docs.sparkfun.com/SparkFun_Buck_Regulator_AP63357DV-7/component_documentation/AP63356-AP63357.pdf", "the buck converter chip"),
           extra_sources=[("SparkFun buck regulator Eagle schematic", gh(pid, EG[pid][2][:-4] + ".sch"), "net names of the header pins")],
           wiring=[dict(pin="EN", to=f"{UNO}:D2"), dict(pin="GND", to=f"{UNO}:GND_1")],
           sketch=BUCK_SKETCH, sketch_name="enable_pin", code_title="Switch the 5 V output with EN",
           chip_text="The AP63357 from Diodes Incorporated: a 3.5 A synchronous buck converter (product page).",
           guide_used_for="power pins, enable pin, thermal limits and the AP63357 features (the hookup guide's hardware overview page)",
           note=pins_note)


if __name__ == "__main__":
    run()
