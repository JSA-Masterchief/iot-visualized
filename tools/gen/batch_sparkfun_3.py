"""Batch: SparkFun breakouts and dev boards (part 3, sparkfun2 group).

    python batch_sparkfun_3.py <folder with <product id>.brd files>

Geometry, header labels and the Eagle reader come from SparkFun's Eagle files (the .brd linked from each
product page, saved as <id>.brd). Pinouts, voltages and addresses come from the hookup guide (learn.sparkfun.com)
and the product page, read before writing each entry. Shared helpers come from batch_sparkfun_1.py.

Labels: "WANT@id" forces a pin id (the silkscreen text is still shown as the pin name); "=WANT" takes the
label from the guide without checking the pad's silkscreen (used where the silkscreen text is garbled).
"""
import sys

from common import S, pin, part, emit, UNO          # noqa: F401  (pin/part/emit used by board())
from batch_sparkfun_1 import board, STD, norm       # noqa: F401

SRC = sys.argv[1] if len(sys.argv) > 1 else "."
CDN = "https://cdn.sparkfun.com/"
LEARN = "https://learn.sparkfun.com/tutorials/"

# Shared text for 3.3 V Qwiic boards
V33_PWR = "3.3 V in, the Qwiic system's voltage. Do not feed this pin 5 V."


# ---------------------------------------------------------------- 1. Qwiic Twist (RGB rotary encoder)
TWIST_PINS = {
    "3V3": ("power", "3.3 V in. The guide says the Twist is designed for 3.3 V, so do not drive this pin at 5 V.", {"accepts": [3.0, 3.6]}),
    "RST": ("sig_in", "Reset, active low. Pulling this pin low holds the Twist in reset (guide)."),
}
board("sparkfun-qwiic-twist", 15083, None, "15083.brd (SparkFun_Qwiic_Twist.zip)", "Qwiic Twist RGB rotary encoder (SparkFun)", "ATtiny84",
      "A continuously turning knob with a click button and an RGB LED, read over I2C. It counts steps, so it reports how far you turned it rather than an angle.",
      [["Control", "rotary encoder with click button and RGB LED"], ["Supply", "3.3 V (guide)"], ["I2C address", "0x3F default, 0x3E with the ADR jumper closed (guide)"],
       ["Interrupt", "INT, active low, open drain, 10 kOhm pull-up on the board"], ["Board", "30.5 x 25.4 mm"]],
      ["The Twist runs at 3.3 V. Power it from the 3.3 V pin, not 5 V.",
       "The default address is 0x3F. Closing the ADR jumper forces 0x3E whatever the software has set (guide).",
       "INT has a 10 kOhm pull-up on each board. If you share INT between several Twists, cut the INT jumper on each one (guide).",
       "getCount() returns steps, not degrees: a value of 312 means 312 clicks of rotation in the positive direction."],
      [("J3", ["GND", "=3V3", "SDA", "SCL"]), ("J5", ["INT"]), ("J10", ["RST"])], TWIST_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/d/f/5/1/2/SparkFun_Qwiic_Twist.zip",
      guide=LEARN + "qwiic-twist-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x3F (0x3E if the ADR jumper is closed).",
      chip_text="An ATtiny84 microcontroller on the board, which handles the encoder, the LED and the I2C interface (guide: it drives the INT pin).",
      note="The 3V3 pad label is printed as '3#3V2' on the silkscreen; the pin is the 3.3 V supply.")


