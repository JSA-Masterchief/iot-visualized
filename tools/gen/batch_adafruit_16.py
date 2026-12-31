"""Batch: Adafruit CP2105 Friend, TPS61169 LED booster, Wiz5500 Ethernet, SEN6x / SEN5x adapters, TXB0108, LM4040, VCNL4010
(adafruit5 group, third run, round 15, batch 16).

Same method as batch_adafruit_6.py (whose helpers it imports): geometry from Adafruit's Eagle .brd files, pin
labels from the guides and the silkscreen text / Eagle net names, pin texts from the adafruit.com product page and the
learn.adafruit.com guide named in each part's sources.

    python batch_adafruit_16.py <folder with <repo>/<file>.brd>
"""
from batch_adafruit_6 import (add_board, srcs, scan_sketch, sensor_code, part, SENSOR_WIRING, GND, p_3vo, UNO,
                              S, PRODUCT, GH, SCL_QT, SDA_QT)

NOTE_NETS = "Header pads are named from the guide and the Eagle net names where the silkscreen is drawn as shapes."

CP_SKETCH = """
// Bridge the computer's serial monitor to the CP2105 Friend's Enhanced port on an ESP32 (Serial1 on GPIO 16 / 17).
// Wiring: ESP32 GPIO 17 (TX) -> board RX, ESP32 GPIO 16 (RX) <- board TX, GND -> GND. The board's 3V pin is not used.
// The ESP32's own USB serial stays the console. Anything typed in a terminal on the CP2105's COM port shows up here.

const int PIN_RX = 16;
const int PIN_TX = 17;

void setup() {
  Serial.begin(115200);
  Serial1.begin(115200, SERIAL_8N1, PIN_RX, PIN_TX);
}

void loop() {
  while (Serial1.available()) Serial.write(Serial1.read());   // from the CP2105 to the console
  while (Serial.available()) Serial1.write(Serial.read());    // from the console to the CP2105
}
"""

LED_SKETCH = """
// Dim LEDs on the TPS61169 board with a fast PWM signal on its PWM pin.
// Wiring: VIN -> 5V, GND -> GND, PWM -> D9. LEDs (in series) go on the L+ and LED- pads or the CC Out terminal block.
// The guide recommends a PWM frequency of 5kHz to 100kHz: Timer1 is set to about 31kHz here (the default D9 PWM is only 490Hz).

const int PIN_PWM = 9;

void setup() {
  pinMode(PIN_PWM, OUTPUT);
  TCCR1B = (TCCR1B & 0xF8) | 0x01;     // Timer1 prescaler 1 -> about 31kHz PWM on D9 and D10
}

void loop() {
  for (int duty = 0; duty <= 255; duty += 5) {   // ramp the LED current up
    analogWrite(PIN_PWM, duty);
    delay(40);
  }
  for (int duty = 255; duty >= 0; duty -= 5) {   // and back down
    analogWrite(PIN_PWM, duty);
    delay(40);
  }
}
"""

ETH_SKETCH = """
// Get an IP address over DHCP through the Wiz5500 breakout and print it. Uses the Ethernet library that ships with the IDE.
// Wiring: VIN -> 5V, GND -> GND, SCK -> D13, MISO -> D12, MOSI -> D11, CS -> D10, RST -> D9. Plug in an Ethernet cable.

#include <SPI.h>
#include <Ethernet.h>

const int PIN_RST = 9;
byte mac[] = {0xDE, 0xAD, 0xBE, 0xEF, 0xFE, 0xED};

void setup() {
  Serial.begin(9600);
  pinMode(PIN_RST, OUTPUT);
  digitalWrite(PIN_RST, LOW);          // hold reset low for at least 500 us
  delay(2);
  digitalWrite(PIN_RST, HIGH);
  delay(500);
  Ethernet.init(10);                   // CS on D10
  if (Ethernet.begin(mac) == 0) {
    Serial.println("DHCP failed: check the cable");
  } else {
    Serial.print("IP address: ");
    Serial.println(Ethernet.localIP());
  }
}

void loop() {
}
"""

SHIFT_SKETCH = """
// Send a slow square wave from the 5V Arduino through the TXB0108 so a 3.3V device sees it on A1.
// Wiring: VCCA -> 3V3, VCCB -> 5V, GND -> GND, B1 -> D2. Connect A1 to your 3.3V input; OE has a 10K pullup so it is enabled.
// The TXB0108 senses the direction by itself: it only suits push-pull signals, not I2C.

const int PIN_B1 = 2;

void setup() {
  pinMode(PIN_B1, OUTPUT);
}

void loop() {
  digitalWrite(PIN_B1, HIGH);
  delay(500);
  digitalWrite(PIN_B1, LOW);
  delay(500);
}
"""

