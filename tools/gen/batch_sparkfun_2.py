"""Batch: SparkFun breakouts and modules (part 2).

    python batch_sparkfun_2.py <folder with <product id>.brd files>

Geometry, header labels and the Eagle reader come from SparkFun's own Eagle files (the .brd inside each
product's "Eagle Files" zip, downloaded and size-checked against the product page link). Pinouts, voltages
and addresses come from the hookup guide on learn.sparkfun.com (read before writing each entry) and the
product page. The reader, the label matcher and the board builder are shared with batch_sparkfun_1.py,
whose entry point only runs when it is executed directly, so importing it here runs nothing.

Labels: "WANT@id" forces a pin id (the silkscreen text is still shown as the pin name); "=WANT" takes the
label from the guide without checking the pad's silkscreen (used where the silkscreen is cryptic).
"""
import sys

from common import S, pin, part, emit, UNO          # noqa: F401  (pin/part/emit used by board())
from batch_sparkfun_1 import board, STD, norm       # noqa: F401

SRC = sys.argv[1] if len(sys.argv) > 1 else "."
CDN = "https://cdn.sparkfun.com/"
LEARN = "https://learn.sparkfun.com/tutorials/"


# ---------------------------------------------------------------- 1. bidirectional logic level converter
LV_TEXT = "Low-voltage reference (LV). Feed it the lower of the two logic levels: the guide uses 3.3 V here. It must be lower than HV."
HV_TEXT = "High-voltage reference (HV). Feed it the higher logic level: the guide uses 5 V here. It must be higher than LV."
LLC_PINS = {"LV": ("power", LV_TEXT, {"accepts": [3.3, 3.3]}), "HV": ("power", HV_TEXT, {"accepts": [5.0, 5.0]})}
for _n in range(1, 5):
    LLC_PINS[f"LV{_n}"] = ("io", f"Low-voltage side of channel {_n}. Pairs with HV{_n}; data passes either way, so no direction setting is needed.", {"drives_v": 3.3})
    LLC_PINS[f"HV{_n}"] = ("io", f"High-voltage side of channel {_n}. Pairs with LV{_n}; data passes either way, so no direction setting is needed.", {"drives_v": 5.0})

LLC_SKETCH = """
// Level converter channel test: the Uno's D2 (5 V side, HV1) is toggled once a second.
// Watch LV1 with a meter, or with a 3.3 V device's input: it follows D2 at 3.3 V.
// Wiring: HV -> 5V, LV -> 3V3, GND -> GND, HV1 -> D2

const int TEST_PIN = 2;

void setup() {
  pinMode(TEST_PIN, OUTPUT);
}

void loop() {
  digitalWrite(TEST_PIN, HIGH);
  delay(1000);
  digitalWrite(TEST_PIN, LOW);
  delay(1000);
}
"""

board("sparkfun-logic-level-converter", 12009, None, "Logic_Level_Bidirectional.brd", "Bi-directional logic level converter (SparkFun)", "BSS138",
      "Moves signals between a 3.3 V device and a 5 V board in both directions, with four channels, so the two sides never share a voltage.",
      [["Channels", "4 bidirectional, plus LV and HV references"], ["HV side", "5 V (guide example)"], ["LV side", "3.3 V (guide example)"],
       ["Channel parts", "four BSS138 MOSFETs with 10 kOhm pull-ups"], ["Board", "15.2 x 12.7 mm"]],
      ["Both references must be powered, and HV must be the higher of the two. The guide: 'the voltage on the HV pin should be higher than LV'.",
       "Never feed the LV side 5 V. A 3.3 V device on the LV side is the case this board exists for.",
       "The channels are bidirectional: a line can be an input or an output with no direction setting, but it must be driven by only one side at a time."],
      [("JP1", ["LV4", "LV3", "GND", "LV", "LV2", "LV1"]), ("JP2", ["HV1", "HV2", "HV", "GND", "HV3", "HV4"])],
      LLC_PINS,
      src_dir=SRC, eagle_zip="http://cdn.sparkfun.com/datasheets/BreakoutBoards/Logic_Level_Bidirectional.zip",
      guide=LEARN + "bi-directional-logic-level-conter-hookup-guide",
      interfaces=("bidirectional level shifting (I2C, UART, GPIO)",), accepts=(3.3, 5.0), logic_v=5.0, drives=5.0,
      wiring=[dict(pin="HV", to=f"{UNO}:5V"), dict(pin="LV", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="HV1", to=f"{UNO}:D2")],
      sketch=LLC_SKETCH, sketch_name="channel_test", code_title="Toggle one channel",
      chip_text="Four BSS138 MOSFETs, one per channel, each with a 10 kOhm pull-up on each side: the usual way to build a bidirectional level shifter.",
      note="The four channel pairs are drawn at their silkscreen positions; the BSS138 is the channel transistor named in the board's parts list.")