# ---------------------------------------------------------------- 2. CAP1203 capacitive touch slider
CAP_PINS = {
    "CS1": ("analog", "Capacitive sense input for the left pad (CS1). The board's own left pad is wired here. Guide: this pin is for breaking out your own pads."),
    "CS2": ("analog", "Capacitive sense input for the middle pad (CS2). Same as CS1, for the middle pad."),
    "CS3": ("analog", "Capacitive sense input for the right pad (CS3). Same as CS1, for the right pad."),
    "3V3": ("power", "3.3 V in, the Qwiic system's voltage (guide).", {"accepts": [3.0, 3.6]}),
}
board("sparkfun-cap1203-slider", 15344, None, "SparkFun_Capacitive_Touch_Slider_EagleFiles.zip", "Capacitive touch slider, CAP1203 (SparkFun Qwiic)", "CAP1203",
      "A three-pad touch strip (left, middle, right) that reports touches over I2C and on an interrupt line, for buttons or sliders made of touch pads.",
      [["Pads", "three capacitive touch pads (left, middle, right)"], ["Chip", "CAP1203 touch sensor"], ["Supply", "3.3 V (Qwiic)"],
       ["Interrupt", "INT, active low, goes low on a touch (guide)"], ["Board", "38.1 x 25.4 mm"]],
      ["The pads are read by the CAP1203 only. Changing the sensitivity is only recommended when you break out your own pads (guide).",
       "The INT line goes low on every touch. Use it to avoid polling; the green LED on the front also lights on an interrupt (guide).",
       "The I2C pull-ups and the LED can be disabled with jumpers on the back. Cut the I2C pull-up jumper if other devices already pull the bus up (guide)."],
      [("J3", ["CS1", "CS2", "CS3"]), ("J4", ["GND", "3V3", "SDA", "SCL", "INT"])], CAP_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/d/4/f/c/a/SparkFun_Capacitive_Touch_Slider_EagleFiles.zip",
      guide=LEARN + "capacitive-touch-slider-cap1203-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      chip_text="The CAP1203 touch sensor controller, which reads the three pads and sets the INT line (guide).",
      note="The left, middle and right pads are CS1, CS2 and CS3 on the breakout pins (guide).")


# ---------------------------------------------------------------- 3. ICS-40180 analog MEMS microphone
MEMS_PINS = {
    "VCC": ("power", "Power in, 1.5 to 3.3 V (guide). Use the 3V3 pin of a 3.3 V board; do not use 5 V.", {"accepts": [1.5, 3.3]}),
    "AUD": ("sig_out", "Audio output: a small AC signal riding on half of VCC (guide).", {"drives_v": "vcc"}),
}
MEMS_SKETCH = """
// Print the peak-to-peak swing of the AUD output over 50 ms windows.
// Wiring: VCC -> 3V3, GND -> GND, AUD -> A0
// Quiet input sits at about half of VCC (about 1.65 V on 3.3 V), so read the swing, not the level.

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
  delay(100);
}
"""

board("sparkfun-ics40180-mic", 18011, None, "SparkFun_Analog_MEMS_Microphone_Breakout_ICS40180.zip", "Analog MEMS microphone, ICS-40180 (SparkFun)", "ICS40180",
      "A tiny silicon microphone with an analog output, for sound-level and clap detection. It needs only power, ground and one analog input.",
      [["Output", "analog AUD, centred on half of VCC (guide)"], ["Supply", "1.5 to 3.3 V (guide)"], ["Amplifier", "about 65x gain (guide)"], ["Board", "14.0 x 10.2 mm"]],
      ["Quiet input reads at half of VCC, not 0 V. Measure the swing between the loudest and quietest readings (guide).",
       "Power it from 3.3 V only. The guide gives 1.5 to 3.3 V for VCC.",
       "The guide's text also describes the ADMP401 microphone in places; the Eagle file and this board carry the ICS-40180 and an OPA344 amplifier."],
      [("JP1", ["VCC", "GND", "AUD"])], MEMS_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/e/7/6/c/f/SparkFun_Analog_MEMS_Microphone_Breakout_ICS40180.zip",
      guide=LEARN + "mems-microphone-hookup-guide", accepts=(1.5, 3.3), logic_v=3.3, drives=3.3,
      interfaces=("analog",), sketch=MEMS_SKETCH, sketch_name="sound_swing", code_title="Measure the sound swing",
      wiring=[dict(pin="VCC", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="AUD", to=f"{UNO}:A0")],
      chip_text="The ICS-40180 microphone element. The board's OPA344 amplifier sits next to it (Eagle file parts list).")


# ---------------------------------------------------------------- 4. BME280 Qwiic atmospheric sensor
BME_PINS = {
    "3V3": ("power", "3.3 V in, the Qwiic system's voltage (guide).", {"accepts": [3.0, 3.6]}),
    "CS": ("sig_in", "Chip select. Used for SPI only; the guide's pin table lists it as the chip select. Leave it unconnected for I2C."),
    "ADR": ("io", "Address select, shared with the chip's SDO pin. The default I2C address is 0x77. The ADR jumper changes it to 0x76 (guide)."),
}