VREF_SKETCH = """
// Read the two LM4040 references with the Arduino's 5V analog reference and print the volts.
// Wiring: VIN -> 5V, GND -> GND, 2.048 -> A0, 4.096 -> A1. The outputs are for measuring only: do not power anything from them.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v1 = analogRead(A0) * 5.0 / 1023.0;
  float v2 = analogRead(A1) * 5.0 / 1023.0;
  Serial.print("2.048 pin: ");
  Serial.print(v1, 3);
  Serial.print(" V   4.096 pin: ");
  Serial.print(v2, 3);
  Serial.println(" V");
  delay(1000);
}
"""

VCNL_SKETCH = """
// Read the VCNL4010 proximity and ambient light registers directly over I2C. Library-free: only Wire.
// Wiring: VIN -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA. Address 0x13.

#include <Wire.h>

const byte ADDR = 0x13;

void write8(byte reg, byte val) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

int read16(byte reg) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(ADDR, (byte)2);
  int hi = Wire.read();
  int lo = Wire.read();
  return (hi << 8) | lo;
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  write8(0x80, 0x07);        // command register: enable on-demand proximity and ambient light
}

void loop() {
  write8(0x80, 0x1F);        // start one proximity and one ambient measurement
  delay(10);
  Serial.print("proximity: ");
  Serial.print(read16(0x87));
  Serial.print("  ambient: ");
  Serial.println(read16(0x85));
  delay(300);
}
"""

