"""Batch: SparkFun boards (part 5, sparkfun3 group): Pro Mini 3.3 V and MAX3232 transceiver breakout.

    python batch_sparkfun_5.py <folder with <product id>.brd files>   (e.g. .../sparkfun3/brd_flat)

Geometry and silkscreen labels come from SparkFun's Eagle files (<id>.brd, from the zip linked on each
product page). Pin meanings come from the SparkFun hookup guide (Pro Mini) and the product page plus the
board schematic (MAX3232). Shared helpers come from batch_sparkfun_1.py.
"""
import sys

from common import S, pin, part, emit, UNO          # noqa: F401
from batch_sparkfun_1 import board, STD, norm       # noqa: F401

SRC = sys.argv[1] if len(sys.argv) > 1 else "."
LEARN = "https://learn.sparkfun.com/tutorials/"


# ---------------------------------------------------------------- 1. Pro Mini 3.3 V / 8 MHz (ATmega328P)
PROMINI_PINS = {
    "RAW": ("power", "Unregulated input to the on-board regulator. The guide says it takes 3.4 to 12 V. Use it when your supply is above 3.3 V.", {"accepts": [3.4, 12.0]}),
    "VCC": ("power", "The board's 3.3 V supply, after the regulator. The guide says you can feed a regulated 3.3 V here instead of RAW, which bypasses the regulator. Do not feed it 5 V.", {"volts": 3.3}),
    "GND": ("gnd", "Ground. The guide's wiring uses a common ground for the board and everything it talks to."),
    "RST": ("sig_in", "Reset, labelled RST on the board (the ATmega328 /RESET pin, per the schematic). The Pro Mini has two RST pads, one on each side. Leave it unconnected unless you need an external reset."),
    "A0": ("analog", "Analog input A0, ADC0 on the ATmega328 (schematic)."),
    "A1": ("analog", "Analog input A1, ADC1 on the ATmega328 (schematic)."),
    "A2": ("analog", "Analog input A2, ADC2 on the ATmega328 (schematic)."),
    "A3": ("analog", "Analog input A3, ADC3 on the ATmega328 (schematic)."),
    "A4": ("io", "Analog input A4, which is the I2C data pin SDA (the schematic shows PC4 as ADC4/SDA; the guide names A4 and A5 as the hardware SDA and SCL). It sits on the back side of the board, per the guide."),
    "A5": ("io", "Analog input A5, the I2C clock pin SCL (the schematic shows PC5 as ADC5/SCL). It sits on the back side of the board, per the guide."),
    "A6": ("analog", "Analog input A6, analog-only (the schematic lists ADC6 with no digital function). It sits on the back side of the board, per the guide."),
    "A7": ("analog", "Analog input A7, analog-only (the schematic lists ADC7 with no digital function). It sits on the back side of the board, per the guide."),
    "13": ("io", "Digital I/O pin 13. The Blink sketch for this entry drives the board's built-in LED through LED_BUILTIN."),
    "12": ("io", "Digital I/O pin 12. Runs at 3.3 V logic, so 5 V devices need a level shifter."),
    "11": ("io", "Digital I/O pin 11. Runs at 3.3 V logic, so 5 V devices need a level shifter."),
    "10": ("io", "Digital I/O pin 10. Runs at 3.3 V logic, so 5 V devices need a level shifter."),
    "9": ("io", "Digital I/O pin 9. Runs at 3.3 V logic, so 5 V devices need a level shifter."),
    "8": ("io", "Digital I/O pin 8. Runs at 3.3 V logic, so 5 V devices need a level shifter."),
    "7": ("io", "Digital I/O pin 7. Runs at 3.3 V logic, so 5 V devices need a level shifter."),
    "6": ("io", "Digital I/O pin 6. Runs at 3.3 V logic, so 5 V devices need a level shifter."),
    "5": ("io", "Digital I/O pin 5. Runs at 3.3 V logic, so 5 V devices need a level shifter."),
    "4": ("io", "Digital I/O pin 4. Runs at 3.3 V logic, so 5 V devices need a level shifter."),
    "3": ("io", "Digital I/O pin 3. Runs at 3.3 V logic, so 5 V devices need a level shifter."),
    "2": ("io", "Digital I/O pin 2. Runs at 3.3 V logic, so 5 V devices need a level shifter."),
    "RXI": ("uart", "Serial receive (UART RX, digital pin 0). The guide's programming header uses the same RXI label."),
    "TXO": ("uart", "Serial transmit (UART TX, digital pin 1). The guide's programming header uses the same TXO label."),
}
PROMINI_SKETCH = """
// Blink the board's built-in LED once a second. Needs no wiring: power the Pro Mini and upload.
// Board: Arduino Pro or Pro Mini, ATmega328P (3.3V, 8MHz). Select that in Tools > Processor.
// The guide says delay(1000) only lasts one second when the 8 MHz processor is selected.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(1000);
  digitalWrite(LED_BUILTIN, LOW);
  delay(1000);
}
"""