board("sparkfun-bme280-qwiic", 15440, None, "Qwiic_Atmospheric_Sensor__BME280_.zip", "BME280 atmospheric sensor, Qwiic (SparkFun)", "BME280",
      "Pressure, humidity and temperature in one sensor on I2C, with Qwiic connectors. Good for weather stations and indoor air checks.",
      [["Measures", "pressure, humidity and temperature (guide)"], ["Supply", "3.3 V (Qwiic)"], ["I2C address", "0x77 default, 0x76 after the ADR jumper change (guide)"], ["Board", "25.4 x 25.4 mm"]],
      ["Only two I2C addresses exist, 0x77 and 0x76 (guide). Two BME280 boards on one bus need the ADR jumper change on one of them.",
       "The ADR pad is also the chip's SDO pin. Do not hold it at a level that fights the jumper setting (guide).",
       "The chip is powered from 3.3 V on the Qwiic system. Use the 3V3 pin, not 5 V."],
      [("J3", ["GND", "3V3", "SDA", "SCL"]), ("J4", ["CS", "ADR"])], BME_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/7/e/6/e/c/Qwiic_Atmospheric_Sensor__BME280_.zip",
      guide=LEARN + "qwiic-atmospheric-sensor-bme280-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x77 (0x76 with the ADR jumper changed).",
      chip_text="The BME280 sensor: a pressure, humidity and temperature sensor in one small package (guide).")


# ---------------------------------------------------------------- 5. Soil moisture sensor (analog)
SOIL_PINS = {
    "SIG": ("analog", "Analog signal out. Wetter soil conducts better: the reading rises as the soil gets wetter (guide)."),
    "VCC": ("power", "Power in, 3.3 to 5 V (guide). Readings depend on this voltage, so keep it the same between readings.", {"accepts": [3.3, 5.0]}),
}
SOIL_SKETCH = """
// Read the SparkFun Soil Moisture Sensor once a second.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0
// Higher numbers mean wetter soil. The readings change with the sensor's supply voltage.
// Keep the probes unpowered between readings: the guide warns that constant power corrodes them.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.println(raw);
  delay(1000);
}
"""

board("sparkfun-soil-moisture", 13322, None, "SparkFun_Soil_Moisture_Sensor.zip", "Soil moisture sensor, analog (SparkFun)", "2N3904",
      "Two probes that measure how well the soil conducts, which goes up with moisture. Gives an analog voltage you read with analogRead().",
      [["Output", "analog SIG, higher when wetter (guide)"], ["Supply", "3.3 to 5 V (guide)"], ["Connector", "3-pin screw terminal, with a Molex pad on the back that is not populated"], ["Board", "22.9 x 61.0 mm"]],
      ["Readings depend on the supply voltage. Use the same supply every time you compare readings (guide).",
       "Power the sensor only while reading. Constant power corrodes the probes (guide).",
       "This is the original analog board. The Qwiic version is a different product: it uses an ATtiny85 as an I2C gateway, with address 0x28 (guide)."],
      [("JP2", ["SIG", "GND", "VCC"])], SOIL_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/datasheets/Sensors/Biometric/SparkFun_Soil_Moisture_Sensor.zip",
      guide=LEARN + "soil-moisture-sensor-hookup-guide", accepts=(3.3, 5.0), logic_v=5.0, drives=5.0,
      interfaces=("analog",), sketch=SOIL_SKETCH, sketch_name="read_moisture", code_title="Read the soil moisture",
      wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIG", to=f"{UNO}:A0")],
      chip_text="The sensing circuit on the board: a 2N3904 transistor with a 10 kOhm resistor (Eagle file parts list). The probes are the variable resistor (guide).",
      note="The Molex header JP1 is marked do-not-populate in the Eagle file; the screw terminal JP2 is the connector drawn here.")


# ---------------------------------------------------------------- 6. DRV2605L haptic motor driver
DRV_PINS = {
    "EN": ("sig_in", "Enable, active high. Connect it to VCC for most uses; the chip does nothing until EN is high (guide)."),
    "IN": ("sig_in", "Analog and PWM signal input for the trigger and drive modes (guide)."),
    "SCL": ("sig_in", "I2C clock for the driver. Pull-ups are on the board by default (guide: the I2C PU jumper)."),
    "SDA": ("io", "I2C data for the driver. Pull-ups are on the board by default (guide: the I2C PU jumper)."),
    "VCC": ("power", "Power in, 2.0 to 5.2 V (guide).", {"accepts": [2.0, 5.2]}),
    "O-": ("lead", "Negative motor terminal (guide). Connect the vibration motor between O+ and O-."),
    "O+": ("lead", "Positive motor terminal (guide). Connect the vibration motor between O+ and O-."),
}

