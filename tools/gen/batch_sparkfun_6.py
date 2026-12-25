"""Batch: SparkFun dev boards and breakouts with SMD or unlabelled header pads (sparkfun-dev group).

    python batch_sparkfun_6.py <folder with <product id>.brd files>

Geometry comes from SparkFun's own Eagle files (the zip linked from each product page). Pad names are
NOT taken from the silkscreen text where that text is partly hidden or ambiguous. They are taken from
the manufacturer's Eagle schematic (net names on each header pin, read with the zip's .sch file) and,
for the ESP32 Thing Plus, from SparkFun's official pinout picture. Shared helpers come from batch_sparkfun_1.py.

Every header pad below is given with '=' so its name is the one the schematic (or pinout picture) gives,
not the silkscreen text. The silkscreen for each pad was compared against those names by hand.
"""
import sys

from common import S, pin, part, emit, UNO          # noqa: F401
from batch_sparkfun_1 import board, STD, norm       # noqa: F401

SRC = sys.argv[1] if len(sys.argv) > 1 else "."
LEARN = "https://learn.sparkfun.com/tutorials/"
CDN = "https://cdn.sparkfun.com/"
UA_NOTE = ""


# ---------------------------------------------------------------- 1. SparkFun ESP32 Thing Plus WROOM (WRL-15663)
TP_PINS = {
    "VBAT": ("lead", "Battery input, labelled VBAT on the pinout picture. The schematic puts it on the V_BATT net, the same net as the JST battery connector. The guide says VBAT should only be connected to a single-cell LiPo battery. The guide gives no voltage range for it, so check your cell."),
    "EN": ("ctl", "Enable pin on the left header, labelled EN on the pinout picture. The schematic puts it on its own EN net, separate from the RESET pad. Leave it unconnected unless you know the circuit you are adding to."),
    "VUSB": ("lead", "5 V from USB, labelled VUSB on the pinout picture. The guide gives 5.8 V as the maximum allowed on this pin; it gives no minimum.", {}),
    "GPIO13": ("io", "GPIO 13. The pinout picture labels the blue LED on this pin (LED (Blue)), and the guide's Blink example uses it. 3.3 V logic: the guide says the I/O pins are not 5 V tolerant."),
    "GPIO12": ("strap", "GPIO 12, also Touch5, ADC2_5 and HSPI_Q on the pinout picture. Strapping pin (ESP32 datasheet, MTDI): keep it low at reset. 3.3 V logic, not 5 V tolerant (guide)."),
    "GPIO27": ("io", "GPIO 27, also Touch7 and ADC2_7 on the pinout picture. 3.3 V logic, not 5 V tolerant (guide)."),
    "GPIO33": ("io", "GPIO 33, also Touch8 and ADC1_5 on the pinout picture. 3.3 V logic, not 5 V tolerant (guide)."),
    "GPIO15": ("strap", "GPIO 15, also HSPI_CS0 on the pinout picture. Strapping pin (ESP32 datasheet, MTDO). 3.3 V logic, not 5 V tolerant (guide)."),
    "GPIO32": ("io", "GPIO 32, also Touch9 and ADC1_4 on the pinout picture. 3.3 V logic, not 5 V tolerant (guide)."),
    "GPIO14": ("io", "GPIO 14, also Touch6, HSPI_CLK and ADC2_6 on the pinout picture. 3.3 V logic, not 5 V tolerant (guide)."),
    "SCL": ("sig_in", "I2C clock: GPIO 22, labelled SCL on the board. The schematic also ties it to the Qwiic connector's SCL pin. The guide says the I/O pins are 3.3 V only."),
    "SDA": ("io", "I2C data: GPIO 23, labelled SDA on the board. The schematic also ties it to the Qwiic connector's SDA pin. The guide says the I/O pins are 3.3 V only."),
    "RESET": ("ctl", "Reset line, labelled RESET on the pinout picture. The schematic joins it to the ESP32 module's EN pin (net CHIP_PU)."),
    "3V3": ("power", "3.3 V output of the board's regulator (AP2112K-3.3V on the schematic). The pinout picture gives 3.3 V / 600 mA, and the guide says it can power external parts. The guide also says a regulated 3.0 to 3.6 V source can be fed here to power the board directly.", {"volts": 3.3}),
    "NC": ("nc", "Not connected. The pinout picture labels it NC and the schematic has no net on it."),
    "GND": ("gnd", "Ground. Connect it to the ground of everything else you wire up."),
    "A0": ("io", "GPIO 26, labelled A0 on the pinout picture (ADC2_9 there, and DAC2). 3.3 V logic (guide)."),
    "A1": ("io", "GPIO 25, labelled A1 on the pinout picture (ADC2_8, and DAC1 there). 3.3 V logic (guide)."),
    "A2": ("input", "GPIO 34, labelled A2. The pinout picture marks it with an asterisk, which its legend says is input only. Do not drive it as an output."),
    "A3": ("input", "GPIO 39 (SENSOR_VN on the schematic), labelled A3. Input only (the picture's asterisk). The pinout picture also says A3 and A4 can be used as a low-noise analog pre-amplifier."),
    "A4": ("input", "GPIO 36 (SENSOR_VP on the schematic), labelled A4. Input only (the picture's asterisk). The pinout picture also says A3 and A4 can be used as a low-noise analog pre-amplifier."),
    "A5": ("io", "GPIO 4, labelled A5 on the pinout picture (ADC2_0 and Touch0 there). 3.3 V logic (guide)."),
    "SCK": ("strap", "SPI clock, GPIO 5 (labelled 5 on the board, SCK on the picture). Strapping pin (ESP32 datasheet): keep external loads off it during power-up."),
    "MOSI": ("io", "SPI data out from the board, GPIO 18 (labelled MOSI on the board and picture)."),
    "MISO": ("io", "SPI data in to the board, GPIO 19 (labelled MISO on the board and picture)."),
    "RX1": ("gpio", "UART receive, GPIO 16 (labelled RX1 on the pinout picture). This is not the USB serial port, which the board uses for programming."),
    "TX1": ("gpio", "UART transmit, GPIO 17 (labelled TX1 on the pinout picture). This is not the USB serial port, which the board uses for programming."),
    "GPIO21": ("io", "GPIO 21, labelled 21 on the board (the pinout picture lists it with the V_SPI_HD function). 3.3 V I/O."),
}
TP_SKETCH = """
// Blink the blue LED on GPIO 13 once a second and print the state on the serial monitor.
// Board: SparkFun ESP32 Thing Plus (WRL-15663). Choose it under Tools > Board. Serial monitor at 115200 baud.
// The LED is on GPIO 13 (pinout picture, and the hookup guide's Blink example). No wiring is needed.

const int LED_PIN = 13;

void setup() {
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  Serial.println("LED on");
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  Serial.println("LED off");
  delay(1000);
}
"""