board("sparkfun-pro-mini-3v3", 11114, None, "Arduino-Pro-Mini.brd (in Arduino_Pro_Mini_328 Eagle zip)",
      "Arduino Pro Mini 3.3V/8MHz (SparkFun)", "ATmega328",
      "A small ATmega328P board running at 3.3 V and 8 MHz, with no USB connector. You program it through a USB-to-serial adapter such as the FTDI Basic.",
      [["Microcontroller", "ATmega328P, 3.3 V, 8 MHz (product title and guide)"], ["Input supply", "RAW 3.4 to 12 V through the regulator (guide)"],
       ["Logic", "3.3 V I/O, one regulator only (guide)"], ["Programming", "external USB-to-serial adapter, such as an FTDI Basic (guide)"],
       ["Board", "17.8 x 33.0 mm"]],
      ["This is the 3.3 V / 8 MHz version. Its pins are 3.3 V, so a 5 V sensor or a 5 V serial adapter must go through a level shifter (guide).",
       "The board has no USB. Program it with an FTDI Basic or another adapter set to 3.3 V logic. A 5 V adapter can damage it (guide).",
       "In the Arduino IDE, choose Tools > Processor > ATmega328P (3.3V, 8MHz). Otherwise delay() runs at double speed (guide).",
       "RAW takes 3.4 to 12 V. VCC takes an already regulated 3.3 V and bypasses the regulator (guide). Do not feed 5 V to either."],
      [("JP6", ["RAW", "GND", "RST", "VCC", "A3", "A2", "A1", "A0", "13@D13", "12@D12", "11@D11", "10@D10"]),
       ("JP7", ["9@D9", "8@D8", "7@D7", "6@D6", "5@D5", "4@D4", "3@D3", "2@D2", "GND", "RST", "RXI@D0", "TXO@D1"]),
       ("JP2", ["A4", "A5"]),
       ("JP3", ["A6", "A7"])],
      PROMINI_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/datasheets/Dev/Arduino/Boards/Arduino-Pro-Mini-v14.zip",
      guide=LEARN + "using-the-arduino-pro-mini-33v", datasheet=("SparkFun Pro Mini schematic (PDF)", "https://cdn.sparkfun.com/datasheets/Dev/Arduino/Boards/Arduino-Pro-Mini-v14.pdf", "ATmega328 pin mapping (ADC, SDA/SCL, /RESET) and the programming header"),
      category="board", interfaces=("UART", "I2C", "SPI"), accepts=(3.4, 12.0), logic_v=3.3, drives=3.3,
      fqbn="arduino:avr:pro:cpu=8MHzatmega328", max_input_v=3.3, wiring=[], sketch=PROMINI_SKETCH, sketch_name="blink_led",
      code_title="Blink the built-in LED (3.3 V / 8 MHz)", libs=[],
      chip_text="The ATmega328P microcontroller (3.3 V, 8 MHz version), which runs the sketch (guide).",
      note=("The programming header on the short side (BLK, GND, VCC, RXI, TXO, GRN in the guide) is not modelled. "
            "The A4 to A7 pads are on the back side of the board in the real product; the model places them at the Eagle positions. "
            "The Eagle file names the part ATMEGA328 and the guide describes the 3.3 V board, so the chip is the same family as the 5 V board."))


