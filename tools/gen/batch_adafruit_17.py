"""Batch: Adafruit TPS65131 split supply, CH9328 UART keyboard, TSMP96000 IR, A4988 stepper driver, HV UPDI Friend,
RS232 Pal (adafruit5 group, third run, round 15, batch 17).

Same method as batch_adafruit_6.py (whose helpers it imports): geometry from Adafruit's Eagle .brd files, pin
labels from the guides and the silkscreen text / Eagle net names, pin texts from the adafruit.com product page and the
learn.adafruit.com guide named in each part's sources.

    python batch_adafruit_17.py <folder with <repo>/<file>.brd>
"""
from batch_adafruit_6 import (add_board, srcs, part, GND, UNO)

NOTE_NETS = "Header pads are named from the guide and the Eagle net names where the silkscreen is drawn as shapes."

SPLIT_SKETCH = """
// Switch the TPS65131 split supply on and off from a pin, once a second.
// Wiring: VIN -> 5V, GND -> GND, EN -> D2. Measure V+ and V- against GND with a multimeter while it blinks.
// Tying EN to GND disables the converter (guide).

const int PIN_EN = 2;

void setup() {
  pinMode(PIN_EN, OUTPUT);
}

void loop() {
  digitalWrite(PIN_EN, HIGH);   // rails on
  delay(1000);
  digitalWrite(PIN_EN, LOW);    // rails off
  delay(1000);
}
"""

CH_SKETCH = """
// Type "Hello from the CH9328" on the host computer through the CH9328 UART to HID keyboard board, from an ESP32.
// Wiring: ESP32 GPIO 17 (TX) -> board RX, ESP32 GND -> board GND. The board is powered from its own USB-C port.
// Set the mode switches (2, 3, 4 all ON = mode 0, plain ASCII) before plugging the board in. The CH9328 reads 9600 baud serial.

void setup() {
  Serial1.begin(9600, SERIAL_8N1, -1, 17);   // TX only on GPIO 17
  delay(3000);                               // let the host enumerate the keyboard
  Serial1.println("Hello from the CH9328");
}

void loop() {
}
"""

IR_SKETCH = """
// Print the length of each low pulse from the TSMP96000 receiver (a remote's button press shows as a burst).
// Wiring: V+ -> 5V, GND -> GND, SIG -> D2. The board outputs the demodulated signal for 20 to 60KHz carriers.

const int PIN_SIG = 2;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_SIG, INPUT);
}

void loop() {
  unsigned long low = pulseIn(PIN_SIG, LOW, 100000UL);
  if (low) {
    Serial.print("pulse low for ");
    Serial.print(low);
    Serial.println(" us");
  }
}
"""

STEP_SKETCH = """
// Spin a stepper one revolution each way with the A4988 breakout, no library.
// Wiring: VDD -> 5V, GND -> GND, STEP -> D2, DIR -> D3, EN -> D4, RST -> D5, SLP -> D6. Motor power (8V to 35V) goes to the + and GND
// terminal block pins, never to the Arduino. MS1, MS2 and MS3 are left open: 1/16 microstepping, so 200 * 16 steps per turn.

const int PIN_STEP = 2;
const int PIN_DIR = 3;
const int PIN_EN = 4;
const int PIN_RST = 5;
const int PIN_SLP = 6;
const int STEPS_PER_REV = 200 * 16;

void setup() {
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_EN, OUTPUT);
  pinMode(PIN_RST, OUTPUT);
  pinMode(PIN_SLP, OUTPUT);
  digitalWrite(PIN_RST, HIGH);   // out of reset
  digitalWrite(PIN_SLP, HIGH);   // not asleep
  digitalWrite(PIN_EN, LOW);     // outputs enabled (EN high disables them)
}

void turn(bool clockwise) {
  digitalWrite(PIN_DIR, clockwise ? HIGH : LOW);   // high turns the motor clockwise
  for (int i = 0; i < STEPS_PER_REV; i++) {
    digitalWrite(PIN_STEP, HIGH);
    delayMicroseconds(200);
    digitalWrite(PIN_STEP, LOW);
    delayMicroseconds(200);
  }
}

void loop() {
  turn(true);
  delay(500);
  turn(false);
  delay(500);
}
"""