TP_ROWS = [
    ("J2", ["=VBAT", "=EN", "=VUSB", "=GPIO13", "=GPIO12", "=GPIO27", "=GPIO33", "=GPIO15", "=GPIO32", "=GPIO14", "=SCL", "=SDA"]),
    ("J4", ["=RESET", "=3V3", "=NC", "=GND", "=A0", "=A1", "=A2", "=A3", "=A4", "=A5", "=SCK", "=MOSI", "=MISO", "=RX1", "=TX1", "=GPIO21"]),
]

board("sparkfun-thing-plus-esp32", 15663, None, "ESP32_Thing_Plus.brd (in ESP32_Thing_Plus_v20.zip)",
      "SparkFun ESP32 Thing Plus WROOM, Micro-B (SparkFun)", "ESP-WROOM-32",
      "An ESP32 board with Wi-Fi and Bluetooth, a USB micro-B port, a LiPo charger and a Qwiic connector. Use it to build a connected project with a battery.",
      [["Module", "ESP32-WROOM-32D (pinout picture); the Eagle file lists it as ESP-WROOM-32NARROW"],
       ["Processor", "dual-core Xtensa 32-bit LX6, up to 240 MHz, 520 kB SRAM, 16 MB external flash (pinout picture)"],
       ["Wireless", "Wi-Fi 802.11 b/g/n, Bluetooth 4.2 / BLE (pinout picture)"],
       ["Power in", "USB micro-B 5 V on VUSB (guide: 5.8 V maximum); a single-cell LiPo on VBAT (guide)"],
       ["Regulator", "3.3 V at 600 mA, AP2112K-3.3V (pinout picture and schematic)"],
       ["Logic", "3.3 V. The guide says the I/O pins are not 5 V tolerant."],
       ["USB-serial", "CP2102N (Eagle schematic)"],
       ["Board", "22.86 x 58.42 mm (Eagle file)"]],
      ["The I/O pins are 3.3 V only and are not 5 V tolerant (guide). Use a level shifter for any 5 V part.",
       "A2, A3 and A4 (GPIO 34, 39 and 36) are input only, so do not drive them as outputs (pinout picture, asterisks).",
       "VBAT is for a single-cell LiPo only (guide). The board charges it from USB, and the charge LED is yellow (pinout picture).",
       "The guide's Blink example uses GPIO 13, which is the blue LED on this board (guide and pinout picture)."],
      TP_ROWS, TP_PINS,
      src_dir=SRC, eagle_zip=CDN + "assets/a/3/9/3/b/ESP32_Thing_Plus_v20.zip",
      guide=LEARN + "esp32-thing-plus-hookup-guide",
      datasheet=("SparkFun ESP32 Thing Plus pinout (PDF)", CDN + "assets/learn_tutorials/8/5/2/ESP32ThingPlusV20.pdf",
                 "official pinout picture: the GPIO number behind each header label, the input-only pins and the ADC/DAC functions"),
      extra_sources=[("SparkFun ESP32 Thing Plus schematic (PDF)", CDN + "assets/6/d/c/6/c/ESP32_Thing_Plus_Schematic.pdf",
                      "net names of the header pins (ESP32 GPIO, EN, RESET, V_USB, V_BATT)")],
      category="board", interfaces=("UART", "I2C", "SPI"), accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      fqbn="esp32:esp32:esp32thing_plus", max_input_v=3.3, wiring=[],
      sketch=TP_SKETCH, sketch_name="blink_led", code_title="Blink the blue LED on GPIO 13",
      libs=[], qwiic=False,
      parts_extra=[("qwiic", "Qwiic connector", "A 4-pin JST SH (1 mm) socket for Qwiic cables. The schematic ties it to the module's SDA and SCL (GPIO 23 and 22) and to 3.3 V and GND, so no soldering is needed.", "J3"),
                   ("lipo", "LiPo battery connector", "A 2-pin JST socket for a single-cell LiPo battery. It is on the V_BATT net (schematic), and the board's charger charges the cell from USB.", "JP2"),
                   ("usb", "CP2102N USB-to-serial bridge", "The chip that connects the micro-B USB port to the ESP32's serial pins, so the board can be programmed over USB (schematic U4).", "U4")],
      reg=("U3", "AP2112K-3.3V regulator", "The 3.3 V regulator that makes the board's 3V3 supply from VUSB or VBAT (schematic U3)."),
      chip_text="The ESP32-WROOM-32D module (pinout picture). It runs the sketch and provides the Wi-Fi and Bluetooth radios.",
      note=("Every header pad name was checked against the Eagle schematic's net names and the official pinout picture; the silkscreen "
            "text next to the pads is partly hidden by the logo, so the names are not read from it. The pinout picture lists the "
            "module as ESP32-WROOM-32D while the Eagle file names it ESP-WROOM-32NARROW (the same module family). "
            "The guide's stated operating range is 3.0 to 3.6 V; the pinout picture also lists the ESP32 chip's own range as 2.2 to 3.6 V."))