board("sparkfun-drv2605l-haptic", 14538, None, "Haptic_Motor_Driver_DRV2605L_v20_1.zip", "Haptic motor driver, DRV2605L (SparkFun)", "DRV2605L",
      "Drives a small vibration motor with built-in waveforms, so your code can send a click or buzz by I2C command without generating the motor drive itself.",
      [["Driver", "TI DRV2605L"], ["Supply", "2.0 to 5.2 V (guide)"], ["Interface", "I2C, plus EN and IN pins"], ["Board", "20.3 x 20.3 mm"]],
      ["EN must be high or the driver does nothing. Connect it to VCC for most uses (guide).",
       "Drive the vibration motor only from O+ and O-. Do not connect a motor to an Arduino pin.",
       "The I2C pull-ups are on by default. Cut the I2C PU jumper if other devices already pull the bus up (guide)."],
      [("JP1", ["EN", "IN", "SCL", "SDA", "VCC", "GND"]), ("JP2", ["O-", "O+"])], DRV_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/2/9/d/9/3/Haptic_Motor_Driver_DRV2605L_v20_1.zip",
      guide=LEARN + "haptic-motor-driver-hook-up-guide", accepts=(2.0, 5.2), logic_v=5.0, drives=5.0,
      wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="EN", to=f"{UNO}:5V", tie=True),
              dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="SCL", to=f"{UNO}:SCL")],
      chip_text="The DRV2605L from Texas Instruments: a haptic driver with a waveform library and an H-bridge for the motor (guide).")


# ---------------------------------------------------------------- 7. Micro OLED (Qwiic)
OLED_PINS = {
    "3V3": ("power", "3.3 V in. The guide's supply is 3.3 V, so do not use 5 V.", {"accepts": [3.0, 3.6]}),
    "SDA": ("io", "I2C data for the display (guide: 3.3 V I2C)."),
    "SCL": ("sig_in", "I2C clock for the display (guide: 3.3 V I2C)."),
}

board("sparkfun-micro-oled-qwiic", 14532, None, "Qwiic_OLED_Breakout_v11.zip (linked from the Micro OLED product page)", "Micro OLED display, Qwiic (SparkFun)", "Micro OLED",
      "A small monochrome OLED display on I2C, with Qwiic connectors, for showing text and simple graphics from an Arduino.",
      [["Interface", "I2C, address 0x3D default, 0x3C with the ADDR jumper closed (guide)"], ["Supply", "3.3 V (guide)"], ["Connectors", "two Qwiic and a 4-pin header"], ["Board", "27.3 x 29.5 mm (Eagle file)"]],
      ["It is a 3.3 V device. Power it from 3V3, never 5 V (guide).",
       "The default I2C address is 0x3D. Closing the ADDR jumper on the back changes it to 0x3C (guide).",
       "An I2C scan only proves that the board answers. Showing text needs the display's own commands or a library (the guide uses the SparkFun Micro OLED library)."],
      [("J4", ["GND", "3V3", "SDA", "SCL"])], OLED_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/6/7/4/2/f/Qwiic_OLED_Breakout_v11.zip",
      guide=LEARN + "qwiic-micro-oled-hookup-guide", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x3D (0x3C with the ADDR jumper closed).",
      chip_text="The display panel and its driver. The Eagle file does not show the driver as a separate part, so the chip box in this model is placed approximately.",
      note="The Eagle file is the one linked from the Micro OLED product page. Its file name says Qwiic OLED Breakout, so the outline should be checked against the Micro OLED product photo.")