# ---------------------------------------------------------------- 2. MAX3232 transceiver breakout (RS-232 <-> TTL)
MAX_PINS = {
    "T1OUT": ("io", "RS-232 output of driver 1. It swings to RS-232 levels, not TTL: connect it only to an RS-232 device, never to a microcontroller pin.", {"drives_v": 0}),
    "T2OUT": ("io", "RS-232 output of driver 2. RS-232 levels, not TTL: connect it only to an RS-232 device.", {"drives_v": 0}),
    "R1IN": ("io", "RS-232 input of receiver 1. Takes RS-232 levels from the other device, up to the standard's range. Do not connect TTL signals here.", {"drives_v": 0}),
    "R2IN": ("io", "RS-232 input of receiver 2. Takes RS-232 levels from the other device. Do not connect TTL signals here.", {"drives_v": 0}),
    "3V-5.5V": ("power", "Supply input, 3.0 to 5.5 V (product page). Match it to your microcontroller's logic voltage: 5 V for a 5 V board, 3.3 V for a 3.3 V board.", {"accepts": [3.0, 5.5], "tags": []}),
    "GND": ("gnd", "Ground, shared with your microcontroller and the RS-232 device."),
    "T1IN": ("sig_in", "TTL input of driver 1. Connect your microcontroller's TX pin here; the driver turns it into an RS-232 signal on T1OUT."),
    "T2IN": ("sig_in", "TTL input of driver 2. Connect a second TX pin here if you need a second RS-232 transmitter."),
    "R1OUT": ("sig_out", "TTL output of receiver 1. Connect it to your microcontroller's RX pin. Its high level follows the supply on VCC.", {"drives_v": "vcc"}),
    "R2OUT": ("sig_out", "TTL output of receiver 2. Connect it to a second RX pin if you need one. Its high level follows the supply on VCC.", {"drives_v": "vcc"}),
}
MAX_SKETCH = """
// MAX3232 loopback test: the board sends "hello" out of its RS-232 side and reads it back.
// Wiring: VCC -> 5V, GND -> GND, T1IN -> D3 (SoftwareSerial TX), R1OUT -> D2 (SoftwareSerial RX).
// Join T1OUT to R1IN with a short wire, so the RS-232 output feeds the RS-232 input.
// SoftwareSerial is used so the test leaves the Uno's USB serial pins (D0 and D1) free.
// The built-in LED lights when the echo matches, so you do not need a serial monitor.

#include <SoftwareSerial.h>

SoftwareSerial link(2, 3);           // RX on D2 (from R1OUT), TX on D3 (to T1IN)
const char TEST[] = "hello";
const int LEN = 5;

void setup() {
  link.begin(9600);
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  while (link.available()) {
    link.read();                       // clear old bytes
  }
  link.print(TEST);                    // out on D3 -> T1IN -> T1OUT -> R1IN -> R1OUT -> D2
  delay(50);                           // 5 bytes at 9600 baud take about 5 ms
  char got[LEN];
  int n = 0;
  while (link.available() && n < LEN) {
    got[n++] = link.read();
  }
  bool ok = (n == LEN);
  for (int i = 0; i < LEN && ok; i++) {
    if (got[i] != TEST[i]) ok = false;
  }
  digitalWrite(LED_BUILTIN, ok ? HIGH : LOW);
  delay(500);
}
"""

board("sparkfun-max3232-breakout", 11189, None, "MAX3232_Breakout_v11.brd (in the MAX3232_Breakout_v11 Eagle zip)",
      "MAX3232 RS-232 transceiver breakout (SparkFun)", "MAX3232",
      "Converts TTL serial (0 to 3.3 V or 5 V) to RS-232 levels and back, so a microcontroller can talk to an old RS-232 device such as a serial terminal or a PLC.",
      [["Chip", "MAX3232, RS-232 driver and receiver (schematic, SO-16 package)"], ["Supply", "3.0 to 5.5 V (product page)"], ["Data rate", "250 kbps under load (product page)"],
       ["Standard", "meets EIA/TIA-232-F (product page)"], ["Charge pump", "0.1 uF capacitors are on the board (product page)"], ["Board", "25.4 x 14.0 mm"]],
      ["RS-232 is not TTL. The T1OUT and T2OUT pins swing to RS-232 levels: never connect them to a microcontroller pin.",
       "The VCC pin sets the TTL logic level. Power it from 5 V for a 5 V board, or 3.3 V for a 3.3 V board (product page: 3.0 to 5.5 V).",
       "The header is a single row of 10 pins. Check the pin names on the board before wiring, since RS-232 and TTL pins sit next to each other."],
      [("JP2", ["T1OUT", "T2OUT", "R1IN", "R2IN", "3V-5.5V@VCC", "GND", "T1IN", "T2IN", "R1OUT", "R2OUT"])],
      MAX_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/datasheets/BreakoutBoards/MAX3232_Breakout_v11.zip",
      guide="https://www.sparkfun.com/products/11189", datasheet=("SparkFun MAX3232 breakout schematic (PDF)", "https://cdn.sparkfun.com/datasheets/BreakoutBoards/MAX3232_Breakout_v11.pdf", "pin names and charge pump wiring"),
      category="module", interfaces=("UART",), accepts=(3.0, 5.5), logic_v=5.0, drives=5.0,
      fqbn="arduino:avr:uno", wiring=[dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
                                     dict(pin="T1IN", to=f"{UNO}:D3"), dict(pin="R1OUT", to=f"{UNO}:D2")],
      sketch=MAX_SKETCH, sketch_name="loopback_test", code_title="RS-232 loopback test (SoftwareSerial on D2/D3)",
      libs=[], chip_text="The MAX3232 RS-232 driver and receiver, with its charge pump (schematic).",
      note=("The header labels come from the Eagle file, and the chip pin names match the board schematic. "
            "The guide link is the product page, because the hookup guide was not used for this entry."))