# ---------------------------------------------------------------- 2. SparkFun GNSS Breakout, SAM-M8Q (Qwiic)
SAM_PINS = {
    "SCL": ("sig_in", "I2C clock for the u-blox module (DDC), on the 8-pin header. Also on both Qwiic connectors (schematic). The guide gives 0x42 as the module's I2C address."),
    "SDA": ("io", "I2C data for the u-blox module (DDC), on the 8-pin header. Also on both Qwiic connectors (schematic)."),
    "3V3": ("power", "3.3 V supply in. The product page gives the SAM-M8Q's supply as 2.7 to 3.6 V, and the guide says to power the board from 3.3 V.", {"accepts": [2.7, 3.6]}),
    "GND": ("gnd", "Ground."),
    "INT": ("sig_in", "Interrupt input: the guide says it can wake the chip from power save mode. Leave it unconnected if you do not use power save."),
    "SAFE": ("sig_in", "Safeboot pin (SAFE on the product page, !SAFE on the schematic). The guide says it starts the chip in safe boot mode. Leave it unconnected for normal use."),
    "RST": ("sig_in", "Reset pin (!RESET on the schematic). The guide says it resets the chip. Leave it unconnected for normal use."),
    "PPS": ("sig_out", "Pulse per second output. The guide says it pulses once per second by default, synchronised to GNSS or UTC time once the board has a satellite fix.", {"drives_v": 3.3}),
    "GND2": ("gnd", "Ground on the 6-pin FTDI header, connected to the board's ground (schematic)."),
    "RXI": ("sig_in", "Serial data into the module (RXI on the schematic, RX on the silkscreen). Connect it to the host's TX pin. The FTDI header is 3.3 V: the guide warns that a 5 V adapter can damage the board."),
    "TXO": ("sig_out", "Serial data out of the module (TXO on the schematic, TX on the silkscreen). Connect it to the host's RX pin. Drives 3.3 V.", {"drives_v": 3.3}),
    "NC": ("nc", "Not connected. The 6-pin FTDI header has no net on this pin in the schematic."),
}
SAM_SKETCH = """
// Scan the I2C bus and print every address that answers. Expect 0x42, the u-blox GNSS module (hookup guide).
// Wiring: 3V3 -> 3V3, GND -> GND, SDA -> SDA, SCL -> SCL. No library needed.
// The scan only shows that the module answers on the bus.

#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (byte a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("device at 0x");
      if (a < 16) Serial.print('0');
      Serial.println(a, HEX);
      found++;
    }
  }
  if (!found) Serial.println("nothing found: check power, SDA and SCL");
  Serial.println();
  delay(3000);
}
"""