# ---------------------------------------------------------------- 8. Pro Micro 5V/16MHz (ATmega32U4)
PRO_PINS = {
    "RAW": ("power", "Unregulated input. The guide says 6 to 12 V for the 5 V board: at least 1 V above 5 V, and no more than 12 V.", {"accepts": [6.0, 12.0]}),
    "RST": ("sig_in", "Reset pin, labelled RST on the board."),
    "VCC": ("power", "Operating voltage of the ATmega32U4: 5 V on the 5 V / 16 MHz board. The guide notes VCC is unregulated when used as an input, so feed it only a clean, regulated 5 V.", {"volts": 5.0}),
    "A3": ("analog", "Analog input 3. The guide says A0 to A3 can also be used by their digital numbers."),
    "A2": ("analog", "Analog input 2. The guide says A0 to A3 can also be used by their digital numbers."),
    "A1": ("analog", "Analog input 1. The guide says A0 to A3 can also be used by their digital numbers."),
    "A0": ("analog", "Analog input 0. The guide says A0 to A3 can also be used by their digital numbers."),
    "15": ("io", "Digital I/O pin 15, numbered as the guide does (0 to 21)."),
    "14": ("io", "Digital I/O pin 14, numbered as the guide does (0 to 21)."),
    "16": ("io", "Digital I/O pin 16, numbered as the guide does (0 to 21)."),
    "10": ("io", "Digital I/O pin 10, numbered as the guide does (0 to 21)."),
    "9": ("io", "Digital I/O pin 9, numbered as the guide does (0 to 21)."),
    "8": ("io", "Digital I/O pin 8, numbered as the guide does (0 to 21)."),
    "7": ("io", "Digital I/O pin 7, numbered as the guide does (0 to 21)."),
    "6": ("io", "Digital I/O pin 6, numbered as the guide does (0 to 21)."),
    "5": ("io", "Digital I/O pin 5, numbered as the guide does (0 to 21)."),
    "4": ("io", "Digital I/O pin 4, numbered as the guide does (0 to 21)."),
    "3": ("io", "Digital I/O pin 3, numbered as the guide does (0 to 21)."),
    "2": ("io", "Digital I/O pin 2, numbered as the guide does (0 to 21)."),
    "RXI": ("uart", "Serial receive (UART RX), the board's RX pin label."),
    "TXO": ("uart", "Serial transmit (UART TX), the board's TX pin label."),
}
PRO_SKETCH = """
// Print a counter over USB serial. Needs no wiring: plug in the Pro Micro and open the Serial Monitor.
// Board: Arduino Leonardo core (the Pro Micro 5V/16MHz is Leonardo-compatible, per the guide).

unsigned long count = 0;

void setup() {
  Serial.begin(9600);
  unsigned long start = millis();
  while (!Serial && millis() - start < 3000) {
  }
}

void loop() {
  Serial.print("count ");
  Serial.println(count);
  count++;
  delay(500);
}
"""

board("sparkfun-pro-micro-5v", 12640, None, "SparkFun_Pro_Micro_v13a.zip", "Pro Micro 5V/16MHz (SparkFun)", "ATmega32U4",
      "A small ATmega32U4 board with built-in USB, a Leonardo-style board in a shape that fits a breadboard, for keyboard, mouse and serial projects.",
      [["Microcontroller", "ATmega32U4, 5 V, 16 MHz (product title)"], ["USB", "built in: programmed and powered over USB (guide)"],
       ["I/O", "18 I/O pins, nine analog inputs, five PWM outputs (guide)"], ["Power", "USB, RAW (6 to 12 V on the 5 V board) or VCC (guide)"], ["Board", "17.8 x 33.0 mm"]],
      ["This is the 5 V / 16 MHz version. The 3.3 V / 8 MHz version runs at 3.3 V and must not get 5 V on its pins (guide).",
       "Pick the matching board in the IDE. The guide says the 5 V board is comparable to a Leonardo.",
       "The I/O voltage follows the operating voltage: on this board the pins take 5 V, and a 3.3 V device needs a level shifter (guide).",
       "Numbers on the silkscreen follow the guide's 0 to 21 numbering. A0 to A3 can be used by their analog or digital number (guide)."],
      [("JP6", ["RAW", "GND", "RST", "VCC", "A3", "A2", "A1", "A0", "15@D15", "14@D14", "16@D16", "10@D10"]),
       ("JP7", ["9@D9", "8@D8", "7@D7", "6@D6", "5@D5", "4@D4", "3@D3", "2@D2", "GND", "GND", "RXI@D0", "TXO@D1"])],
      PRO_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/a/2/1/f/2/SparkFun_Pro_Micro_v13a.zip",
      guide=LEARN + "pro-micro--fio-v3-hookup-guide", accepts=(5.0, 5.0), logic_v=5.0, drives=5.0,
      fqbn="arduino:avr:leonardo", wiring=[], sketch=PRO_SKETCH, sketch_name="usb_counter", code_title="Count over USB serial",
      interfaces=("USB", "UART", "I2C", "SPI"),
      chip_text="The ATmega32U4 microcontroller, with USB built in (guide).",
      note="Pin numbers and names are the silkscreen labels; the guide's 0 to 21 numbering is used in the descriptions.")