if __name__ == "__main__":
    # ============================================================= 1. CP2105 Friend
    add_board(
        "adafruit-cp2105-friend", "Adafruit-CP2105-Friend-PCB", "Adafruit CP2105 Friend.brd",
        {"JP4": ["3V", "DSR1", "CTS1", "RTS1", "RX1", "TX1", "DTR1", "RI1"],
         "JP2": ["5V", "GND", "RI2", "DTR2", "TX2", "RX2", "RTS2", "CTS2"],
         "JP1": ["GND", "RX1", "T1", "R2", "TX2", "5V"]}, {},
        "CP2105 Friend USB to dual UART (Adafruit)", "module",
        "A Silicon Labs CP2105 USB-C to two serial ports board: an Enhanced port on the left header with modem control lines, a Standard port on the right header, and a minimal RX/TX row along the bottom edge.",
        ["UART", "USB"],
        [["Ports", "two UARTs from one USB port: Enhanced (left) and Standard (right) (product page)"],
         ["Enhanced port", "300 bps to 2.0 Mbps, 320 Byte receive and transmit buffers, 5 to 8 data bits (product page, guide)"],
         ["Standard port", "2400 bps to 921600 bps, 288 Byte receive and transmit buffers, 8 data bits (product page, guide)"],
         ["Chip supply", "1.8V, 3V ~ 3.6V; 17mA; USB 2.0 (product page)"],
         ["5V pins", "USB 5V, about 100mA peak (guide)"],
         ["3V pin", "3.3V regulator output, about 100mA peak (guide)"],
         ["Board", "28.9mm x 17.8mm x 5.1mm (product page)"]],
        ["The board is pre-programmed with the one-time 'modem signal' fuse: the modem control pins work as modem signals and cannot be used as GPIO (product page).",
         "The left header is the Enhanced port and the right header is the Standard port; the bottom row only carries the two RX/TX pairs plus 5V and GND (guide).",
         "RX is the board's receive input and TX its transmit output, as on any USB-serial adapter: cross them with your microcontroller's TX and RX (guide).",
         "The modem lines (DSR, CTS, RTS, DTR, RI) are active low (guide).",
         "The guide does not state the UART logic level: the board's 3.3V regulator feeds the chip, so treat the signals as 3.3V logic and use a level shifter to a 5V microcontroller (inferred, not from the guide).",
         "In this model the left-port pins carry a 1 suffix and the right-port pins a 2 suffix, to tell the two ports apart; the board's silkscreen prints plain RX, TX, DSR and so on (guide).",
         "The 5V pins give USB power and are not an input. The product page notes the board has no extra GPIO pads and no indicator LEDs."],
        srcs("6065", "Adafruit CP2105 Friend - USB to Dual UART Serial Converters",
             "two UART ports, baud rate ranges, buffer sizes, chip supply, board dimensions",
             "adafruit-cp2105-friend-usb-to-dual-uart-serial-converters", "pinouts", "Adafruit CP2105 Friend: pinouts",
             "5V, 3V, GND, Enhanced port pins, Standard port pins, bottom row RX/TX pins, baud rates",
             "Adafruit-CP2105-Friend-PCB", "Adafruit CP2105 Friend.brd",
             "board outline, holes, the three headers (net names RX1/TX1/DSR1... and the guide) and the CP2105 and USB-C positions"),
        {"3V": p_3vo(), "DSR1": ("sig_in", "Enhanced port Data Set Ready control input, active low (guide).", {}),
         "CTS1": ("sig_in", "Enhanced port Clear To Send control input, active low (guide).", {}),
         "RTS1": ("sig_out", "Enhanced port Ready To Send control output, active low (guide).", dict(drives_v=3.3)),
         "RX1": ("sig_in", "Enhanced port UART receive: receives the serial input. Also on the bottom edge as RX1 (guide).", {}),
         "TX1": ("sig_out", "Enhanced port UART transmit: sends the serial output. Also on the bottom edge as T1 (guide).", dict(drives_v=3.3)),
         "DTR1": ("sig_out", "Enhanced port Data Terminal Ready control output, active low (guide).", dict(drives_v=3.3)),
         "RI1": ("sig_in", "Enhanced port Ring Indicator control input, active low (guide).", {}),
         "5V": ("power", "5V from the USB port, about 100mA peak. An output: do not feed power into it (guide).", dict(volts=5.0)),
         "GND": GND,
         "RI2": ("sig_in", "Standard port Ring Indicator control input, active low (guide).", {}),
         "DTR2": ("sig_out", "Standard port Data Terminal Ready control output, active low (guide).", dict(drives_v=3.3)),
         "TX2": ("sig_out", "Standard port UART transmit. Also on the bottom edge as TX2 (guide).", dict(drives_v=3.3)),
         "RX2": ("sig_in", "Standard port UART receive. Also on the bottom edge as R2 (guide).", {}),
         "RTS2": ("sig_out", "Standard port Ready To Send control output, active low (guide).", dict(drives_v=3.3)),
         "CTS2": ("sig_in", "Standard port Clear To Send control input, active low (guide).", {}),
         "GND_2": ("gnd", "Ground on the bottom edge row (guide).", {}),
         "RX1_2": ("sig_in", "Bottom edge copy of the Enhanced port RX (Eagle net RX1, guide).", {}),
         "T1": ("sig_out", "Bottom edge copy of the Enhanced port TX (guide).", dict(drives_v=3.3)),
         "R2": ("sig_in", "Bottom edge copy of the Standard port RX (guide).", {}),
         "TX2_2": ("sig_out", "Bottom edge copy of the Standard port TX (guide).", dict(drives_v=3.3)),
         "5V_2": ("power", "5V from the USB port on the bottom edge row, an output (guide).", dict(volts=5.0))},
        [part("chip", "CP2105 USB to dual UART bridge (Eagle file X1)", "The Silicon Labs CP2105 bridge in a 24-pin 4mm QFN (Eagle file X1)."),
         part("usb", "USB Type C connector (Eagle file X2)", "The USB Type C receptacle (Eagle file X2).")],
        {"chip": "X1", "usb": "X2"}, None,
        dict(title="Bridge the console to a CP2105 port (ESP32)", fqbn="esp32:esp32:esp32", libraries=[]),
        "cp2105_bridge", CP_SKETCH,
        note=NOTE_NETS + " No Uno wiring: the UART signals are 3.3V logic.")

    # ============================================================= 2. TPS61169
    add_board(
        "adafruit-tps61169", "Adafruit-TPS61169-Constant-Current-Boost-Converter-PCB",
        "Adafruit TPS61169 Constant Current Boost Converter LED Driver.brd",
        {"JP1": ["VIN", "GND", "PWM", "L+", "LED-"]}, {"L+": "LP", "LED-": "LEDM"},
        "TPS61169 constant current boost converter for LEDs (Adafruit)", "module",
        "A TPS61169 boost converter that raises the voltage until a set current flows, to drive series LEDs, LED filaments or nOOds from a 3 to 5V supply, with a 4-switch current selector and a PWM dimming pin.",
        ["PWM", "power"],
        [["Output", "up to 40V and 400mA from a 3~5V input (product page)"],
         ["Default current", "25 mA with all DIP switches off (guide)"],
         ["DIP switch steps", "25 mA, 50 mA, 100 mA and 200 mA, added on top of the default (guide)"],
         ["PWM dimming", "recommended PWM frequency 5kHz to 100kHz; VFB = Duty * 204 mV (guide)"],
         ["Output current formula", "Iout = (Vin * 1.2A * 0.9 efficiency) / Vout (guide)"],
         ["Board", "25.2mm x 19.0mm x 10.1mm (product page)"]],
        ["The board is for 12V, 24V or several LEDs in series: it is not meant for powering a single 3V LED (guide).",
         "It is a constant current source, not a fixed-voltage supply: it cannot power anything that needs a stable voltage (guide).",
         "A DIP switch is on when slid to the left towards the ON label, and each switch adds to the default 25 mA (guide).",
         "With a PWM frequency below 5kHz the signal is outside the low pass filter's range: the Arduino's default 490Hz analogWrite is too slow, so the sketch speeds up Timer1 (guide).",
         "The same signals also appear on two 3.5mm terminal blocks (input + / -, CC Out + / -); the terminal blocks are drawn but not listed as pins (guide).",
         "In this model LP (L+) is the pad that goes to the LED anode and LEDM (LED-) the pad that goes to the LED cathode (guide). The Eagle file names the L+ net '+24V'."],
        srcs("6354", "Adafruit TPS61169 Constant Current Boost Converter for LEDs",
             "40V and 400mA from 3~5V input, board dimensions",
             "adafruit-tps61169-constant-current-boost-converter-for-leds", "pinouts", "Adafruit TPS61169 Constant Current Boost Converter: pinouts",
             "Vin, G, L+, LED-, PWM, DIP switch current steps, PWM frequency and Iout formula",
             "Adafruit-TPS61169-Constant-Current-Boost-Converter-PCB", "Adafruit TPS61169 Constant Current Boost Converter LED Driver.brd",
             "board outline, holes, the 5-pin header (labels from the guide and Eagle nets), the two terminal blocks and the chip, inductor, diode and switch positions"),
        {"VIN": ("power", "Power in, 3V to 5V DC. Also on the + terminal of the left terminal block (guide, product page).", dict(accepts=[3.0, 5.0])),
         "GND": GND,
         "PWM": ("sig_in", "PWM dimming input: the duty cycle sets the total output current. 5kHz to 100kHz recommended (guide).", {}),
         "LP": ("analog", "LED constant-current output +: connect the LED anode. Also on the CC Out + terminal (guide).", {}),
         "LEDM": ("analog", "LED return: connect the LED cathode. Also on the CC Out - terminal (guide).", {})},
        [part("chip", "TPS61169 boost converter (Eagle file U3)", "The TPS61169 LED boost converter (Eagle file U3)."),
         part("inductor", "Power inductor (Eagle file L1)", "The 5x5mm boost inductor (Eagle file L1)."),
         part("diode", "Schottky diode (Eagle file D2)", "The PMEG4010ER Schottky diode (Eagle file D2)."),
         part("dip", "Current select DIP switch (Eagle file SW2)", "The four-way DIP switch that adds 25, 50, 100 and 200 mA of output current (guide).")],
        {"chip": "U3", "inductor": "L1", "diode": "D2", "dip": "SW2"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="PWM", to=f"{UNO}:D9")],
        dict(title="Ramp LED brightness with 31kHz PWM", fqbn="arduino:avr:uno", libraries=[]),
        "tps61169_dimming", LED_SKETCH,
        note=NOTE_NETS + " The two terminal blocks are drawn as pads.")

    # ============================================================= 3. Wiz5500
    add_board(
        "adafruit-wiz5500-ethernet", "Adafruit-Wiz5500-Ethernet-Co-Processor-Breakout-Board-PCB",
        "Adafruit-Wiz5500-Ethernet-Co-Processor-Breakout-Board.brd",
        {"JP1": ["VIN", "3V", "GND", "SCK", "MISO", "MOSI", "CS", "IRQ", "RST"]}, {},
        "Wiz5500 Ethernet co-processor breakout (Adafruit)", "module",
        "A WIZnet W5500 SPI Ethernet controller on a breakout with an RJ45 jack, 3.3V regulator and level shifting, used through the Arduino Ethernet library or CircuitPython.",
        ["SPI", "Ethernet"],
        [["Interface", "SPI plus a single CS pin (product page)"],
         ["Mode jumpers", "M2, M1, M0 on the back; all open gives 10BT half-duplex, auto-negotiation disabled (guide)"],
         ["Reset", "hold RST low for at least 500 us (guide)"],
         ["3V pin", "3.3V from the regulator, up to 100mA (guide)"],
         ["Board", "45.0mm x 26.6mm x 15.5mm (product page)"]],
        ["Give VIN the same voltage as your microcontroller's logic: 3V for a Feather, 5V for an Arduino (guide).",
         "The three mode jumpers on the back select the W5500 link mode: with all open the chip is set to 10BT half-duplex with auto-negotiation disabled (guide).",
         "The RJ45 jack has a yellow LED for speed and a green LED for network connectivity: if either is off there is a network problem (guide).",
         "IRQ is the interrupt pin, active low by default (guide).",
         "The Eagle file shows a 74HC4050 level shifter on the inputs and a 74AHC1G125 buffer on MISO, all powered from the 3.3V rail: the outputs swing to 3.3V. That detail is from the Eagle nets, not from the guide."],
        srcs("6348", "Adafruit Wiz5500 Ethernet Co-Processor Breakout Board",
             "W5500 chip, SPI plus CS, board dimensions",
             "adafruit-wiz5500-ethernet-co-processor-breakout-board", "pinouts", "Adafruit Wiz5500 Ethernet Co-Processor Breakout Board: pinouts",
             "VIN, 3.3V, GND, SCK, MISO, MOSI, CS, RST, IRQ, mode jumpers, Ethernet LEDs",
             "Adafruit-Wiz5500-Ethernet-Co-Processor-Breakout-Board-PCB", "Adafruit-Wiz5500-Ethernet-Co-Processor-Breakout-Board.brd",
             "board outline, holes, the 9-pin header (labels from the guide and Eagle nets) and the W5500, level shifter, regulator, crystal and RJ45 positions"),
        {"VIN": ("power", "Power in: connect to the same power as your microcontroller's logic level, 3V or 5V (guide).", dict(accepts=[3.0, 5.0])),
         "3V": p_3vo(),
         "GND": GND,
         "SCK": ("sig_in", "SPI clock input (guide).", {}),
         "MISO": ("sig_out", "SPI MISO: microcontroller in, serial out (guide).", dict(drives_v=3.3)),
         "MOSI": ("sig_in", "SPI MOSI: microcontroller out, serial in (guide).", {}),
         "CS": ("sig_in", "SPI chip select (guide).", {}),
         "IRQ": ("sig_out", "Interrupt pin, active low by default (guide).", dict(drives_v=3.3)),
         "RST": ("sig_in", "Reset: hold low at least 500 us to reset the board (guide).", {})},
        [part("chip", "W5500 Ethernet controller (Eagle file U$1)", "The WIZnet W5500 in a 48-pin LQFP (Eagle file U$1)."),
         part("regulator", "3.3V regulator (Eagle file U2)", "The AP2112K-3.3 regulator that makes 3V from VIN (Eagle file U2).")],
        {"chip": "U$1", "regulator": "U2"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SCK", to=f"{UNO}:D13"),
         dict(pin="MISO", to=f"{UNO}:D12"), dict(pin="MOSI", to=f"{UNO}:D11"), dict(pin="CS", to=f"{UNO}:D10"),
         dict(pin="RST", to=f"{UNO}:D9")],
        dict(title="Get a DHCP address over Ethernet", fqbn="arduino:avr:uno", libraries=["Ethernet"]),
        "wiz5500_dhcp", ETH_SKETCH,
        note=NOTE_NETS + " The W5500 is a simplified box; the RJ45 jack is a through-hole part and is drawn as pads.")

    # ============================================================= 4. SEN6x
    add_board(
        "adafruit-sen6x-breakout", "Adafruit-SEN6x-Breakout-PCB", "Adafruit SEN6x Breakout.brd",
        {"JP1": ["VIN", "3Vo", "GND", "SCL", "SDA"]}, {},
        "SEN6x adapter breakout for Sensirion SEN66 (Adafruit, STEMMA QT)", "module",
        "An adapter that connects a Sensirion SEN6x environmental sensor node to STEMMA QT / Qwiic, with a 3.3V regulator and level shifter and a JST GH 6-pin socket for the sensor cable.",
        ["I2C", "STEMMA QT"],
        [["Address", "0x6B for the SEN6x family; 0x6C for the SEN60 (guide)"],
         ["Power", "VIN is regulated to 3.3V for the sensor; 3Vo gives up to 100mA (guide)"],
         ["I2C logic", "3-5V, 10K pullups (guide)"],
         ["Sensor cable", "JST GH 6-pin socket (sensor and cable not included) (guide)"],
         ["Board", "25.6mm x 17.8mm x 5.9mm (product page)"]],
        ["The board comes without the JST GH cable and without a SEN6x sensor (guide).",
         "Give VIN the same voltage as your microcontroller's logic: 5V for an Arduino (guide).",
         "The default I2C address is 0x6B, except for the SEN60 which is at 0x6C (guide).",
         "The SEN6x itself needs 3V power and logic: this board is the regulator and level shifter in between (product page).",
         "The LED jumper on the back cuts power to the green on-LED when its trace is cut (guide)."],
        srcs("6331", "Adafruit SEN6x Breakout for Sensirion SEN66 - STEMMA QT / Qwiic",
             "adapter for SEN6x sensors, 3.3V regulator and level shifter, board dimensions",
             "adafruit-sen6x-breakout", "pinouts", "Adafruit SEN6x Breakout: pinouts",
             "VIN, 3Vo, GND, SCL, SDA, default I2C addresses, JST GH connector, power LED jumper",
             "Adafruit-SEN6x-Breakout-PCB", "Adafruit SEN6x Breakout.brd",
             "board outline, holes, the 5-pin header (labels from the guide and Eagle nets) and the regulator, level shifter and connector positions"),
        {"VIN": ("power", "Power in, 3-5V: give it the same power as your microcontroller's logic level (guide).", dict(accepts=[3.0, 5.0])),
         "3Vo": p_3vo(),
         "GND": GND, "SCL": SCL_QT, "SDA": SDA_QT},
        [part("regulator", "3.3V regulator (Eagle file U2)", "The AP2127K-3.3 regulator that makes 3.3V (Eagle file U2)."),
         part("shifter", "I2C level shifter (Eagle file Q2)", "The BSS138 dual MOSFET that shifts the I2C lines (Eagle file Q2)."),
         part("gh", "JST GH 6-pin sensor socket (Eagle file X1)", "The JST GH 6-pin socket for the SEN6x cable (Eagle file X1)."),
         part("qt1", "STEMMA QT connector (Eagle file CONN1)", "A STEMMA QT / Qwiic JST SH 4-pin connector (Eagle file CONN1)."),
         part("qt2", "STEMMA QT connector (Eagle file CONN2)", "The second STEMMA QT connector for daisy chaining (Eagle file CONN2).")],
        {"regulator": "U2", "shifter": "Q2", "gh": "X1", "qt1": "CONN1", "qt2": "CONN2"},
        SENSOR_WIRING, sensor_code("Scan for the SEN6x on the I2C bus"),
        "scan_sen6x", scan_sketch("Adafruit SEN6x Breakout with a SEN6x sensor on the GH socket.", "Expect 0x6B (0x6C for a SEN60)."),
        note=NOTE_NETS)

    # ============================================================= 5. SEN5x adapter
    add_board(
        "adafruit-sen5x-adapter", "Adafruit-SEN5x-Adapter-Breakout-PCB", "Adafruit SEN5x Adapter Breakout.brd",
        {"JP1": ["VIN", "GND", "SCL", "SDA"]}, {},
        "SEN54 / SEN55 adapter breakout (Adafruit, STEMMA QT)", "module",
        "An adapter that connects a Sensirion SEN54 or SEN55 environmental sensor node to STEMMA QT / Qwiic, with a JST GH 6-pin socket for the sensor cable and a level shifter for the I2C lines.",
        ["I2C", "STEMMA QT"],
        [["Address", "0x69 (guide)"],
         ["Power", "VIN: same as your microcontroller's logic level, 5V for an Arduino (guide)"],
         ["I2C logic", "3-5V, 10K pullups (guide)"],
         ["Sensor cable", "JST GH 6-pin socket (sensor and cable not included) (guide)"]],
        ["The board comes without the JST GH cable and without a SEN5x sensor (guide).",
         "The SEN5x sensor needs 5V power, which this board passes on, and the board level shifts the I2C lines (product page).",
         "The default I2C address of the SEN5x sensors is 0x69 (guide).",
         "The LED jumper on the back cuts power to the green on-LED when its trace is cut (guide)."],
        srcs("5964", "Adafruit SEN54 or SEN55 Adapter Breakout - STEMMA QT / Qwiic",
             "adapter for SEN54 and SEN55 sensors, 5V power requirement, JST GH socket",
             "adafruit-sen54-or-sen55-adapter-breakout", "pinouts", "Adafruit SEN54 or SEN55 Adapter Breakout: pinouts",
             "Vin, GND, SCL, SDA, default I2C address 0x69, JST GH connector, power LED jumper",
             "Adafruit-SEN5x-Adapter-Breakout-PCB", "Adafruit SEN5x Adapter Breakout.brd",
             "board outline, holes, the 4-pin header (labels from the guide and Eagle nets) and the converter and connector positions"),
        {"VIN": ("power", "Power in: give it the same power as your microcontroller's logic level, 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND, "SCL": SCL_QT, "SDA": SDA_QT},
        [part("gh", "JST GH 6-pin sensor socket (Eagle file X1)", "The JST GH 6-pin socket for the SEN5x cable (Eagle file X1)."),
         part("qt1", "STEMMA QT connector (Eagle file CONN3)", "A STEMMA QT / Qwiic JST SH 4-pin connector (Eagle file CONN3)."),
         part("qt2", "STEMMA QT connector (Eagle file CONN4)", "The second STEMMA QT connector for daisy chaining (Eagle file CONN4).")],
        {"gh": "X1", "qt1": "CONN3", "qt2": "CONN4"},
        SENSOR_WIRING, sensor_code("Scan for the SEN5x on the I2C bus"),
        "scan_sen5x", scan_sketch("Adafruit SEN54 or SEN55 Adapter Breakout with a sensor on the GH socket.", "Expect 0x69."),
        note=NOTE_NETS + " The Eagle file calls the first pad VCC; the guide calls it Vin.")

    # ============================================================= 6. TXB0108
    add_board(
        "adafruit-txb0108", "Adafruit-TXB0108-PCB", "Adafruit TXB0108.brd",
        {"JP1": ["VCCB", "B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "GND"],
         "JP2": ["OE", "A8", "A7", "A6", "A5", "A4", "A3", "A2", "A1", "VCCA"]}, {},
        "TXB0108 8-channel bi-directional level shifter (Adafruit)", "module",
        "A TXB0108 8-bit auto-direction level converter on a breadboard-friendly board with 0.1uF caps on both sides and a pullup on the output enable pin.",
        ["logic", "level shifter"],
        [["Channels", "8, bi-directional with automatic direction sensing (product page)"],
         ["Output enable", "10K pull-up on OE (product page)"],
         ["Bypass", "0.1uF caps on both sides (product page)"],
         ["Supply range, silkscreen", "VCCA 1.2-3.6V and VCCB 1.7-5.5V (board silkscreen, in the Eagle file)"]],
        ["The chip does not work well with I2C: its strong pullups confuse the auto-direction sensing. Any pullups you add should be at least 50K ohm (product page).",
         "The outputs are weak: they cannot drive LEDs or long cables, the board is meant to sit between two logic chips (product page).",
         "The A side takes the lower voltage and the B side the higher one: the silkscreen prints 1.2-3.6V for VCCA and 1.7-5.5V for VCCB (Eagle file).",
         "OE has a 10K pullup, so the chip is enabled out of the box (product page)."],
        [S("Adafruit product 395: 8-channel Bi-directional Logic Level Converter - TXB0108", PRODUCT + "395",
           "8-channel bi-directional auto-direction shifting, I2C caveat, 10K OE pullup, 0.1uF caps"),
         S("TI TXB0108 datasheet", "https://www.ti.com/lit/ds/symlink/txb0108.pdf", "the chip's behaviour (linked from the product page)"),
         S("Adafruit Eagle file (Adafruit-TXB0108-PCB, Adafruit TXB0108.brd)", GH + "Adafruit-TXB0108-PCB",
           "board outline, both 10-pin headers (labels are the board's silkscreen text) and the TSSOP-20 chip position")],
        {"VCCB": ("power", "B-side supply: the higher voltage, 1.7V to 5.5V by the silkscreen (Eagle file).", dict(accepts=[1.7, 5.5])),
         **{f"B{i}": ("io", f"B-side channel {i}: bi-directional, direction sensed automatically (product page).", {}) for i in range(1, 9)},
         "GND": GND,
         "OE": ("sig_in", "Output enable, pulled up by a 10K resistor so the chip is on by default (product page).", {}),
         **{f"A{i}": ("io", f"A-side channel {i}: bi-directional, direction sensed automatically (product page).", {}) for i in range(1, 9)},
         "VCCA": ("power", "A-side supply: the lower voltage, 1.2V to 3.6V by the silkscreen (Eagle file).", dict(accepts=[1.2, 3.6]))},
        [part("chip", "TXB0108 level translator (Eagle file U1)", "The TXB0108 in a TSSOP-20 package (Eagle file U1).")],
        {"chip": "U1"},
        [dict(pin="VCCA", to=f"{UNO}:3V3"), dict(pin="VCCB", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
         dict(pin="B1", to=f"{UNO}:D2")],
        dict(title="Blink a signal through the level shifter", fqbn="arduino:avr:uno", libraries=[]),
        "txb0108_blink", SHIFT_SKETCH,
        note="Header pads are named from the board's silkscreen text in the Eagle file. Pad 1 of the first header is VCCB and pad 1 of the second is OE.")

    # ============================================================= 7. LM4040
    add_board(
        "adafruit-lm4040-vref", "Adafruit-LM4040-Voltage-Reference-PCB", "Adafruit LM4040.brd",
        {"JP1": ["VIN", "GND", "2.048", "4.096"]}, {"2.048": "V2048", "4.096": "V4096"},
        "Precision LM4040 voltage reference breakout, 2.048V and 4.096V (Adafruit)", "module",
        "Two LM4040 shunt voltage references, 2.048V and 4.096V, each with a 750 ohm bias resistor and 0.1% accuracy, on a four-pin breakout for checking meters and ADCs.",
        ["analog"],
        [["References", "2.048V and 4.096V, 0.1% accuracy (product page)"],
         ["Bias", "750 ohm resistor per reference (product page)"],
         ["Power", "about 5V-12V, or 3V if only the 2V reference is used (product page)"],
         ["Board", "16mm x 12.5mm x 2.5mm (product page)"]],
        ["These are not regulators: you cannot power anything from the outputs, they are for measuring only (product page).",
         "The 4.096V reference needs VIN above its voltage plus the drop across the bias resistor: use 5V or more (product page).",
         "The chips are the LM4040AIM3-2.0 and LM4040AIM3-4.1 in SOT-23 (Eagle file); the product page links the LM4040 datasheet."],
        [S("Adafruit product 2200: Precision LM4040 Voltage Reference Breakout - 2.048V and 4.096V", PRODUCT + "2200",
           "two shunt references, 750 ohm bias resistors, 0.1% accuracy, 5V-12V power, board dimensions"),
         S("Adafruit Eagle file (Adafruit-LM4040-Voltage-Reference-PCB, Adafruit LM4040.brd)", GH + "Adafruit-LM4040-Voltage-Reference-PCB",
           "board outline, 4-pin header (labels are the silkscreen text) and the two SOT-23 references")],
        {"VIN": ("power", "Power in: about 5V-12V, or 3V if you only use the 2.048V reference (product page).", dict(accepts=[3.0, 12.0])),
         "GND": GND,
         "V2048": ("analog", "2.048V reference output, 0.1% accuracy; for measuring only, a good reference for 3.3V systems (product page).", {}),
         "V4096": ("analog", "4.096V reference output, 0.1% accuracy; for measuring only, a good reference for 5V systems (product page).", {})},
        [part("ref1", "LM4040 2.048V reference (Eagle file D1)", "The LM4040AIM3-2.0 shunt reference (Eagle file D1)."),
         part("ref2", "LM4040 4.096V reference (Eagle file D2)", "The LM4040AIM3-4.1 shunt reference (Eagle file D2).")],
        {"ref1": "D1", "ref2": "D2"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="V2048", to=f"{UNO}:A0"),
         dict(pin="V4096", to=f"{UNO}:A1")],
        dict(title="Measure the two references", fqbn="arduino:avr:uno", libraries=[]),
        "lm4040_measure", VREF_SKETCH,
        note="Header pads are named from the silkscreen text in the Eagle file.")

    # ============================================================= 8. VCNL4010
    add_board(
        "adafruit-vcnl4010", "Adafruit-VCNL40X0-PCB", "Adafruit VCNL4010.brd",
        {"JP2": ["INT", "SDA", "SCL", "GND", "3Vo", "VIN"]}, {},
        "VCNL4010 proximity and light sensor breakout (Adafruit)", "sensor",
        "A Vishay VCNL4010 proximity and ambient light sensor with a 3.3V regulator so it works with 3V or 5V logic, on a six-pin I2C breakout.",
        ["I2C"],
        [["Proximity range", "no more than 200mm; works best at about 10-150mm (product page)"],
         ["Address", "I2C 7-bit address 0x13 (product page)"],
         ["Power", "3-5VDC on VIN, regulated to 3.3V; 3Vo gives up to 50mA (guide)"],
         ["PCB", "18mm x 16.5mm, thickness 1.75mm (product page)"]],
        ["The INT pin is an interrupt output that alerts when the sensor detects something, but it is not used by Adafruit's library code (guide).",
         "SCL and SDA take 3V or 5V logic and have a weak pullup to VIN (guide).",
         "Newer boards have the Adafruit Pinguin silkscreen; older ones have vector fonts: both are electrically identical (product page). The Eagle file used here is the older 2016 revision of the layout."],
        srcs("466", "VCNL4010 Proximity/Light sensor",
             "proximity range, I2C address, PCB dimensions, 5V compliance",
             "using-vcnl4010-proximity-sensor", "pinouts", "Using the VCNL4010 Proximity Sensor: pinouts",
             "Vin, 3Vo, GND, SCL, SDA, INT",
             "Adafruit-VCNL40X0-PCB", "Adafruit VCNL4010.brd",
             "board outline, holes, the 6-pin header (labels from the guide and silkscreen) and the sensor and regulator positions"),
        {"INT": ("sig_out", "Interrupt output, alerts when the sensor detects something (guide).", dict(drives_v=3.3)),
         "SDA": SDA_QT, "SCL": SCL_QT, "GND": GND,
         "3Vo": ("power", "3.3V output of the onboard regulator, up to 50mA (guide). Do not feed power into it.", dict(volts=3.3)),
         "VIN": ("power", "Power in, 3-5VDC: give it the same power as your microcontroller's logic level (guide).", dict(accepts=[3.0, 5.0]))},
        [part("sensor", "VCNL4010 sensor (Eagle file U1)", "The VCNL4010 proximity and ambient light sensor (Eagle file U1)."),
         part("regulator", "3.3V regulator (Eagle file U2)", "The MIC5225-3.3 regulator (Eagle file U2).")],
        {"sensor": "U1", "regulator": "U2"},
        SENSOR_WIRING, dict(title="Read proximity and ambient light", fqbn="arduino:avr:uno", libraries=[]),
        "vcnl4010_read", VCNL_SKETCH,
        note="Header pad labels are the silkscreen text and the Eagle net names. This is the 2016 layout of the board.")