SAM_ROWS = [
    ("J3", ["=SCL", "=SDA", "=3V3", "=GND", "=INT", "=SAFE", "=RST", "=PPS"]),
    ("J4", ["=GND2", "=GND2", "=3V3", "=RXI", "=TXO", "=NC"]),
]

board("sparkfun-sam-m8q-gnss", 15210, None, "SparkFun_Ublox SAM-M8Q.brd (in SparkFun_Ublox_SAM-M8Q_V10.zip)",
      "SparkFun GNSS Breakout, SAM-M8Q (Qwiic) (SparkFun)", "SAM-M8Q",
      "A GPS/GNSS receiver breakout with the antenna built into the u-blox module. It reports position over I2C through a Qwiic connector, or over the serial FTDI header.",
      [["Module", "u-blox SAM-M8Q, a smart antenna GNSS receiver (product page)"],
       ["Constellations", "GPS, GLONASS and Galileo (product page)"],
       ["Supply", "3.3 V on the 3V3 pin; module range 2.7 to 3.6 V (product page)"],
       ["I2C address", "0x42 (hookup guide)"],
       ["Interfaces", "I2C (DDC), UART, plus PPS, interrupt, safeboot and reset pins (product page)"],
       ["Board", "40.64 x 40.64 mm (Eagle file, 1.6 inch)"]],
      ["Power from 3.3 V. The module's range is 2.7 to 3.6 V (product page), and a 5 V supply will damage it.",
       "The FTDI header is 3.3 V only. The guide says a 5 V adapter can damage the board.",
       "The I2C address is 0x42 (guide). It stays fixed unless you change it in the module's software.",
       "The I2C scan only shows that the module answers on the bus. It does not show that the module has a satellite fix."],
      SAM_ROWS, SAM_PINS,
      src_dir=SRC, eagle_zip=CDN + "assets/7/6/4/4/7/SparkFun_Ublox_SAM-M8Q_V10.zip",
      guide=LEARN + "sparkfun-gps-breakout-zoe-m8q-and-sam-m8q-hookup-guide",
      category="sensor", interfaces=("I2C", "UART"), accepts=(2.7, 3.6), logic_v=3.3, drives=3.3,
      expect="The guide gives 0x42 as the module's I2C address (the only one u-blox GNSS modules use by default).",
      fqbn="arduino:avr:uno", chip_text="The u-blox SAM-M8Q GNSS module with its antenna and LNA (product page).",
      sketch=SAM_SKETCH, sketch_name="find_it", code_title="Find the GNSS module on the I2C bus",
      note=("Header names come from the Eagle schematic's net names on each pad (the 8-pin header is SCL, SDA, 3V3, GND, INT, SAFE, RST, PPS, "
            "and the 6-pin FTDI header is GND, GND, 3V3, RXI, TXO, and an unconnected pin). The 0x42 address comes from the guide. "
            "The board is the 1.6 inch variant with the I2C jumper on the top side; the compact Qwiic-only variant is a different board and is not modelled."))