RS_SKETCH = """
// Loop-back test for the RS232 Pal: send text out channel 1 and read it back. Join the HV side T1 and R1 pins with a wire.
// Wiring: VIN -> 5V, GND -> GND, LV side T1 <- D11 (Arduino TX), LV side R1 -> D10 (Arduino RX).

#include <SoftwareSerial.h>

SoftwareSerial rs(10, 11);   // RX on D10, TX on D11

void setup() {
  Serial.begin(9600);
  rs.begin(9600);
}

void loop() {
  rs.println("hello RS-232");
  delay(200);
  while (rs.available()) Serial.write(rs.read());
  delay(1000);
}
"""

UPDI_SKETCH = """
// Send a test byte to the UPDI pin once a second and watch the red TX LED blink on the High Voltage UPDI Friend.
// Wiring: the board is a USB serial programmer: no microcontroller wiring is needed for this test. This sketch only
// sends a byte on the Uno's own serial port so the sketch compiles; to program a chip use the megaTinyCore "Serial UPDI" option.

void setup() {
  Serial.begin(115200);
}

void loop() {
  Serial.write(0x55);
  delay(1000);
}
"""

if __name__ == "__main__":
    # ============================================================= 1. TPS65131
    add_board(
        "adafruit-tps65131", "Adafruit-TPS65131-Split-Power-Supply-PCB", "Adafruit TPS65131 Split Power Supply.brd",
        {"JP2": ["V+", "GND", "VIN", "GND", "EN", "GND", "V-"]}, {"V+": "VPOS", "V-": "VNEG"},
        "TPS65131 split power supply boost converter, +6~15V / -6~-15V (Adafruit)", "module",
        "A TPS65131 boost converter that makes a positive and a negative rail from one 3 to 5.5V input, each set with a trimmer pot, on a 7-pin breadboard-friendly board.",
        ["power"],
        [["Input", "3 to 5.5V (product page)"],
         ["Positive rail", "+6V to +15V, set by a trimmer pot (product page)"],
         ["Negative rail", "-6V to -15V, set by a trimmer pot (product page)"],
         ["Output current", "150mA from each rail, assuming +12/-12V from 4.5V input (product page)"],
         ["Trimmer accuracy", "about +/-0.5V variance on the bookend values (guide)"],
         ["Board", "28.0mm x 19.0mm x 3.5mm (product page)"]],
        ["The rails are somewhat approximate: the trimmer pots vary, so expect about 0.5V of variance at the ends of the range (product page).",
         "The board is not good for a motor: it is meant for biasing or powering analog or digital electronics (product page).",
         "Tie EN to GND to disable the TPS65131 (guide).",
         "The header has three GND pins (Eagle file); in this model they are GND, GND_2 and GND_2_2."],
        srcs("6280", "Adafruit TPS65131 Split Power Supply Boost Converter - +6~15 / -6V~-15V",
             "input 3 to 5.5V, adjustable +/- rails, 150mA per rail, board dimensions",
             "adafruit-tps65131-split-power-supply-boost-converter", "pinouts", "Adafruit TPS65131 Split Power Supply Boost Converter: pinouts",
             "Vin, V+, V-, GND, EN, trimmer pots, output ranges",
             "Adafruit-TPS65131-Split-Power-Supply-PCB", "Adafruit TPS65131 Split Power Supply.brd",
             "board outline, holes, the 7-pin header (labels from the guide and Eagle nets) and the chip, inductor, diode and trimmer positions"),
        {"VPOS": ("analog", "Positive output, adjustable from +6V to +15V with the left trimmer, up to 150mA (guide, product page).", {}),
         "GND": GND,
         "VIN": ("power", "Power input, 3V to 5.5V (guide).", dict(accepts=[3.0, 5.5])),
         "GND_2": ("gnd", "Ground, joined to the other GND pads (Eagle file).", {}),
         "EN": ("sig_in", "Enable: tie to GND to disable the TPS65131 (guide).", {}),
         "GND_2_2": ("gnd", "Ground, joined to the other GND pads (Eagle file).", {}),
         "VNEG": ("analog", "Negative output, adjustable from -6V to -15V with the right trimmer, up to 150mA (guide, product page).", {})},
        [part("chip", "TPS65131 converter (Eagle file U1)", "The TPS65131 dual-output boost converter (Eagle file U1)."),
         part("trim_pos", "Positive trimmer pot (Eagle file VR1)", "The 100K trimmer that sets the positive rail (Eagle file VR1)."),
         part("trim_neg", "Negative trimmer pot (Eagle file VR2)", "The 100K trimmer that sets the negative rail (Eagle file VR2).")],
        {"chip": "U1", "trim_pos": "VR1", "trim_neg": "VR2"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="EN", to=f"{UNO}:D2")],
        dict(title="Switch the split supply on and off", fqbn="arduino:avr:uno", libraries=[]),
        "tps65131_enable", SPLIT_SKETCH,
        note=NOTE_NETS)

    # ============================================================= 2. CH9328
    add_board(
        "adafruit-ch9328", "Adafruit-CH9328-Breakout-PCB", "Adafruit CH9328 UART to HID Keyboard Breakout.brd",
        {"JP1": ["VCC", "GND", "RX", "RST"]}, {},
        "CH9328 UART to HID keyboard breakout (Adafruit)", "module",
        "A WCH CH9328 that turns serial text from any UART into USB HID keystrokes, on a USB-C board with a JST SH port, four mode switches and activity LEDs.",
        ["UART", "USB"],
        [["Serial input", "9600 baud 3V logic (product page)"],
         ["Modes", "0 to 3 chosen with switches 2, 3 and 4; mode 3 sends raw 8-byte HID reports (guide)"],
         ["VCC output", "5V from USB by default; a back jumper can switch it to 3V (guide)"],
         ["Board", "26.4mm x 20.3mm x 4.6mm (product page)"]],
        ["Choose the mode with the switches before powering the board up (product page).",
         "RX is the input: connect it to the UART TX pin of your microcontroller. The serial signal is 9600 baud, 3V logic (product page, guide).",
         "VCC is a power output taken from the USB-C port, not an input: it is 5V by default. Cutting the 5V pad and closing the 3V pad on the back changes it to 3V (guide).",
         "The yellow HID LED lights when USB setup is complete; the red USB LED lights when serial data arrives on RX (guide).",
         "The JST SH port carries GND (black), VCC (red) and RX (white) (guide)."],
        srcs("5973", "Adafruit CH9328 UART to HID Keyboard Breakout",
             "UART to HID keyboard, 9600 baud 3V logic, mode switches, board dimensions",
             "adafruit-ch9328-uart-to-hid-keyboard-breakout", "pinouts", "Adafruit CH9328 UART to HID Keyboard Breakout: pinouts",
             "VCC, GND, RX, RST, JST SH port, mode switches, VCC jumper, status LEDs",
             "Adafruit-CH9328-Breakout-PCB", "Adafruit CH9328 UART to HID Keyboard Breakout.brd",
             "board outline, holes, the 4-pin header (labels from the guide and Eagle nets), USB-C, chip and switch positions"),
        {"VCC": ("power", "Power output from the USB-C port, 5V by default. Do not feed power into it (guide).", dict(volts=5.0)),
         "GND": GND,
         "RX": ("sig_in", "UART receive input: connect to the UART TX output of your microcontroller (guide).", {}),
         "RST": ("sig_in", "Reset line: set low for a hard reset (guide).", {})},
        [part("chip", "CH9328 (Eagle file IC2)", "The WCH CH9328 UART to HID chip in a narrow SO-16 (Eagle file IC2)."),
         part("usb", "USB Type C connector (Eagle file X6)", "The USB Type C receptacle (Eagle file X6)."),
         part("dip", "Mode DIP switch (Eagle file SW2)", "The four-way switch: switch 1 is upload speed, switches 2 to 4 pick the mode (guide)."),
         part("jst", "JST SH 3-pin port (Eagle file X1)", "The JST SH port with GND, VCC and RX (guide).")],
        {"chip": "IC2", "usb": "X6", "dip": "SW2", "jst": "X1"}, None,
        dict(title="Type a line over the CH9328 (ESP32)", fqbn="esp32:esp32:esp32", libraries=[]),
        "ch9328_hello", CH_SKETCH,
        note=NOTE_NETS + " No Uno wiring: the serial input is 3V logic.")

    # ============================================================= 3. TSMP96000
    add_board(
        "adafruit-tsmp96000", "Adafruit-TSMP96000-Breakout-PCB", "Adafruit TSMP96000 Code Learning IR Breakout.brd",
        {"JP2": ["Sig", "V+", "GND"]}, {"Sig": "SIG", "V+": "VPLUS"},
        "TSMP96000 code learning IR receiver breakout (Adafruit, STEMMA JST PH)", "sensor",
        "A Vishay TSMP96000 infrared receiver that reads IR remote signals from 20 to 60KHz and passes on the carrier for analysis, on a board with a 3-pin header and a STEMMA JST PH port.",
        ["GPIO"],
        [["Carrier range", "20 to 60KHz (product page, guide)"],
         ["Power", "3~5VDC on V+ (product page)"],
         ["Board", "25.4mm x 17.7mm x 7.1mm (product page)"]],
        ["Unlike the 38KHz STEMMA IR receiver, this one reads any carrier from 20 to 60KHz: use it where you do not know the remote's frequency (product page).",
         "The Sig pin carries the demodulated signal and the carrier for analysis: your microcontroller still has to decode it (guide).",
         "The red Sig LED shows received IR; the green ON LED shows power. Each LED has a jumper on the back that can be cut (guide).",
         "The JST PH port carries GND (black), V+ (red) and Sig (white) (guide). The board has a second 3-pin header on the edge with the same signals; it is drawn but not listed."],
        srcs("5970", "Adafruit TSMP96000 Code Learning Infrared IR Receiver Breakout - STEMMA JST PH 2mm",
             "20 to 60KHz IR detection, 3~5VDC power, board dimensions",
             "adafruit-tsmp96000-ir-receiver-breakout", "pinouts", "Adafruit TSMP96000 IR Receiver Breakout: pinouts",
             "VIN/V+, GND, SIG, JST PH wire colours, LEDs and jumpers",
             "Adafruit-TSMP96000-Breakout-PCB", "Adafruit TSMP96000 Code Learning IR Breakout.brd",
             "board outline, holes, the 3-pin header (labels from the guide and Eagle nets) and the receiver and LED positions"),
        {"SIG": ("sig_out", "Output signal from the IR receiver: the demodulated signal for carriers of 20 to 60KHz (guide).", dict(drives_v="vcc")),
         "VPLUS": ("power", "Power in (V+): give it the same power as your microcontroller's logic level, 3 to 5V (guide, product page).", dict(accepts=[3.0, 5.0])),
         "GND": GND},
        [part("rx", "TSMP96000 receiver (Eagle file O1)", "The Vishay TSMP96000 IR receiver (Eagle file O1)."),
         part("sig_led", "Signal LED, red (Eagle file D1)", "The red Sig LED (Eagle file D1)."),
         part("pwr_led", "Power LED, green (Eagle file D2)", "The green ON LED (Eagle file D2).")],
        {"rx": "O1", "sig_led": "D1", "pwr_led": "D2"},
        [dict(pin="VPLUS", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIG", to=f"{UNO}:D2")],
        dict(title="Print IR pulse lengths", fqbn="arduino:avr:uno", libraries=[]),
        "tsmp96000_pulses", IR_SKETCH,
        note=NOTE_NETS)

    # ============================================================= 4. A4988
    add_board(
        "adafruit-a4988-breakout", "Adafruit-A4988-Breakout-PCB", "Adafruit A4988 Breakout.brd",
        {"JP4": ["VDD", "GND", "DIR", "STEP", "MS1", "MS2", "MS3", "RST", "SLP", "EN"],
         "JP1": ["1B", "1A", "2A", "2B", "GND", "+"]}, {"+": "VMOT"},
        "A4988 stepper motor driver breakout (Adafruit)", "module",
        "An A4988 DMOS microstepping driver on a breakout with a 10-pin control header, a 6-pin motor terminal block, a current trimmer and direction and step LEDs.",
        ["GPIO", "motor"],
        [["Motor supply", "8V to 35VDC (guide)"],
         ["Logic supply", "3.3V to 5V on VDD (guide)"],
         ["Output current", "up to 2A max with the current pot all the way to the right (guide)"],
         ["Microstepping", "default 1/16 step with MS1, MS2 and MS3 open/high (guide)"],
         ["ROSC", "20K to ground by default: off-time about 24.2 us (guide)"]],
        ["Higher currents heat up the driver and the stepper, so you may need to add a heatsink and airflow (guide).",
         "Pull EN high to disable the motor outputs (guide).",
         "RST low resets the A4988; SLP low puts the board in low power sleep, so keep SLP high to run (guide).",
         "DIR high turns the motor clockwise, low turns it counterclockwise (guide).",
         "1A and 1B are the first coil, 2A and 2B the second coil of a bipolar stepper (guide)."],
        srcs("6109", "Adafruit A4988 Stepper Motor Driver Breakout Board",
             "A4988 stepper driver, 2A max, 8V to 35V motor supply, microstepping",
             "adafruit-a4988-stepper-motor-driver-breakout-board", "pinouts", "Adafruit A4988 Stepper Motor Driver Breakout Board: pinouts",
             "VDD, motor +, GND, 1A/1B/2A/2B, DIR, STEP, MS1-MS3, RST, SLP, EN, ROSC jumpers",
             "Adafruit-A4988-Breakout-PCB", "Adafruit A4988 Breakout.brd",
             "board outline, holes, the 10-pin control header (silkscreen labels), the 6-pin motor terminal and the A4988, trimmer and LED positions"),
        {"VDD": ("power", "Logic voltage input, 3.3V to 5V: give it the same power as your microcontroller's logic (guide).", dict(accepts=[3.3, 5.0])),
         "GND": GND,
         "DIR": ("sig_in", "Direction: high turns the motor clockwise, low counterclockwise (guide).", {}),
         "STEP": ("sig_in", "Step input: toggle it to take one step or microstep (guide).", {}),
         "MS1": ("sig_in", "Microstep select 1: open or high by default (1/16 step with all three open) (guide).", {}),
         "MS2": ("sig_in", "Microstep select 2 (guide).", {}),
         "MS3": ("sig_in", "Microstep select 3 (guide).", {}),
         "RST": ("sig_in", "Reset: pull low to reset the A4988 (guide).", {}),
         "SLP": ("sig_in", "Sleep: pull low for low power sleep, high to run (guide).", {}),
         "EN": ("sig_in", "Enable: pull high to disable the motor outputs (guide).", {}),
         "1B": ("analog", "Motor output 1B: the first coil of the stepper (guide).", {}),
         "1A": ("analog", "Motor output 1A: the first coil of the stepper (guide).", {}),
         "2A": ("analog", "Motor output 2A: the second coil of the stepper (guide).", {}),
         "2B": ("analog", "Motor output 2B: the second coil of the stepper (guide).", {}),
         "GND_2": ("gnd", "Ground of the motor supply on the terminal block (guide).", {}),
         "VMOT": ("power", "Motor voltage input, 8V to 35VDC (guide).", dict(accepts=[8.0, 35.0]))},
        [part("chip", "A4988 driver (Eagle file U1)", "The Allegro A4988 stepper driver in a 28-pin 5mm QFN (Eagle file U1)."),
         part("pot", "Current trimmer (Eagle file VR1)", "The trimmer that limits the motor current (guide).")],
        {"chip": "U1", "pot": "VR1"},
        [dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="STEP", to=f"{UNO}:D2"),
         dict(pin="DIR", to=f"{UNO}:D3"), dict(pin="EN", to=f"{UNO}:D4"), dict(pin="RST", to=f"{UNO}:D5"),
         dict(pin="SLP", to=f"{UNO}:D6")],
        dict(title="Turn a stepper one revolution each way", fqbn="arduino:avr:uno", libraries=[]),
        "a4988_revolution", STEP_SKETCH,
        note="Control header labels are the silkscreen text; the motor terminal labels are the silkscreen text read by position. Motor supply on the 6-pin terminal block.")

    # ============================================================= 5. HV UPDI Friend
    add_board(
        "adafruit-hv-updi-friend", "Adafruit-High-Voltage-UPDI-Friend-PCB", "Adafruit High Voltage UPDI Friend.brd",
        {"JP1": ["UPDI", "PWR", "GND"]}, {},
        "High Voltage UPDI Friend USB serial programmer (Adafruit)", "module",
        "A CH340E USB serial UPDI programmer for ATtiny chips with a 12V boost and analog switch for high-voltage UPDI, a 3V or 5V select switch, a JST SH cable port and a 3-pin 0.1 inch header.",
        ["UART", "USB"],
        [["Logic and power", "3V or 5V, picked with a switch; the 3V regulator can source up to 500mA (guide, product page)"],
         ["Serial chip", "CH340E USB serial converter (product page)"],
         ["High voltage", "internal 12V boost converter and analog switch that pulses the UPDI line when RTS is toggled low (product page)"],
         ["Board", "29.0mm x 17.7mm x 4.9mm (product page)"]],
        ["The high-voltage pulse is for chips configured to use the UPDI pin as reset or GPIO, and to unbrick chips set for HV so they can be reset to low-voltage programming (product page).",
         "A 1K resistor links RX and TX on the board so the single UPDI line works with the serial port (product page).",
         "UPDI is the logic output to the target's UPDI pin; its level follows the 3V / 5V switch (guide).",
         "PWR is an output from the USB-C port at 3V or 5V, not an input (guide).",
         "In the Arduino IDE use the megaTinyCore package and the 'Serial UPDI' programmer: 230Kbps works, 56Kbps is also good (product page).",
         "The product page links two guides; pin facts here come from the Adafruit UPDI Friend guide's pinouts page, which describes the same UPDI, PWR, GND pins and voltage switch."],
        srcs("5893", "Adafruit High Voltage UPDI Friend - USB Serial UPDI Programmer",
             "CH340E, 12V boost, 3V or 5V select, 500mA regulator, board dimensions",
             "adafruit-updi-friend", "pinouts", "Adafruit UPDI Friend: pinouts",
             "PWR, GND, UPDI pins, voltage selector switch, LEDs",
             "Adafruit-High-Voltage-UPDI-Friend-PCB", "Adafruit High Voltage UPDI Friend.brd",
             "board outline, holes, the 3-pin header (labels from the guide and Eagle nets) and the USB-C, CH340E, boost and switch positions"),
        {"UPDI": ("sig_out", "Logic output to the UPDI data pin of the board you are programming; the level is 3V or 5V per the switch (guide).", dict(drives_v="vcc")),
         "PWR": ("power", "Power output from the USB-C port at 3V or 5V per the switch. Do not feed power into it (guide).", dict(volts=5.0)),
         "GND": GND},
        [part("usb", "USB Type C connector (Eagle file X2)", "The USB Type C receptacle (Eagle file X2)."),
         part("serial", "CH340E USB serial chip (Eagle file U1)", "The CH340E USB serial converter (Eagle file U1)."),
         part("boost", "MT3608 12V boost (Eagle file U3)", "The MT3608 boost converter that makes the high-voltage pulse (Eagle file U3)."),
         part("reg", "3.3V regulator (Eagle file U2)", "The AP2112K-3.3 regulator for 3V mode (Eagle file U2)."),
         part("switch", "3V / 5V select switch (Eagle file SW1)", "The slide switch that picks 3V or 5V power and logic (guide).")],
        {"usb": "X2", "serial": "U1", "boost": "U3", "reg": "U2", "switch": "SW1"}, None,
        dict(title="Send a test byte (USB serial board, no wiring)", fqbn="arduino:avr:uno", libraries=[]),
        "updi_test_byte", UPDI_SKETCH,
        note=NOTE_NETS + " No Uno wiring: this board talks to a computer over USB.")

    # ============================================================= 6. RS232 Pal
    add_board(
        "adafruit-rs232-pal", "Adafruit-RS232-Pal-PCB", "Adafruit RS232 Pal.brd",
        {"JP1": ["T1", "R1", "T2", "R2", "GND", "VIN"],
         "JP2": ["V+", "V-", "R2", "T2", "R1", "T1"]}, {"V+": "VPOS", "V-": "VNEG"},
        "RS232 Pal two channel UART to RS-232 level shifter, MAX3232E (Adafruit)", "module",
        "A MAX3232E two-channel UART to RS-232 level shifter board with a low-voltage logic side and a high-voltage RS-232 side, running from 3V to 5.5V.",
        ["UART", "RS-232"],
        [["Chip", "MAX3232E, two drivers and two receivers (product page)"],
         ["Supply", "3V to 5.5V VCC (product page)"],
         ["Data rate", "up to 250 kbit/s (product page)"],
         ["RS-232 swing", "+-6 to +-10V on the RS-232 side (product page)"]],
        ["Two duplex channels: use them for RX and TX plus two flow control pins such as RTS and CTS (product page).",
         "The low voltage (LV) side is on the left and takes 3.3V or 5V UART logic; the high voltage (HV) side is on the right and carries RS-232 levels (guide).",
         "On the LV side T1 and T2 are inputs from your UART and R1 and R2 are outputs to it. On the HV side T1 and T2 are the RS-232 outputs to the remote system and R1 and R2 are the RS-232 inputs from it (guide).",
         "V+ and V- are the doubled and negative charge-pump rails, brought out as references: do not load them (guide).",
         "The HV side labels in this model have a _2 suffix when they share a name with the LV side."],
        srcs("5987", "Adafruit RS232 Pal - Two Channel UART to RS-232 Level Shifters - MAX3232E",
             "MAX3232E, two channels, 3V to 5.5V, 250 kbit/s, RS-232 levels",
             "adafruit-rs232-pal", "pinouts", "Adafruit RS232 Pal: pinouts",
             "VIN, GND, V+, V-, LV side T1/R1/T2/R2, HV side T1/R1/T2/R2",
             "Adafruit-RS232-Pal-PCB", "Adafruit RS232 Pal.brd",
             "board outline, holes, both 6-pin headers (labels from the guide and Eagle nets) and the MAX3232 position"),
        {"T1": ("sig_in", "LV side data input from your UART TX (guide). Eagle net T1IN.", {}),
         "R1": ("sig_out", "LV side data output to your UART RX (guide). Eagle net R1OUT.", dict(drives_v="vcc")),
         "T2": ("sig_in", "LV side second channel data input (guide). Eagle net T2IN.", {}),
         "R2": ("sig_out", "LV side second channel data output (guide). Eagle net R2OUT.", dict(drives_v="vcc")),
         "GND": GND,
         "VIN": ("power", "Power in, 3V to 5.5V: give it the same power as your UART's logic level (guide, product page).", dict(accepts=[3.0, 5.5])),
         "VPOS": ("analog", "Positive voltage rail generated for RS-232, brought out as a reference (guide).", {}),
         "VNEG": ("analog", "Negative voltage rail generated for RS-232, brought out as a reference (guide).", {}),
         "R2_2": ("analog", "HV side RS-232 line input for channel 2, from the remote system (guide). Eagle net R2IN.", {}),
         "T2_2": ("analog", "HV side RS-232 line output for channel 2, to the remote system (guide). Eagle net T2OUT.", {}),
         "R1_2": ("analog", "HV side RS-232 line input for channel 1, from the remote system (guide). Eagle net R1IN.", {}),
         "T1_2": ("analog", "HV side RS-232 line output for channel 1, to the remote system (guide). Eagle net T1OUT.", {})},
        [part("chip", "MAX3232E (Eagle file IC2)", "The MAX3232E level shifter in a TSSOP-16 (Eagle file IC2).")],
        {"chip": "IC2"},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="T1", to=f"{UNO}:D11"),
         dict(pin="R1", to=f"{UNO}:D10")],
        dict(title="RS-232 loop-back test", fqbn="arduino:avr:uno", libraries=[]),
        "rs232_pal_loopback", RS_SKETCH,
        note=NOTE_NETS)