# ---------------------------------------------------------------- 9. LSM6DSO 6DoF (Qwiic)
LSM_PINS = {
    "CS": ("sig_in", "Chip select, used for SPI only. Leave it alone for I2C (guide: SPI needs the I2C jumper cut)."),
    "SDO": ("io", "SPI data out. Tied high by default, which sets the I2C address to 0x6B (guide). Cut the trace on the board for SPI."),
    "SCL": ("sig_in", "I2C and SPI clock for the sensor (guide)."),
    "SDI": ("io", "I2C data (SDA) and SPI data in (SDI). The guide says the SDA pin is the SDI pin, so one pin does both."),
    "3V3": ("power", "3.3 V in. The guide says 3.3 V; the chip is rated to about 3.6 V (guide).", {"accepts": [3.0, 3.6]}),
    "INT2": ("sig_out", "Interrupt 2 from the accelerometer and gyroscope. Programmable. Connect it to an input pin only (guide: it must not drive 5 V back into the chip)."),
    "INT1": ("sig_out", "Interrupt 1 from the accelerometer and gyroscope. Programmable. Connect it to an input pin only (guide)."),
    "OCS": ("io", "Auxiliary chip select: for a second sensor on the aux bus. Leave it unconnected unless you use the aux bus (guide)."),
    "SCX": ("io", "Auxiliary serial clock for the aux bus (guide)."),
    "SDIX": ("io", "Auxiliary serial data in. The guide says it is tied to GND by default; cut that trace to use the aux bus."),
    "SDOX": ("io", "Auxiliary serial data out for the aux bus (guide)."),
}

board("sparkfun-lsm6dso-qwiic", 18020, None, "SparkFun_Qwiic_6DoF_LSM6DSO.zip", "LSM6DSO 6DoF accelerometer and gyroscope, Qwiic (SparkFun)", "LSM6DSO",
      "An accelerometer and gyroscope (six degrees of freedom) on I2C with Qwiic connectors, with a large FIFO buffer and interrupt outputs for motion events.",
      [["Sensors", "accelerometer and gyroscope (6 axes)"], ["Supply", "3.3 V (guide), never over 3.6 V"], ["I2C address", "0x6B with SDO high (guide)"], ["Interrupts", "INT1 and INT2, programmable"], ["Board", "25.4 x 25.4 mm"]],
      ["Never give this board more than 3.6 V. The guide says voltages above about 3.6 V permanently damage the chip.",
       "The chip is the LSM6DSO (letter O). The Eagle file's part value reads LSM6DS0, the older part that the guide says is end-of-life.",
       "The SDA pin is printed as SDI on the board. It is the I2C data line; the guide says the pin is shared with SPI data in.",
       "Default address 0x6B. SPI mode needs the I2C jumper and trace cut, as the guide explains."],
      [("JP1", ["CS", "SDO", "SCL", "SDI", "3V3@VCC", "GND"]), ("JP3", ["INT2", "INT1", "OCS", "SCX", "SDIX", "SDOX"])], LSM_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/8/6/0/c/1/SparkFun_Qwiic_6DoF_LSM6DSO.zip",
      guide=LEARN + "1664", accepts=(3.0, 3.6), logic_v=3.3, drives=3.3,
      expect="Expect 0x6B.",
      wiring=[dict(pin="VCC", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SDI", to=f"{UNO}:SDA"), dict(pin="SCL", to=f"{UNO}:SCL")],
      chip_text="The LSM6DSO accelerometer and gyroscope from STMicroelectronics (guide). The Eagle file labels it LSM6DS0.",
      note="Pin ids follow the silkscreen labels, except the 3V3 pad, which has the id VCC.")