# ---------------------------------------------------------------- 3. SparkFun EasyDriver (A3967 stepper driver)
ED_PINS = {
    "GND": ("gnd", "Ground. Connect it to the controller's ground and to the motor supply's ground."),
    "M+": ("power", "Motor supply, 6 to 30 V and up to 2 A (guide). Disconnect this supply before you connect or disconnect the motor.", {"accepts": [6.0, 30.0]}),
    "STEP": ("sig_in", "Step input. Each LOW-to-HIGH edge moves the motor one step (microstep size set by MS1 and MS2). Logic follows the VCC level (guide)."),
    "DIR": ("sig_in", "Direction input. The motor's direction changes on the next STEP edge after DIR changes (guide)."),
    "OUT2A": ("io", "Motor coil A+ (the guide's 'Coil A+ - H-Bridge 2 Output A'). The schematic net is OUT2A. The silkscreen on this pad reads TP1, so the name comes from the schematic and the guide."),
    "OUT2B": ("io", "Motor coil A- (the guide's 'Coil A- - H-Bridge 2 Output B'). The schematic net is OUT2B. The silkscreen reads MOTOR here."),
    "OUT1A": ("io", "Motor coil B+ (the guide's 'Coil B+ - H-Bridge 1 Output A'). The schematic net is OUT1A. The silkscreen reads ADJ here."),
    "OUT1B": ("io", "Motor coil B- (the guide's 'Coil B- - H-Bridge 1 Output B'). The schematic net is OUT1B. The silkscreen is blank on this pad."),
    "VCC": ("lead", "Logic supply (VCC). The 3/5V solder jumper sets it to 5 V when open and 3.3 V when closed (guide). The guide does not give a single range for it, so match it to your controller's logic level."),
    "MS1": ("sig_in", "Microstep select 1. With MS1 and MS2 both LOW the driver takes full steps, and both HIGH gives eighth steps (the default), per the guide's truth table."),
    "SLEEP": ("sig_in", "Sleep input (/SLEEP on the schematic, SLP on the silkscreen). When LOW the outputs are disabled and power use is reduced (guide)."),
    "ENABLE": ("sig_in", "Enable input, active LOW. The motor outputs are on only while ENABLE is LOW (guide). HIGH turns the outputs off."),
    "MS2": ("sig_in", "Microstep select 2. See MS1: LOW/LOW is full step, HIGH/HIGH is eighth step (the guide's truth table)."),
    "PFD": ("analog", "Voltage input that selects the current decay mode (guide). The guide's example leaves it unconnected."),
    "RESET": ("sig_in", "Reset input (/RESET on the schematic, RST on the silkscreen). When LOW, STEP commands are ignored and the outputs are turned off. It must be HIGH for STEP to work (guide). The guide's example does not drive it."),
}
ED_SKETCH = """
// Turn the stepper 200 full steps one way, pause, then 200 steps back.
// Wiring (SparkFun EasyDriver hookup guide): STEP -> D2, DIR -> D3, MS1 -> D4, MS2 -> D5, ENABLE -> D6, GND -> GND.
// MS1 LOW and MS2 LOW give full steps (guide truth table). A common 1.8 degree motor turns once per 200 full steps.
// Set the current with the trimmer on the board first (guide), and power M+ separately from 6 to 30 V.

const int STEP_PIN = 2;
const int DIR_PIN = 3;
const int MS1_PIN = 4;
const int MS2_PIN = 5;
const int ENABLE_PIN = 6;

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  pinMode(MS1_PIN, OUTPUT);
  pinMode(MS2_PIN, OUTPUT);
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(STEP_PIN, LOW);
  digitalWrite(MS1_PIN, LOW);      // LOW, LOW = full step
  digitalWrite(MS2_PIN, LOW);
  digitalWrite(ENABLE_PIN, LOW);   // LOW = outputs on
}

void stepMotor(int steps) {
  for (int i = 0; i < steps; i++) {
    digitalWrite(STEP_PIN, HIGH);  // the driver steps on the rising edge
    delayMicroseconds(800);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(800);
  }
}

void loop() {
  digitalWrite(DIR_PIN, LOW);
  stepMotor(200);
  delay(1000);
  digitalWrite(DIR_PIN, HIGH);
  stepMotor(200);
  delay(1000);
}
"""