# ---------------------------------------------------------------- 2. Si7021 humidity and temperature
SI_PINS = {
    "-": ("gnd", "Ground (the guide's '-' pin)."),
    "+": ("power", "Power in. The guide says to run this board from its 3.3 V pin.", {"accepts": [3.0, 3.6]}),
    "DA": ("io", "I2C data (SDA). The board has 4.7 kOhm pull-ups on SDA and SCL, so no extra resistors are needed for one board."),
    "CL": ("sig_in", "I2C clock (SCL). Pulled up on the board by 4.7 kOhm."),
}
board("sparkfun-si7021", 13763, None, "SparkFun_Si7021_Breakout.brd", "Si7021 humidity and temperature sensor (SparkFun)", "Si7021",
      "A humidity and temperature sensor on I2C, for weather stations, data logging and humidor control.",
      [["Measures", "relative humidity and temperature"], ["Supply", "3.3 V (guide)"], ["Pull-ups", "4.7 kOhm on SDA and SCL, can be disabled"], ["Board", "15.2 x 15.2 mm"]],
      ["Keep the white PTFE filter on the sensor. The guide warns that removing it can shorten the sensor's life or cause failure in humid areas.",
       "Run it from 3.3 V. The guide says the board runs at 3.3 V and the I2C signals are fine with a 3.3 V pull-up.",
       "With several I2C devices on one bus, disable the pull-ups on all but one board (the guide shows how)."],
      [("JP1", ["-@GND", "+@VCC", "DA@SDA", "CL@SCL"])], SI_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/datasheets/Sensors/Weather/Si7021.zip",
      guide=LEARN + "si7021-humidity-and-temperature-sensor-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      chip_text="The Si7021 humidity and temperature sensor, with a PTFE filter over its inlet that blocks contaminants and liquid water but passes water vapour (guide).")


# ---------------------------------------------------------------- 3. ICM-20948 9DoF IMU
ICM_PINS = {
    "GND": ("gnd", "Ground, shared with your board."),
    "VIN": ("power", "Power in, 1.8 to 5.5 V (guide). The board has its own regulator for the chip, so 3.3 V and 5 V both work.", {"accepts": [1.8, 5.5]}),
    "DA": ("io", "I2C data (SDA) for the ICM-20948."),
    "CL": ("sig_in", "I2C clock (SCL) for the ICM-20948."),
    "AD0": ("sig_in", "Optional address bit. The guide says it can be used to set the I2C address from software. Leave it unconnected for the default."),
    "CS": ("nc", "Chip select for SPI. Leave it unconnected when you use I2C (the guide's table says so)."),
    "INT": ("sig_out", "Interrupt output: goes active when new data or an event is ready, so your code does not have to poll."),
    "FSNC": ("sig_in", "Frame sync input (FSYNC). Used to line sampling up with an outside signal. Leave it unconnected unless you need that."),
    "ADA": ("io", "Auxiliary I2C data (ADA): a second bus for sensors hung off the IMU, level-shifted to VIN."),
    "ACL": ("sig_out", "Auxiliary I2C clock (ACL): the second bus clock, level-shifted to VIN."),
}
board("sparkfun-icm-20948", 15335, None, "SparkFun_IMU_Breakout_ICM-20948.brd", "ICM-20948 9DoF IMU (SparkFun Qwiic)", "ICM-20948",
      "A 9-axis motion sensor (accelerometer, gyroscope and compass) on I2C with Qwiic connectors.",
      [["Sensors", "accelerometer, gyroscope and magnetometer (9 axes)"], ["Supply (VIN)", "1.8 to 5.5 V (guide)"],
       ["I2C address", "0x69 (0x68 with the address jumper closed)"], ["Board", "25.4 x 25.4 mm"]],
      ["The default I2C address is 0x69. Closing the address jumper makes it 0x68, but the guide notes that closing it also rules out SPI.",
       "Use a 5 V supply, not 5.1 V. The guide reports that 5.1 V supplies produced power spikes that damaged an ESP32 Thing Plus.",
       "ADA and ACL are a second I2C bus for other sensors, not the bus your Arduino talks on. Leave them alone unless you add a sensor.",
       "The two Qwiic connectors are wired in parallel, so boards can be daisy-chained."],
      [("J3", ["GND", "VIN", "DA@SDA", "CL@SCL", "AD0", "CS"]), ("J4", ["GND", "INT", "FSNC@FSYNC", "ADA", "ACL", "VIN"])],
      ICM_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/e/3/8/8/4/15335_9DoF_IMU_EagleFiles.zip",
      guide=LEARN + "sparkfun-9dof-imu-icm-20948-breakout-hookup-guide", accepts=(1.8, 5.5), logic_v=5.0, drives=5.0,
      interfaces=("I2C", "SPI"), expect="Expect 0x69 (0x68 with the address jumper closed).",
      chip_text="The ICM-20948 motion sensor from TDK InvenSense: an accelerometer, gyroscope and magnetometer in one package (product page).")


# ---------------------------------------------------------------- 4. MCP4725 DAC
MCP_PINS = {
    "SCL": ("sig_in", "I2C clock (SCL). Pulled up on the board by 4.7 kOhm (the pull-ups can be disabled with the back jumper)."),
    "SDA": ("io", "I2C data (SDA), pulled up on the board."),
    "VCC": ("power", "Power in, 2.7 to 5.5 V. The guide notes it works from 3.3 V or 5 V.", {"accepts": [2.7, 5.5]}),
    "GND": ("gnd", "Ground."),
    "OUT": ("sig_out", "Analog output: the voltage you set, from a 12-bit DAC. It is a real analog level, not PWM.", {"drives_v": "vcc"}),
}
board("sparkfun-mcp4725", 12918, None, "MCP4725_Breakout_v14.brd", "MCP4725 12-bit DAC (SparkFun)", "MCP4725",
      "Turns a number from your code into a steady analog voltage, using I2C; 12 bits, so 4096 steps.",
      [["Resolution", "12-bit"], ["Interface", "I2C, address 0x60 (A0 low)"], ["Supply", "2.7 to 5.5 V"], ["Board", "15.2 x 15.2 mm"]],
      ["The default address is 0x60. To change it to 0x61, de-solder the A0 jumper and bridge its middle pad to the Vcc pad (the guide describes this).",
       "OUT is a real analog voltage, so measure it with a meter or scope, the way the guide does.",
       "On a bus with several MCP4725 boards, disable the pull-ups on all but one (cut the back jumper trace)."],
      [("JP5", ["SCL", "SDA", "VCC", "GND"]), ("JP6", ["GND", "OUT"])], MCP_PINS,
      extra_sources=[("SparkFun MCP4725 breakout schematic (PDF)", "https://cdn.sparkfun.com/assets/d/c/2/2/f/MCP4725_Breakout_v14-Schematic.pdf", "pull-up resistors R1 and R2 (4.7 kOhm) on SCL and SDA; address jumper (default 0x60 with A0 low)")], src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/0/9/1/2/4/MCP4725_Breakout_v14.zip",
      guide=LEARN + "mcp4725-digital-to-analog-converter-hookup-guide", accepts=(2.7, 5.5), logic_v=5.0, drives=5.0,
      expect="Expect 0x60 (0x61 with A0 pulled high).",
      chip_text="The MCP4725 12-bit I2C DAC, with EEPROM that keeps the output setting across power cycles (product page).")


# ---------------------------------------------------------------- 5. MAX31855K thermocouple (SPI)
MAX_PINS = {
    "GND": ("gnd", "Ground."),
    "VCC": ("power", "Power in, 3.0 to 3.6 V (guide). This chip cannot take 5 V: use the 3.3 V pin.", {"accepts": [3.0, 3.6]}),
    "SCK": ("sig_in", "SPI clock in. The chip only sends data; SCK tells it when to shift."),
    "SO": ("sig_out", "Serial data out: the temperature reading is shifted out here (the guide's SO pin)."),
    "NC": ("nc", "No connect. The guide notes it can float on D11 for easy hookup, so leave it unwired."),
    "!CS": ("sig_in", "Chip select, active low: pull it low to start a read, high to end it."),
}
MAX_SKETCH = """
// Read a K-type thermocouple through the MAX31855K over SPI, using only SPI.h.
// Wiring: VCC -> 3V3, GND -> GND, SCK -> D13, SO -> D12, CS -> D10
// One read clocks out 32 bits, most significant bit first. Bits 31..18 hold the hot-junction
// temperature as a 14-bit signed number, 0.25 C per count (MAX31855 datasheet). Bit 16 flags a
// thermocouple fault (open or shorted wires). Check these bit positions against the datasheet
// before trusting the numbers.
#include <SPI.h>

const int CS_PIN = 10;

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  uint32_t raw = 0;
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  delayMicroseconds(1);
  for (int i = 0; i < 4; i++) {
    raw = (raw << 8) | SPI.transfer(0x00);
  }
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();

  if (raw & (1UL << 16)) {
    Serial.println("thermocouple fault: check the wires");
  } else {
    int16_t t14 = (int16_t)(raw >> 18);      // 14-bit field
    if (t14 & 0x2000) t14 -= 0x4000;          // sign-extend
    Serial.print("hot junction: ");
    Serial.print(t14 * 0.25);
    Serial.println(" C");
  }
  delay(1000);
}
"""
board("sparkfun-max31855k", 13266, None, "SparkFun_Thermocouple_Breakout_v10.brd", "MAX31855K thermocouple breakout (SparkFun)", "MAX31855K",
      "Reads a K-type thermocouple over SPI and gives the hot-junction temperature, with the chip's own cold-junction compensation.",
      [["Thermocouple", "K-type (guide)"], ["Hot junction", "-200 to +700 C, +-2 C (guide)"], ["Cold junction", "-20 to +85 C (guide)"],
       ["Supply", "3.0 to 3.6 V (guide)"], ["Interface", "SPI, read only"]],
      ["Use a K-type thermocouple. The board is built for it, and the guide's example is K-type.",
       "The chip's own temperature (the cold junction) must stay between -20 and +85 C, so keep the board away from heat sources.",
       "It is read-only: MOSI is not used, so do not wire it. Power it from 3.3 V, the guide's supply range is 3.0 to 3.6 V."],
      [("JP1", ["GND", "VCC", "SCK", "SO", "NC", "!CS"])], MAX_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/datasheets/Sensors/Temp/SparkFun_Thermocouple_Breakout_v10.zip",
      guide=LEARN + "max31855k-thermocouple-breakout-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      interfaces=("SPI",), sketch=MAX_SKETCH, sketch_name="read_k_type", code_title="Read the K-type thermocouple over SPI",
      wiring=[dict(pin="VCC", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SCK", to=f"{UNO}:D13"),
              dict(pin="SO", to=f"{UNO}:D12"), dict(pin="CS_N", to=f"{UNO}:D10")],
      chip_text="The MAX31855K thermocouple digitizer: a 14-bit reading with a cold-junction sensor built in (guide).")


# ---------------------------------------------------------------- 6. TB6612FNG motor driver
TB_PINS = {
    "GND": ("gnd", "Ground. All GND pins are connected together (guide)."),
    "VCC": ("power", "Logic supply, 2.7 to 5.5 V (guide). Keep it at the same level as your Uno's 5 V logic.", {"accepts": [2.7, 5.5]}),
    "VM": ("power", "Motor supply, 2.2 to 13.5 V (guide). This is the supply the motors draw from.", {"accepts": [2.2, 13.5]}),
    "A01": ("lead", "Motor A output, pin 1. One motor wire goes here. Not a logic pin."),
    "A02": ("lead", "Motor A output, pin 2. The other motor wire goes here."),
    "B01": ("lead", "Motor B output, pin 1. One motor wire goes here. Not a logic pin."),
    "B02": ("lead", "Motor B output, pin 2. The other motor wire goes here."),
    "PWMA": ("sig_in", "Speed input for motor A. Drive it with analogWrite(), a PWM signal."),
    "AI1": ("sig_in", "Direction input 1 for motor A."),
    "AI2": ("sig_in", "Direction input 2 for motor A."),
    "ST": ("sig_in", "Standby. High enables the H-bridges. It has a pulldown, so the driver stays off unless you pull it high (guide)."),
    "BI1": ("sig_in", "Direction input 1 for motor B."),
    "BI2": ("sig_in", "Direction input 2 for motor B."),
    "PWMB": ("sig_in", "Speed input for motor B. Drive it with analogWrite(), a PWM signal."),
}
TB_SKETCH = """
// Spin motor A forward and back on a TB6612FNG using only the logic pins.
// Wiring: VM -> 5V, VCC -> 5V, GND -> GND, AI1 -> D7, AI2 -> D8, PWMA -> D9, STBY (ST) tied to 5V.
// VM -> 5V is for a small motor only. Real motors need their own supply on VM (see the gotchas).
// The sketch uses AI1 and AI2 as the product page describes (two inputs choose clockwise, counter-
// clockwise, short-brake and stop). Confirm the exact truth table in the datasheet before you wire a motor.

const int AI1 = 7;
const int AI2 = 8;
const int PWMA = 9;

void setup() {
  pinMode(AI1, OUTPUT);
  pinMode(AI2, OUTPUT);
  pinMode(PWMA, OUTPUT);
}

void spin(bool forward, int speed) {
  digitalWrite(AI1, forward ? HIGH : LOW);
  digitalWrite(AI2, forward ? LOW : HIGH);
  analogWrite(PWMA, speed);
}

void stopMotor() {
  digitalWrite(AI1, LOW);
  digitalWrite(AI2, LOW);
  analogWrite(PWMA, 0);
}

void loop() {
  spin(true, 128);
  delay(2000);
  stopMotor();
  delay(1000);
  spin(false, 128);
  delay(2000);
  stopMotor();
  delay(1000);
}
"""
board("sparkfun-tb6612fng", 14451, None, "SparkFun_Motor_Driver-TB6612FNG_v11c.brd", "TB6612FNG dual motor driver (SparkFun)", "TB6612FNG",
      "Drives up to two DC motors in either direction, with speed set by PWM, from a single small board.",
      [["Motors", "2 DC motors, one H-bridge each"], ["Current", "1.2 A continuous, 3.2 A peak per channel (product page)"], ["Motor supply (VM)", "2.2 to 13.5 V (guide)"],
       ["Logic supply (VCC)", "2.7 to 5.5 V (guide)"], ["Board", "20.3 x 20.3 mm"]],
      ["VM is the motor supply and VCC the logic supply. They are separate pins that share ground with your board.",
       "Do not run real motors from the Uno's 5 V pin: they draw more current than the Uno should supply. Power VM from its own supply.",
       "STBY must be pulled high or both H-bridges stay off. It has a pulldown, so an unconnected STBY means no output.",
       "The sketch follows the product page's description of the two direction inputs. Check the datasheet truth table before wiring a motor."],
      [("JP1", ["GND", "B01", "B02", "A02", "A01", "GND", "VCC", "VM"]), ("JP2", ["PWMA", "AI2", "AI1", "ST", "BI1", "BI2", "PWMB", "GND@GND_3"])],
      TB_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/4/0/c/e/4/SparkFun_Motor_Driver-TB6612FNG_v11c.zip",
      guide=LEARN + "tb6612fng-hookup-guide", guide_used_for="pinout and what each pin does, jumpers", accepts=(2.7, 5.5), logic_v=5.0, drives=5.0, category="output",
      interfaces=("PWM", "digital direction"), sketch=TB_SKETCH, sketch_name="spin_motor_a", code_title="Spin one motor both ways",
      wiring=[dict(pin="VM", to=f"{UNO}:5V"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
              dict(pin="AI1", to=f"{UNO}:D7"), dict(pin="AI2", to=f"{UNO}:D8"), dict(pin="PWMA", to=f"{UNO}:D9"),
              dict(pin="ST", to=f"{UNO}:5V", tie=True)],
      chip_text="The TB6612FNG motor driver IC: two H-bridges with PWM speed control, in a 24-pin SSOP package.")


# ---------------------------------------------------------------- 7. VL53L1X time-of-flight distance sensor
VL_PINS = {
    "GND": ("gnd", "Ground, shared with your board."),
    "3.3V": ("power", "Power in, 2.6 to 3.5 V (guide). Use 3.3 V.", {"accepts": [2.6, 3.5]}),
    "SDA": ("io", "I2C data (SDA). Pulled up on the board."),
    "SCL": ("sig_in", "I2C clock (SCL). Pulled up on the board."),
    "INT": ("sig_out", "Optional interrupt output: tells your code a reading is ready, so it need not poll."),
    "SHUT": ("sig_in", "Shutdown: pulling it low puts the sensor into shutdown mode (guide). Leave it high or unconnected to run."),
}
board("sparkfun-vl53l1x", 14722, None, "Qwiic Distance Sensor - VL53L1X.brd", "VL53L1X distance sensor (SparkFun Qwiic)", "VL53L1X",
      "Measures how far away a target is, using a laser time-of-flight sensor: about 40 mm to 4 m, over I2C.",
      [["Range", "about 40 mm to 4000 mm (guide)"], ["Supply", "2.6 to 3.5 V (guide)"], ["Power", "20 mW at 10 Hz (guide)"],
       ["I2C address", "0x29"], ["Board", "25.4 x 25.4 mm"]],
      ["Interrupt and shutdown pins are optional. The sketch works with both unconnected.",
       "Use 3.3 V: the guide gives 2.6 to 3.5 V as the operating range, and the board is a 3.3 V Qwiic device.",
       "Dark, small or angled targets read short or not at all. Test with a flat, matte target first."],
      [("J3", ["GND", "3.3V", "SDA", "SCL"]), ("J5", ["INT"]), ("J1", ["SHUT"])], VL_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/a/8/9/4/a/Qwiic_Distance_Sensor_-_VL53L1X.zip",
      guide=LEARN + "qwiic-distance-sensor-vl53l1x-hookup-guide", accepts=(2.6, 3.5), logic_v=3.3, drives=3.3,
      expect="Expect 0x29.", chip_text="The VL53L1X time-of-flight ranging sensor, which measures distance from the time a laser pulse takes to return (guide).")


# ---------------------------------------------------------------- 8. Qwiic button
BTN_PINS = {
    "GND": ("gnd", "Ground."),
    "3.3V": ("power", "Power in, 3.3 V on the Qwiic bus. A 3.3 V design: do not feed it 5 V.", {"accepts": [3.0, 3.6]}),
    "SDA": ("io", "I2C data (SDA) for the button's firmware."),
    "SCL": ("sig_in", "I2C clock (SCL) for the button's firmware."),
    "INT": ("sig_out", "Interrupt output: the button can raise it on a press or click, so your code need not poll."),
}
board("sparkfun-qwiic-button", 15932, None, "Qwiic_Button.brd", "Qwiic button with red LED (SparkFun)", "ATtiny84",
      "A tactile button with a built-in red LED and its own microcontroller, so you read presses over I2C without debouncing.",
      [["Input", "12 mm tactile button"], ["Light", "built-in red LED"], ["I2C address", "0x6F factory default (register map)"],
       ["Address jumpers", "A0 to A3, solder to change"], ["Board", "25.4 x 25.4 mm"]],
      ["Four address jumpers (A0 to A3) change the I2C address (guide). Two buttons on one bus need different jumper settings.",
       "The switch and LED are handled by the board's own ATtiny84. Your code talks to it over I2C, not to the switch.",
       "It is a 3.3 V device. Power it from the Qwiic 3.3 V rail."],
      [("J1", ["SCL", "SDA", "3.3V", "GND"]), ("J5", ["INT"])], BTN_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/4/b/f/d/d/Hardware.zip",
      guide=LEARN + "sparkfun-qwiic-button-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x6F.", chip_text="An ATtiny84 runs the button's firmware. It handles debouncing, clicks and the I2C interface (guide).",
      extra_sources=[("SparkFun Qwiic Button I2C register map (PDF)", "https://cdn.sparkfun.com/assets/learn_tutorials/1/1/0/8/Qwiic_Button_I2C_Register_Map.pdf", "I2C address byte: factory default 0x6F; the user-set address can be changed")])


# ---------------------------------------------------------------- 9. Qwiic keypad
KEY_PINS = {
    "GND": ("gnd", "Ground."),
    "3.3V": ("power", "Power in, 3.3 V. Power it through a Qwiic connector or this pad (the guide shows both).", {"accepts": [3.0, 3.6]}),
    "SDA": ("io", "I2C data (SDA) for the keypad's firmware."),
    "SCL": ("sig_in", "I2C clock (SCL) for the keypad's firmware."),
    "INT": ("sig_out", "Interrupt output. The guide's interrupt example wires it to a pin on the board, so your code is told about presses."),
    "RST": ("sig_in", "Reset input for the keypad's microcontroller. Leave it unconnected unless you need a hardware reset."),
}
board("sparkfun-qwiic-keypad", 15290, None, "Qwiic_Keypad_Eagle_Files.brd", "Qwiic keypad (SparkFun)", "ATtiny84",
      "A matrix keypad with its own microcontroller: it scans the keys and keeps the last 15 presses for you to read over I2C.",
      [["Buffer", "last 15 presses (FIFO), per the guide"], ["Interface", "I2C, Qwiic"], ["Power", "3.3 V"], ["Board", "25.4 x 25.4 mm"]],
      ["The keypad keeps a FIFO of the last 15 presses. Read them over I2C, or use the INT pin to know that something happened.",
       "The INT pin is optional. The guide's interrupt example needs a wire from INT to a pin on your board.",
       "It is a 3.3 V device, so power it from 3.3 V."],
      [("J3", ["GND", "3.3V", "SDA", "SCL"]), ("J1", ["INT"]), ("J5", ["RST"])], KEY_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/6/d/6/e/3/Qwiic_Keypad_Eagle_Files.zip",
      guide=LEARN + "qwiic-keypad-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      chip_text="An ATtiny84 scans the key matrix, stores presses in a FIFO and answers I2C (guide).")


# ---------------------------------------------------------------- 10. Qwiic joystick
JOY_PINS = {
    "SCL": ("sig_in", "I2C clock (SCL)."),
    "SDA": ("io", "I2C data (SDA)."),
    "3V3": ("power", "Power in, 3.3 V. The guide: power through a Qwiic connector or the PWR and GND pads.", {"accepts": [3.0, 3.6]}),
    "GND": ("gnd", "Ground."),
}
board("sparkfun-qwiic-joystick", 15168, None, "Qwiic Joystick.brd", "Qwiic joystick (SparkFun)", "ATtiny85",
      "A two-axis analog thumbstick with a select button and an I2C interface, so you do not need spare analog pins for it.",
      [["Axes", "X and Y, analog thumbstick"], ["Button", "press-to-select"], ["I2C address", "0x20 factory default (guide)"], ["Board", "25.4 x 50.8 mm"]],
      ["The I2C address is set in firmware (guide), so several joysticks can share one bus without solder jumpers.",
       "It is a 3.3 V device: use 3.3 V from the Qwiic rail.",
       "The thumbstick is read by the board's ATtiny85 and sent over I2C; there are no analog pins to wire."],
      [("J2", ["SCL", "SDA", "3V3@VCC", "GND"])], JOY_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/d/e/3/2/9/Qwiic_Joystick.zip",
      guide=LEARN + "qwiic-joystick-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x20.", chip_text="An ATtiny85 reads the thumbstick and answers on I2C (guide).")


# ---------------------------------------------------------------- 11. Qwiic single relay
REL_PINS = {
    "SCL": ("sig_in", "I2C clock (SCL)."),
    "SDA": ("io", "I2C data (SDA)."),
    "3.3V": ("power", "Power in, 3.3 V. Each relay coil takes just over 100 mA (guide), so several boards on one rail may need more current.", {"accepts": [3.0, 3.6]}),
    "GND": ("gnd", "Ground."),
    "NC": ("lead", "Normally closed contact: connected to COM while the relay is off."),
    "COM": ("lead", "Common contact (the middle screw terminal). The guide connects the live wire here."),
    "NO": ("lead", "Normally open contact: connected to COM only while the relay is on."),
}
board("sparkfun-qwiic-relay", 15093, None, "Qwiic_Single_Relay.brd", "Qwiic single relay (SparkFun)", "Relay",
      "A single SPDT relay on a Qwiic board, so an I2C command can switch a higher-power load on and off.",
      [["Contacts", "SPDT: COM, NO, NC on a screw terminal"], ["I2C address", "0x18 default, 0x19 with the jumper (guide)"], ["Supply", "3.3 V (guide)"], ["Board", "25.4 x 57.2 mm"]],
      ["The screw terminals switch mains voltage if you connect them that way. Work only with the power off and follow the guide: COM to the live wire, the load on NO or NC.",
       "Each relay coil takes just over 100 mA (guide). Several boards on one 3.3 V rail can droop it.",
       "The default address is 0x18. The address jumper changes it to 0x19, which matters when two relays share a bus."],
      [("J1", ["SCL", "SDA", "3.3V", "GND"]), ("J5", ["NC", "COM", "NO"])], REL_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/5/1/1/1/e/Qwiic_Single_Relay.zip",
      guide=LEARN + "qwiic-single-relay-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x18 (0x19 with the address jumper closed).",
      chip_text="The SPDT relay that does the switching. The on-board circuit answers I2C commands and drives its coil.")


# ---------------------------------------------------------------- 12. ADXL313 accelerometer
ADX_PINS = {
    "GND": ("gnd", "Ground."),
    "3.3V": ("power", "Power in, 2.0 to 3.6 V (datasheet). Not 5 V tolerant.", {"accepts": [2.0, 3.6]}),
    "SDI": ("io", "I2C data (SDA). On SPI, this same pin is data in (SDI)."),
    "SCL": ("sig_in", "I2C clock (SCL)."),
    "CS": ("sig_in", "Chip select, used for SPI. The I2C sketch here does not use it."),
    "SDO": ("io", "SPI data out. On I2C, the ADR jumper pulls this pin up to select the alternate address 0x53 (guide)."),
    "INT1": ("sig_out", "Interrupt output 1, set up through the chip's registers."),
    "INT2": ("sig_out", "Interrupt output 2, set up through the chip's registers."),
}
board("sparkfun-adxl313", 12786, None, "SparkFun_Qwiic_ADXL313.brd", "ADXL313 accelerometer (SparkFun Qwiic)", "ADXL313",
      "A low-power 3-axis accelerometer, up to plus or minus 4 g, that measures gravity for tilt sensing and motion over I2C.",
      [["Range", "up to +-4 g (product page)"], ["Resolution", "up to 13 bits (product page)"], ["Supply", "2.0 to 3.6 V (datasheet)"],
       ["I2C address", "0x1D default, 0x53 with the ADR jumper (guide)"], ["Board", "25.4 x 25.4 mm"]],
      ["It is a 3.3 V part, with a supply range of 2.0 to 3.6 V (datasheet). Do not feed it 5 V.",
       "The default I2C address is 0x1D. Solder the ADR jumper to change it to 0x53 (guide).",
       "The interrupt pins are optional. The sketch that reads the accelerometer does not need them."],
      [("J5", ["GND", "3.3V", "SDI@SDA", "SCL"]), ("J7", ["CS", "SDO"]), ("J1", ["INT1", "INT2"])], ADX_PINS,
      extra_sources=[("ADXL313 datasheet (Analog Devices, copy on SparkFun CDN)", "https://cdn.sparkfun.com/assets/1/d/a/8/8/ADXL313_datasheet.pdf", "supply and I/O voltage range 2.0 to 3.6 V; I2C address 0x1D (ALT ADDRESS high) or 0x53 (ALT ADDRESS grounded)")], src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/2/8/1/3/1/SparkFun_Qwiic_ADXL313.zip",
      guide=LEARN + "sparkfun-qwiic-3-axis-accelerometer-adxl313-hookup-guide", accepts=(2.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x1D (0x53 with the ADR jumper closed).", chip_text="The ADXL313 3-axis accelerometer, in an LFCSP package (board parts list).")


# ---------------------------------------------------------------- 13. TMP117 temperature sensor
TMP_PINS = {
    "GND": ("gnd", "Ground."),
    "3.3V": ("power", "Power in. The sensor runs from 1.8 to 5.5 V (guide); the board takes 3.3 V from the Qwiic connector.", {"accepts": [1.8, 5.5]}),
    "SDA": ("io", "I2C data (SDA)."),
    "SCL": ("sig_in", "I2C clock (SCL)."),
    "INT": ("sig_out", "Alert output from the sensor. Optional: your code can read the temperature without it."),
}
board("sparkfun-tmp117", 15805, None, "Sparkfun_TMP117_Qwiic_v1.brd", "TMP117 precision temperature sensor (SparkFun Qwiic)", "TMP117",
      "A precision temperature sensor on I2C, accurate to +-0.1 C from -20 to +50 C (product page).",
      [["Accuracy", "+-0.1 C from -20 to +50 C (product page)"], ["Supply", "1.8 to 5.5 V (guide)"], ["I2C address", "0x48 default (guide)"], ["Board", "25.4 x 25.4 mm"]],
      ["The default address is 0x48. To change it, cut the trace to the default address and add a solder jumper (guide).",
       "The guide notes that accuracy depends on using the lowest supply voltage your system allows.",
       "It is on the Qwiic bus at 3.3 V; the wider 1.8 to 5.5 V range is the chip's, not the board's."],
      [("J1", ["GND", "3.3V", "SDA", "SCL"]), ("J4", ["INT"])], TMP_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/0/0/1/8/c/Sparkfun_TMP117_Qwiic_v1.zip",
      guide=LEARN + "916", accepts=(1.8, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x48.", chip_text="The TMP117 digital temperature sensor (product page: +-0.1 C accuracy).")


# ---------------------------------------------------------------- 14. RV-8803 real-time clock
RTC_PINS = {
    "GND": ("gnd", "Ground."),
    "3V3": ("power", "Power in, 1.5 to 3.3 V (guide). Never 5 V.", {"accepts": [1.5, 3.3]}),
    "SDA": ("io", "I2C data (SDA)."),
    "SCL": ("sig_in", "I2C clock (SCL)."),
    "EVI": ("sig_in", "Event input for the clock's event detector. Unused by the sketch here."),
    "INT": ("sig_out", "Interrupt output from the clock, for alarms and timers. Optional."),
    "CLKOUT": ("sig_out", "Clock output: a square wave from the clock's crystal, when enabled."),
    "CLKOE": ("sig_in", "Clock output enable: controls whether CLKOUT is driven."),
}
board("sparkfun-rv8803", 16281, None, "Qwiic_RTC_RV8803_Eagle_Files.brd", "RV-8803 real-time clock (SparkFun Qwiic)", "RV-8803",
      "A real-time clock on I2C with a temperature-compensated crystal, for keeping time through power cycles with a backup cell.",
      [["Timekeeping", "temperature-compensated crystal (product page)"], ["Supply", "1.5 to 3.3 V (guide)"], ["Interface", "I2C, Qwiic"], ["Board", "25.4 x 25.4 mm"]],
      ["Run it at 3.3 V or below. The guide gives 1.5 to 3.3 V as the supply range.",
       "The event, interrupt and clock-output pins are optional. Leave them unconnected unless you use them.",
       "The sketch only scans the bus. Reading and setting the time needs the chip's registers or a library."],
      [("J3", ["GND", "3V3@VCC", "SDA", "SCL", "EVI", "INT", "CLKOUT", "CLKOE"])], RTC_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/e/2/4/1/8/Qwiic_RTC_RV8803_Eagle_Files.zip",
      guide=LEARN + "real-time-clock-module---rv-8803-qwiic-hookup-guide", accepts=(1.5, 3.3), logic_v=3.3, drives=3.3,
      chip_text="The RV-8803 real-time clock IC, with a temperature-compensated crystal that keeps time accurately across temperature.")


# ---------------------------------------------------------------- 15. MCP9600 thermocouple amplifier
MCP9600_PINS = {
    "GND": ("gnd", "Ground."),
    "3V3": ("power", "Power in, 3.3 V on the Qwiic bus (the guide allows Qwiic or header power).", {"accepts": [3.0, 3.6]}),
    "SDA": ("io", "I2C data (SDA)."),
    "SCL": ("sig_in", "I2C clock (SCL)."),
    "ALT1": ("sig_out", "Alert output 1. Goes active when the reading crosses a limit you set in the chip."),
    "ALT2": ("sig_out", "Alert output 2, set up the same way as ALT1."),
    "ALT3": ("sig_out", "Alert output 3, set up the same way as ALT1."),
    "ALT4": ("sig_out", "Alert output 4, set up the same way as ALT1."),
}
board("sparkfun-mcp9600", 16294, None, "SparkFun_Qwiic_Thermocouple_Amplifier_PCC_EagleFiles.brd", "MCP9600 thermocouple amplifier (SparkFun Qwiic)", "MCP9600",
      "Reads a K-type thermocouple over I2C. It measures the hot junction and compensates with its own cold-junction sensor.",
      [["Thermocouple", "K-type (guide)"], ["I2C address", "0x60 default (guide)"], ["Alerts", "4 outputs, ALT1 to ALT4"], ["Board", "25.4 x 39.4 mm"]],
      ["The address comes from the ADDR resistor. 0x60 is the default; other addresses need a resistor from the guide's table.",
       "The alert outputs are optional. Set their limits over I2C in the chip's registers.",
       "The board's own temperature (cold junction) is measured on the board, so heat near it skews the reading."],
      [("J1", ["GND", "3V3@VCC", "SDA", "SCL"]), ("J4", ["ALT1", "ALT2", "ALT3", "ALT4"])], MCP9600_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/b/1/2/4/f/SparkFun_Qwiic_Thermocouple_Amplifier_PCC_EagleFiles.zip",
      guide=LEARN + "sparkfun-qwiic-thermocouple-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x60.", chip_text="The MCP9600 thermocouple amplifier, with a hot-junction reading and an on-chip cold-junction sensor (product page).")


# ---------------------------------------------------------------- 16. Pulse oximeter and heart-rate sensor
PULSE_PINS = {
    "GND": ("gnd", "Ground."),
    "3V3": ("power", "Power in, 3.3 V. The guide calls this a 3.3 V sensor, so use a 3.3 V board or a level shifter.", {"accepts": [3.0, 3.6]}),
    "SDA": ("io", "I2C data (SDA) for the sensor hub."),
    "SCL": ("sig_in", "I2C clock (SCL) for the sensor hub."),
    "RST": ("sig_in", "Reset input for the sensor hub. Leave it unconnected for normal use."),
    "MFIO": ("io", "Multifunction I/O of the MAX32664 hub. It can carry status or interrupt signals."),
}
board("sparkfun-pulse-oximeter", 15219, None, "SparkFun_Pulse_Oximeter_Heart-Rate_Sensor.brd", "Pulse oximeter and heart-rate sensor (SparkFun)", "MAX32664",
      "Reads pulse and blood-oxygen signals with an optical sensor, using a sensor hub that runs the heart-rate algorithm.",
      [["Sensor", "MAX30101 pulse oximetry and heart-rate module"], ["Hub", "MAX32664 biometric sensor hub"], ["I2C address", "0x55 (the example code's default)"],
       ["Supply", "3.3 V (guide)"], ["Board", "25.4 x 12.7 mm"]],
      ["It is a 3.3 V sensor (guide). Use a 3.3 V board or a level shifter.",
       "Readings need steady contact: a finger that moves or sits loosely gives noisy results.",
       "The 0x55 address is the example's default. The bus scan shows what the board answers on."],
      [("J3", ["GND", "3V3@VCC", "SDA", "SCL", "RST"]), ("J4", ["MFIO"])], PULSE_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/8/e/1/b/1/SparkFun_Pulse_Oximeter_Heart-Rate_Sensor.zip",
      guide=LEARN + "sparkfun-pulse-oximeter-and-heart-rate-monitor-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x55 (the example code's default).", chip_text="The MAX32664 biometric sensor hub, which runs the algorithm and talks to the MAX30101 optical sensor (product page).")


# ---------------------------------------------------------------- 17. Qwiic scale (NAU7802)
SCALE_PINS = {
    "GND": ("gnd", "Ground."),
    "3V3": ("power", "Power in, 3.3 V (the Qwiic bus). The NAU7802 can bias the load cell from its own regulator, set in software.", {"accepts": [3.0, 3.6]}),
    "SDA": ("io", "I2C data (SDA)."),
    "SCL": ("sig_in", "I2C clock (SCL)."),
    "YLW": ("lead", "Yellow: the load cell's shield wire (silkscreen SD). Optional; not part of the bridge."),
    "GRN": ("lead", "Green: load cell signal + (silkscreen A+)."),
    "WHT": ("lead", "White: load cell signal - (silkscreen A-)."),
    "BLK": ("lead", "Black: excitation - (silkscreen E-), the bridge's ground."),
    "RED": ("lead", "Red: excitation + (silkscreen E+), the bridge's supply."),
}
board("sparkfun-qwiic-scale", 15242, None, "Qwiic_Scale.brd", "Qwiic scale amplifier, NAU7802 (SparkFun)", "NAU7802",
      "Reads a load cell with a 24-bit ADC over I2C: a weighing scale on the Qwiic bus, with no bit-banged clock.",
      [["Converter", "24-bit ADC for load cells (guide)"], ["Supply", "3.3 V on the Qwiic bus"], ["Interface", "I2C, Qwiic"], ["Board", "25.4 x 35.6 mm"]],
      ["This board uses I2C. The HX711 board (a separate SparkFun part) uses its own two-wire protocol, so the wiring and code are not the same.",
       "Load cell wire colours are a convention. If the reading goes the wrong way when you press, swap the two signal wires.",
       "Raw counts mean nothing until you calibrate: put a known weight on the cell and set the factor."],
      [("J3", ["GND", "3V3@VCC", "SDA", "SCL"]), ("JP1", ["=YLW", "=GRN", "=WHT", "=BLK", "=RED"])], SCALE_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/9/4/d/f/c/QwiicScale.zip",
      guide=LEARN + "qwiic-scale-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      chip_text="The NAU7802: a 24-bit ADC for load cell bridges, with a built-in regulator (guide).",
      note="The five load cell pads are labelled on the silkscreen with combined text (for example YLW#SD4); the pin names here are the short forms, taken from the guide's wiring table.")


# ---------------------------------------------------------------- 18. AS7262 visible spectral sensor
AS62_PINS = {
    "GND": ("gnd", "Ground."),
    "3V3": ("power", "Power in, 3.3 V on the Qwiic bus.", {"accepts": [3.0, 3.6]}),
    "SDA": ("io", "I2C data (SDA)."),
    "SCL": ("sig_in", "I2C clock (SCL)."),
    "!INT": ("sig_out", "Interrupt output, active low. Optional."),
    "!RST": ("sig_in", "Reset input, active low. Leave unconnected for normal use."),
}
board("sparkfun-as7262", 14347, None, "Qwiic_Spectral_Sensor-AS726x_v10.brd", "AS7262 visible spectral sensor (SparkFun Qwiic)", "AS7262",
      "A spectrometer for visible light on I2C: it measures how strongly a sample reflects different colours, with its own light source.",
      [["Sensor", "visible-light spectral sensor (AS7262)"], ["Light source", "onboard 5700 K LED (guide)"], ["I2C address", "0x49 default (guide)"], ["Board", "25.4 x 25.4 mm"]],
      ["The default I2C address, 0x49, is the same as the AS7263 near-infrared sensor. Two of them on one bus collide: the guide suggests a Qwiic MUX.",
       "UART is an alternative mode. It needs solder jumpers changed, and I2C is the default (guide).",
       "Raw counts depend on the light source and the sample. Calibrate against a known reference before comparing colours."],
      [("J8", ["GND", "3V3@VCC", "SDA", "SCL"]), ("J3", ["!INT", "!RST"])], AS62_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/2/7/f/a/e/Qwiic_Spectral_Sensor-AS726x_v10_1.zip",
      guide=LEARN + "as726x-nirvi", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x49.", chip_text="The AS7262 visible-light spectral sensor, in an LGA20 package (board parts list).")


# ---------------------------------------------------------------- 19. AS7265x triad spectroscopy sensor
TRIAD_PINS = {
    "GND": ("gnd", "Ground."),
    "3V3": ("power", "Power in, 3.3 V. The guide's matching serial board is 3.3 V, so keep the triad at 3.3 V.", {"accepts": [3.0, 3.6]}),
    "SDA": ("io", "I2C data (SDA)."),
    "SCL": ("sig_in", "I2C clock (SCL)."),
    "INT": ("sig_out", "Interrupt output, optional."),
    "RST": ("sig_in", "Reset input: pull low to reset the triad's chip."),
}
board("sparkfun-as7265x", 15050, None, "Qwiic_Spectral_Sensor-AS7265x.brd", "AS7265x triad spectroscopy sensor (SparkFun Qwiic)", "AS7265x",
      "Three spectral sensors on one board, for measuring how a sample reflects light across many wavelengths.",
      [["Sensors", "three AS7265x spectral sensors (product page)"], ["Supply", "3.3 V (guide)"], ["Board", "35.6 x 40.6 mm"]],
      ["Raw counts are not calibrated light units. Calibrate against a known reference before comparing samples.",
       "Keep the board at 3.3 V, as the guide's matching serial board is.",
       "Interrupt and reset are optional. Leave them unconnected for normal use."],
      [("J8", ["GND", "3V3@VCC", "SDA", "SCL"]), ("J3", ["INT", "RST"])], TRIAD_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/8/6/1/4/1/Qwiic_Spectral_Sensor-AS7265x.zip",
      guide=LEARN + "spectral-triad-as7265x-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      chip_text="An AS7265x spectral sensor: the triad board carries three of them (product page).")


# ---------------------------------------------------------------- 20. NEO-M9N GNSS module
NEO_PINS = {
    "GND": ("gnd", "Ground."),
    "3V3": ("power", "Power in, 3.3 V.", {"accepts": [3.0, 3.6]}),
    "SDA": ("io", "I2C data (SDA) for the GNSS module."),
    "SCL": ("sig_in", "I2C clock (SCL) for the GNSS module."),
    "INT": ("sig_out", "Interrupt output from the GNSS module. Optional."),
    "SAFE": ("sig_in", "Safeboot: used to recover the module's firmware. Leave it unconnected for normal use."),
    "RST": ("sig_in", "Reset input. Leave unconnected for normal use."),
    "PPS": ("sig_out", "Pulse-per-second output: one pulse a second once the module is timing accurately."),
}
board("sparkfun-neo-m9n", 15712, None, "SparkFun_GPS_NEO_M9N_uFL.brd", "NEO-M9N GNSS module (SparkFun)", "NEO-M9N",
      "A satellite navigation receiver (GPS and other constellations) on I2C, with a uFL connector for an external antenna.",
      [["Receiver", "u-blox NEO-M9N, multi-constellation GNSS (product page)"], ["Antenna", "uFL connector"], ["I2C address", "0x42 (guide)"], ["Board", "40.6 x 33.0 mm"]],
      ["Connect an antenna to the uFL connector. Without one, the module will not get a fix.",
       "A fix takes time, and needs a view of the sky. Put the antenna by a window or outdoors.",
       "The module's I2C address, 0x42, can be changed in software (guide)."],
      [("J5", ["GND", "3V3@VCC", "SDA", "SCL"]), ("JP15", ["INT", "SAFE", "RST", "PPS"])], NEO_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/5/1/3/1/9/SparkFun_GPS_NEO_M9N_uFL.zip",
      guide=LEARN + "sparkfun-gps-neo-m9n-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x42.", chip_text="A u-blox NEO-M9N GNSS module, with a 92-channel M9 engine (product page).")


# ---------------------------------------------------------------- 21. Sound detector (gate and envelope)
SND_PINS = {
    "GND": ("gnd", "Ground."),
    "VCC": ("power", "Power in, 3.5 to 5.5 V (guide). 5 V is ideal (guide).", {"accepts": [3.5, 5.5]}),
    "GATE": ("sig_out", "Gate output: low when it is quiet, high when sound is detected (guide).", {"drives_v": 5.0}),
    "ENVELOPE": ("sig_out", "Envelope output: an analog voltage that follows the loudness of the sound (guide).", {"drives_v": "vcc"}),
    "AUDIO": ("sig_out", "Audio output: the amplified microphone signal, riding on half of VCC (guide).", {"drives_v": "vcc"}),
}
SND_SKETCH = """
// Print the gate state and the envelope level of the SparkFun Sound Detector.
// Wiring: VCC -> 5V, GND -> GND, GATE -> D2, ENVELOPE -> A0
// The gate goes high while sound is above the board's threshold. The envelope is an analog level,
// so read it with analogRead() and expect it to fall back slowly after a sound.

const int GATE_PIN = 2;
const int ENVELOPE_PIN = A0;

void setup() {
  Serial.begin(9600);
  pinMode(GATE_PIN, INPUT);
}

void loop() {
  int gate = digitalRead(GATE_PIN);
  int envelope = analogRead(ENVELOPE_PIN);
  Serial.print("gate ");
  Serial.print(gate);
  Serial.print("   envelope ");
  Serial.println(envelope);
  delay(100);
}
"""
board("sparkfun-sound-detector", 12642, None, "sound-detector-v11.brd", "Sound detector: gate and envelope (SparkFun)", "LMV324",
      "A sound-level board with three outputs: a digital gate, an analog envelope that follows loudness, and the raw audio.",
      [["Outputs", "GATE (digital), ENVELOPE and AUDIO (analog)"], ["Supply", "3.5 to 5.5 V (guide)"], ["Microphone", "electret capsule (MIC-9.7MM)"], ["Board", "43.2 x 22.9 mm"]],
      ["The board needs 3.5 to 5.5 V (guide). A 3.3 V board needs a different design, so do not power it from a 3.3 V pin.",
       "The AUDIO output rides on half of VCC, so it never reads near 0 V in silence. The envelope and gate are the easier signals to read.",
       "Sensitivity depends on the board's gain setting. Calibrate with a known sound before you set thresholds."],
      [("JP1", ["GND", "VCC", "GATE", "ENVELOPE", "AUDIO"])], SND_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/d/c/9/3/b/sound-detector-v11.zip",
      guide=LEARN + "sound-detector-hookup-guide", accepts=(3.5, 5.5), logic_v=5.0, drives=5.0,
      interfaces=("digital gate", "analog envelope"), sketch=SND_SKETCH, sketch_name="gate_and_envelope", code_title="Read the gate and envelope",
      wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="GATE", to=f"{UNO}:D2"),
              dict(pin="ENVELOPE", to=f"{UNO}:A0")],
      chip_text="An LMV324 op-amp: the amplifier and envelope follower stages of the detector (guide).")


# ---------------------------------------------------------------- 22. Electret microphone amplifier
MIC_PINS = {
    "VCC": ("power", "Power in. The guide says 3.3 V gives the best results.", {"accepts": [3.0, 3.6]}),
    "GND": ("gnd", "Ground."),
    "AUD": ("sig_out", "Audio output: a small AC signal riding on half of VCC (guide: the amplifier input is biased at 1/2 VCC).", {"drives_v": 3.3}),
}
MIC_SKETCH = """
// Print how much the sound level swings on the AUD output, over 50 ms windows.
// Wiring: VCC -> 3V3, GND -> GND, AUD -> A0
// The AUD signal is centred on about 1.65 V (half of 3.3 V), so silence reads mid-scale, not zero.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int lo = 1023;
  int hi = 0;
  unsigned long start = millis();
  while (millis() - start < 50) {
    int v = analogRead(A0);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  Serial.println(hi - lo);
}
"""
board("sparkfun-electret-mic", 12758, None, "Electret_Microphone_Breakout.brd", "Electret microphone amplifier (SparkFun)", "OPA344",
      "An electret microphone with a 60x amplifier, for detecting voices, claps and door knocks as a voltage level.",
      [["Gain", "60x preamp (product page)"], ["Supply", "3.3 V recommended (guide)"], ["Output", "analog, centred on half of VCC"], ["Board", "20.3 x 10.2 mm"]],
      ["The output sits around half of VCC (about 1.65 V on 3.3 V). Silence is not 0 V.",
       "Feed it 3.3 V, the guide's recommendation for the best results.",
       "At 60x gain, a loud sound close to the microphone clips the amplifier. Keep the mic at a distance from loud sources."],
      [("JP1", ["VCC", "GND", "AUD"])], MIC_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/datasheets/BreakoutBoards/Electret_Microphone_Breakout_v20.zip",
      guide=LEARN + "electret-mic-breakout-board-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      interfaces=("analog",), sketch=MIC_SKETCH, sketch_name="sound_level", code_title="Measure the sound level",
      wiring=[dict(pin="VCC", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="AUD", to=f"{UNO}:A0")],
      chip_text="An OPA344 op-amp, which amplifies the electret capsule's small signal (product page: 60x).")