ED_ROWS = [
    ("JP1", ["=GND", "=M+"]),
    ("JP2", ["=GND", "=STEP", "=DIR"]),
    ("JP3", ["=OUT2A", "=OUT2B", "=OUT1A", "=OUT1B"]),
    ("JP4", ["=VCC", "=GND"]),
    ("JP5", ["=MS1", "=SLEEP"]),
    ("JP6", ["=ENABLE", "=MS2"]),
    ("JP7", ["=PFD", "=RESET"]),
]

board("sparkfun-easy-driver", 12779, None, "EasyDriver_v45.brd (in EasyDriver_v45.zip)",
      "SparkFun EasyDriver stepper motor driver (SparkFun)", "A3967",
      "A small driver for bipolar stepper motors. It takes STEP and DIR pulses from a microcontroller and sets the motor coil currents, with microstepping.",
      [["Chip", "Allegro A3967SLB (schematic IC1)"], ["Motor supply", "6 to 30 V, 2 A (guide)"], ["Logic supply", "3.3 V or 5 V, set by the 3/5V jumper (guide)"],
       ["Current", "150 mA to 750 mA, set by the trimmer (guide)"], ["Microsteps", "full, half, quarter and eighth (guide truth table)"], ["Board", "48.26 x 20.32 mm (Eagle file)"]],
      ["Disconnect the motor supply before you connect or disconnect the motor (guide).",
       "Set the 3/5V jumper for your controller: it is 5 V when open and 3.3 V when closed (guide). Logic inputs follow VCC.",
       "ENABLE is active LOW (guide): the outputs stay off while it is HIGH.",
       "The silkscreen labels some coil and test pads inaccurately (TP1, MOTOR, ADJ). This model uses the schematic's net names instead."],
      ED_ROWS, ED_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/datasheets/Robotics/EasyDriver_v45.zip",
      guide=LEARN + "easy-driver-hookup-guide", guide_used_for="pinout and what each pin does, jumpers", category="output", interfaces=("GPIO",),
      accepts=(3.3, 5.0), logic_v=5.0, drives=5.0, max_input_v=5.0,
      fqbn="arduino:avr:uno", chip_text="The Allegro A3967 stepper driver IC, which switches the motor coils (schematic IC1).",
      wiring=[dict(pin="STEP", to=f"{UNO}:D2"), dict(pin="DIR", to=f"{UNO}:D3"), dict(pin="MS1", to=f"{UNO}:D4"),
              dict(pin="MS2", to=f"{UNO}:D5"), dict(pin="ENABLE", to=f"{UNO}:D6"), dict(pin="GND", to=f"{UNO}:GND_1")],
      sketch=ED_SKETCH, sketch_name="step_motor", code_title="Step the motor 200 steps each way",
      libs=[],
      note=("Pad names are from the Eagle schematic (EasyDriver_v45.sch): every header pad's net was traced. "
            "The four-pad coil header is OUT2A, OUT2B, OUT1A, OUT1B by schematic pin number; the silkscreen on those pads does not name the coils. "
            "The trimmer, the TP1 test point and the two solder jumpers are not modelled as pins. The logic supply pad is kept as 'lead' because the guide gives 3.3 V or 5 V depending on the jumper."))


# ---------------------------------------------------------------- 4. SparkFun Big Easy Driver (A4988 stepper driver)
BED_PINS = {
    "GND": ("gnd", "Ground. Connect it to the controller's ground and to the motor supply's ground."),
    "M+": ("power", "Motor supply, 8 to 35 V (guide). Disconnect this supply before you connect or disconnect the motor.", {"accepts": [8.0, 35.0]}),
    "ENABLE": ("sig_in", "Enable input, active LOW. The FETs are on only while ENABLE is LOW (guide). HIGH turns the outputs off."),
    "MS1": ("sig_in", "Microstep select 1. With MS1, MS2 and MS3 all LOW the driver takes full steps (the guide's truth table). The guide says the board defaults to 16-step microstepping."),
    "MS2": ("sig_in", "Microstep select 2. Part of the MS1/MS2/MS3 table (guide): all three LOW is full step."),
    "MS3": ("sig_in", "Microstep select 3, with a 20 kOhm pull-up (guide). All three LOW is full step."),
    "RESET": ("sig_in", "Reset input. When LOW, STEP is ignored and the FETs are off. It must be HIGH for STEP to work (guide). The guide's example does not connect it."),
    "SLEEP": ("sig_in", "Sleep input. When LOW the driver sleeps and the FETs and charge pump are disabled (guide). The guide's example does not connect it."),
    "VCC": ("lead", "Logic supply (VCC). The 5V/3.3V jumper sets it to 5 V when open and 3.3 V when closed (guide). The guide says the regulator that makes VCC supplies only 100 mA. No single range is given."),
    "GND2": ("gnd", "Ground, on the 4-pin screw terminal row."),
    "STEP": ("sig_in", "Step input. Each LOW-to-HIGH edge moves the motor one step (guide)."),
    "DIR": ("sig_in", "Direction input. Direction changes take effect on the next STEP edge (guide)."),
}
BED_SKETCH = """
// Turn the stepper 200 full steps one way, pause, then 200 steps back.
// Wiring (SparkFun Big Easy Driver hookup guide): STEP -> D2, DIR -> D3, MS1 -> D4, MS2 -> D5, MS3 -> D6, ENABLE -> D7, GND -> GND.
// MS1, MS2 and MS3 all LOW give full steps (guide truth table). A common 1.8 degree motor turns once per 200 full steps.
// The driver needs its M+ supply (8 to 35 V) and a current set with the board's trimmer (guide).

const int STEP_PIN = 2;
const int DIR_PIN = 3;
const int MS1_PIN = 4;
const int MS2_PIN = 5;
const int MS3_PIN = 6;
const int ENABLE_PIN = 7;

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  pinMode(MS1_PIN, OUTPUT);
  pinMode(MS2_PIN, OUTPUT);
  pinMode(MS3_PIN, OUTPUT);
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(STEP_PIN, LOW);
  digitalWrite(MS1_PIN, LOW);      // LOW, LOW, LOW = full step
  digitalWrite(MS2_PIN, LOW);
  digitalWrite(MS3_PIN, LOW);
  digitalWrite(ENABLE_PIN, LOW);   // LOW = outputs on
}

void stepMotor(int steps) {
  for (int i = 0; i < steps; i++) {
    digitalWrite(STEP_PIN, HIGH);  // the driver steps on the rising edge
    delayMicroseconds(800);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(800);
  }
}

void loop() {
  digitalWrite(DIR_PIN, LOW);
  stepMotor(200);
  delay(1000);
  digitalWrite(DIR_PIN, HIGH);
  stepMotor(200);
  delay(1000);
}
"""

BED_ROWS = [
    ("JP1", ["=GND", "=M+"]),
    ("JP6", ["=ENABLE", "=MS1"]),
    ("JP10", ["=MS2", "=MS3", "=RESET", "=SLEEP"]),
    ("JP12", ["=VCC", "=GND2", "=STEP", "=DIR"]),
]

board("sparkfun-big-easy-driver", 12859, None, "BigEasyDriver_v16a.brd (in BigEasyDriver_v16a.zip)",
      "SparkFun Big Easy Driver stepper motor driver (SparkFun)", "A4988",
      "A larger stepper motor driver for up to 2 A per phase. It takes STEP and DIR pulses from a microcontroller and drives a bipolar stepper motor with microstepping.",
      [["Chip", "Allegro A4988 (guide)"], ["Motor supply", "8 to 35 V, up to 2 A per phase (guide)"],
       ["Logic supply", "3.3 V or 5 V, set by the 5V/3.3V jumper (guide)"], ["Current", "0 to 2 A, set by the trimmer (guide)"],
       ["Microsteps", "full step to 16-step microstepping (guide)"], ["Board", "36.83 x 30.48 mm (Eagle file)"]],
      ["Disconnect the motor supply before you connect or disconnect the motor (guide).",
       "The driver defaults to 16-step microstepping (guide). MS1, MS2 and MS3 all LOW give full steps.",
       "ENABLE is active LOW (guide): the outputs stay off while it is HIGH.",
       "The four-pad coil header is not modelled: its silkscreen letters (A, B) disagree with the schematic net names, so the coil pin order could not be confirmed."],
      BED_ROWS, BED_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/datasheets/Robotics/BigEasyDriver_v16a.zip",
      guide=LEARN + "big-easy-driver-hookup-guide", guide_used_for="pinout and what each pin does, jumpers", category="output", interfaces=("GPIO",),
      accepts=(3.3, 5.0), logic_v=5.0, drives=5.0, max_input_v=5.0,
      fqbn="arduino:avr:uno", chip_text="The Allegro A4988 stepper driver IC (guide), which switches the motor coils.",
      wiring=[dict(pin="STEP", to=f"{UNO}:D2"), dict(pin="DIR", to=f"{UNO}:D3"), dict(pin="MS1", to=f"{UNO}:D4"),
              dict(pin="MS2", to=f"{UNO}:D5"), dict(pin="MS3", to=f"{UNO}:D6"), dict(pin="ENABLE", to=f"{UNO}:D7"),
              dict(pin="GND", to=f"{UNO}:GND_1")],
      sketch=BED_SKETCH, sketch_name="step_motor", code_title="Step the motor 200 steps each way",
      libs=[],
      note=("Pad names for the modelled headers are from the Eagle schematic (BigEasyDriver_v16a.sch). The duplicate screw-terminal rows "
            "(the coil, power and logic screw terminals that copy the headers) are drawn but not modelled as separate pins. "
            "The coil header was left out because its silkscreen letters and schematic net names disagree, and the guide does not give the pin order."))
