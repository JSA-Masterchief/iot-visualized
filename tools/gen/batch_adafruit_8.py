"""Batch: Adafruit seesaw and input boards (adafruit5 group, round 15, batch 8).

Same method as batch_adafruit_6.py (whose helpers it imports): geometry from Adafruit's Eagle .brd files, pin
labels from silkscreen text or Eagle net names, pin texts from the adafruit.com product page and the
learn.adafruit.com guide named in each part's sources.

    python batch_adafruit_8.py <folder with <repo>/<file>.brd>
"""
from batch_adafruit_6 import (add_board, srcs, scan_sketch, sensor_code, part, SENSOR_WIRING, GND, p_3vo, UNO, S,
                              GH, PRODUCT, LEARN)

SEESAW_SKETCH_NOTE = "Adafruit's seesaw boards run firmware that answers on the I2C address the guide gives."

if __name__ == "__main__":
    # ============================================================= 1. I2C QT rotary encoder
    add_board(
        "adafruit-qt-rotary-encoder", "Adafruit-I2C-QT-Rotary-Encoder-PCB", "Adafruit I2C QT Rotary Encoder.brd",
        {"JP2": ["VIN", "3Vo", "GND", "SCL", "SDA", "INT"]}, {},
        "I2C STEMMA QT rotary encoder breakout with NeoPixel (Adafruit, seesaw)", "module",
        "A breakout for one PEC11-pinout rotary encoder (not included) and a NeoPixel, with a seesaw microcontroller that counts the turns and answers over I2C.",
        ["I2C"],
        [["Encoder", "any standard PEC11-pinout rotary encoder, with or without push-switch; this version has none soldered in (product page)"],
         ["Firmware", "seesaw firmware on an onboard microcontroller; hand-rotated encoders only, not high-speed motor encoders (product page)"],
         ["I2C address", "0x36 default; A0, A1, A2 jumpers add 1, 2, 4 for up to 8 boards (guide)"],
         ["Supply", "3-5VDC on VIN, 3.3V out up to 100mA (guide)"],
         ["Board", "25.6mm x 25.3mm x 4.6mm (product page)"]],
        ["This version of the board does NOT come with the encoder soldered in (product page).",
         "The seesaw chip cannot handle fast motor encoders: use it for hand-turned encoders only (product page).",
         "Touching the back of the board can add conductivity and make it think the button is pressed (guide).",
         "If you see odd behaviour, especially with several encoders, hard-wire a power supply to VIN and GND (guide)."],
        srcs("4991", "Adafruit I2C Stemma QT Rotary Encoder Breakout with NeoPixel - STEMMA QT / Qwiic",
             "seesaw firmware, no encoder included, 0x36 address, board dimensions, hand-rotated encoders only",
             "adafruit-i2c-qt-rotary-encoder", "pinouts", "Adafruit I2C QT Rotary Encoder: pinouts",
             "VIN, 3Vo (100mA), GND, SCL, SDA, INT, A0/A1/A2 address jumpers from 0x36, INT LED",
             "Adafruit-I2C-QT-Rotary-Encoder-PCB", "Adafruit I2C QT Rotary Encoder.brd",
             "board outline, holes, the 6-pin header and its silkscreen labels, the seesaw chip, regulator and NeoPixel positions"),
        {"VIN": ("power", "Power in, 3-5VDC. Give it the same voltage as your microcontroller's logic: 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "3Vo": p_3vo(), "GND": GND,
         "SCL": ("io", "I2C clock. Level shifted, 3-5V logic, 10K pullup (guide).", {}),
         "SDA": ("io", "I2C data. Level shifted, 3-5V logic, 10K pullup (guide).", {}),
         "INT": ("sig_out", "Interrupt pin: if configured, it fires on rotation or push and a red INT LED on the back blinks (guide).", {})},
        [part("chip", "seesaw microcontroller (Eagle file IC1, QFN-24)", "The microcontroller running the seesaw firmware (Eagle file IC1, a 24-pin QFN)."),
         part("regulator", "3.3V regulator (Eagle file U1)", "The 3.3V regulator (Eagle file U1) that makes 3Vo from VIN.")],
        {"chip": "IC1", "regulator": "U1"}, SENSOR_WIRING,
        sensor_code("Find the I2C QT rotary encoder on the I2C bus"),
        "find_qt_encoder", scan_sketch("I2C QT rotary encoder (seesaw).", "Expect 0x36 (more with the A0/A1/A2 jumpers closed)."),
        note="The PEC11 encoder footprint's pads are not drawn as pins (the encoder is not included).")

    # ============================================================= 2. Quad rotary encoder
    add_board(
        "adafruit-quad-rotary-encoder", "Adafruit-I2C-Quad-Rotary-Encoder-Breakout-PCB", "Adafruit I2C Quad Rotary Encoder Breakout.brd",
        {"JP1": ["VIN", "GND", "SCL", "SDA", "INT", "UPDI"], "JP5": [None] * 6}, {},
        "I2C quad rotary encoder breakout with NeoPixels (Adafruit, seesaw)", "module",
        "A breakout for four PEC11-pinout rotary encoders and four NeoPixels, with a seesaw microcontroller that counts all four over I2C.",
        ["I2C"],
        [["Encoders", "up to 4 standard PEC11-pinout encoders, with or without push-switch (product page)"],
         ["Firmware", "seesaw firmware on an onboard microcontroller (product page)"],
         ["I2C address", "0x49 default; A0, A1, A2 jumpers add 1, 2, 4 for up to 8 boards (guide)"],
         ["Supply", "VIN: 3V for a Feather RP2040, 5V for an Arduino (guide)"]],
        ["The address jumpers are cut open to change the address, unlike most Adafruit boards where you close them (guide).",
         "The silkscreen names the clock pin C and the data pin D; they are the I2C SCL and SDA lines (guide).",
         "There is no 3.3V regulator output pin on this board: it has VIN, GND, C, D, INT and UPDI on the header (guide).",
         "UPDI is for reprogramming the seesaw chip; leave it unconnected for normal use (guide)."],
        srcs("5752", "Adafruit I2C Quad Rotary Encoder Breakout with NeoPixel - STEMMA QT / Qwiic",
             "four PEC11-pinout encoders, seesaw firmware, STEMMA QT",
             "adafruit-i2c-quad-rotary-encoder-breakout", "pinouts", "Adafruit I2C Quad Rotary Encoder Breakout: pinouts",
             "VIN, GND, C (SCL), D (SDA), INT, UPDI, A0/A1/A2 address jumpers from 0x49",
             "Adafruit-I2C-Quad-Rotary-Encoder-Breakout-PCB", "Adafruit I2C Quad Rotary Encoder Breakout.brd",
             "board outline, holes, the 6-pin header (labels from Eagle net names; the second header repeats the same nets), the seesaw chip and NeoPixel positions"),
        {"VIN": ("power", "Power in. Give it the same voltage as your microcontroller's logic: 3V for a Feather RP2040, 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "GND": ("gnd", "Common ground for power and logic (guide: the silkscreen marks it with a minus sign).", {}),
         "SCL": ("io", "I2C clock, marked C. 10K pullup (guide).", {}),
         "SDA": ("io", "I2C data, marked D. 10K pullup (guide).", {}),
         "INT": ("sig_out", "Interrupt output: can be set to pulse low on rotation or push; a red LED on the back lights while it is active (guide).", {}),
         "UPDI": ("io", "Single-pin programming and debug interface for the seesaw chip (guide). Leave it unconnected.", {})},
        [part("chip", "seesaw microcontroller (Eagle file IC1, QFN-24)", "The ATtiny-family microcontroller running seesaw (Eagle file IC1, 24-pin QFN).")],
        {"chip": "IC1"}, SENSOR_WIRING,
        sensor_code("Find the quad rotary encoder board on the I2C bus"),
        "find_quad_encoder", scan_sketch("I2C quad rotary encoder (seesaw).", "Expect 0x49."),
        note="The board has two identical 6-pin headers; the second repeats the same nets and is drawn but not listed. The four encoder footprints are not drawn as pins.")

    # ============================================================= 3. NeoSlider
    add_board(
        "adafruit-neoslider", "Adafruit-NeoSlider-PCB", "Adafruit NeoSlider.brd",
        {"JP1": ["VIN", "GND", "SCL", "SDA", "INT", "UPDI"], "JP5": [None] * 6}, {},
        "NeoSlider I2C QT slide potentiometer with 4 NeoPixels (Adafruit)", "module",
        "A 75mm slide potentiometer with four under-lighting NeoPixels, read and driven over I2C by an ATtiny817 running seesaw.",
        ["I2C"],
        [["Slider", "75mm long linear slide potentiometer on the ATtiny's pin 18 (product page, guide)"],
         ["LEDs", "four reverse-mounted NeoPixels on the ATtiny's pin 14 (guide)"],
         ["I2C address", "0x30 default; four jumpers can be cut for up to 0x3F, 16 boards (product page, guide)"],
         ["Board", "76.2mm x 29.8mm x 21.5mm (product page)"],
         ["Supply", "3 or 5 VDC on VIN (guide)"]],
        ["Cut the address jumpers on the back to change the address: A0 adds 1, A1 adds 2, A2 adds 4, A3 adds 8 to 0x30 (guide).",
         "The six through-hole pads on each long edge are labelled on the top and bottom of the board; each edge carries the same VIN, GND, SCL, SDA, INT and UPDI (guide).",
         "SCL and SDA can use 3-5V logic and have a 10K pullup to VIN (guide).",
         "The NeoPixels are under the potentiometer and shine up through the board (guide)."],
        srcs("5295", "Adafruit NeoSlider I2C QT Slide Potentiometer with 4 NeoPixels - STEMMA QT / Qwiic",
             "75mm slide pot, four NeoPixels, 0x30 to 0x3F addresses, board dimensions",
             "adafruit-neoslider", "pinouts", "Adafruit NeoSlider: pinouts",
             "through-hole pads VIN, GND, SCL, SDA, INT, UPDI; address jumpers A0-A3 from 0x30; ATtiny817 pins",
             "Adafruit-NeoSlider-PCB", "Adafruit NeoSlider.brd",
             "board outline, holes, the 6-pin header (silkscreen labels; the opposite header repeats the same nets), the ATtiny and NeoPixel positions"),
        {"VIN": ("power", "Power in, 3 or 5 VDC. Give it the same voltage as your microcontroller's logic (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND,
         "SCL": ("io", "I2C clock. 3-5V logic, 10K pullup to VIN (guide).", {}),
         "SDA": ("io", "I2C data. 3-5V logic, 10K pullup to VIN (guide).", {}),
         "INT": ("sig_out", "Interrupt pin: seesaw can set GPIO interrupts; the pin goes low when a button is pressed (guide).", {}),
         "UPDI": ("io", "Single-pin programming and debug interface for the ATtiny817 (guide). Leave it unconnected.", {})},
        [part("chip", "ATtiny817 seesaw chip (Eagle file IC1, QFN-24)", "The ATtiny817 running seesaw (Eagle file IC1, 24-pin QFN).")],
        {"chip": "IC1"}, SENSOR_WIRING,
        sensor_code("Find the NeoSlider on the I2C bus"),
        "find_neoslider", scan_sketch("NeoSlider (seesaw).", "Expect 0x30."),
        note="The slide potentiometer's 75mm pad row is drawn but not listed as pins.")

    # ============================================================= 4. Mini I2C gamepad
    add_board(
        "adafruit-mini-gamepad", "Adafruit-Mini-I2C-Gamepad-PCB", "Gamepad Seesaw QT rev A.brd",
        {"JP2": ["VIN", "GND", "SCL", "SDA", "IRQ", "UPDI"]}, {},
        "Mini I2C gamepad with seesaw (Adafruit, STEMMA QT)", "module",
        "A tiny gamepad with a 2-axis thumb joystick and six buttons, read over I2C through the seesaw firmware.",
        ["I2C"],
        [["Controls", "2-axis thumb joystick and 6 momentary buttons (4 large, 2 small) (product page)"],
         ["I2C address", "0x50 default (guide)"],
         ["Board", "50.8mm x 22.8mm x 14.5mm (product page)"]],
        ["Seesaw pin numbers: Start is 16, Select is 0, A is 5, B is 1, X is 6, Y is 2, joystick X axis is 14 and Y axis is 15 (guide).",
         "IRQ is optional: it lets the host know a button was pressed, so you do not need to poll over I2C (guide).",
         "The guide gives the default address as 0x50 for this board.",
         "VIN: use 3V on a 3V microcontroller like a Feather RP2040 and 5V on an Arduino (guide)."],
        srcs("5743", "Adafruit Mini I2C Gamepad with seesaw - STEMMA QT / Qwiic",
             "joystick and 6 buttons, board dimensions, STEMMA QT",
             "gamepad-qt", "pinouts", "Adafruit Mini I2C STEMMA QT Gamepad with seesaw: pinouts",
             "VIN, GND, SCL, SDA, IRQ, default address 0x50, button and joystick seesaw pin numbers",
             "Adafruit-Mini-I2C-Gamepad-PCB", "Gamepad Seesaw QT rev A.brd",
             "board outline, holes, the 6-pin header (labels from Eagle net names), the seesaw chip and button positions"),
        {"VIN": ("power", "Power in. Give it the same voltage as your microcontroller's logic: 3V for a Feather RP2040, 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND,
         "SCL": ("io", "I2C clock, 10K pullup (guide).", {}),
         "SDA": ("io", "I2C data, 10K pullup (guide).", {}),
         "IRQ": ("sig_out", "Optional interrupt pin: signals that a button has been pressed (guide).", {}),
         "UPDI": ("io", "Single-pin programming and debug interface for the seesaw chip. Leave it unconnected (named from the Eagle net).", {})},
        [part("chip", "seesaw chip (Eagle file X1, QFN-20)", "The ATtiny-family seesaw chip (Eagle file X1, 20-pin QFN 3mm)."),
         part("button", "Button (Eagle file SW1)", "One of the SMD pushbuttons (Eagle file SW1).")],
        {"chip": "X1", "button": "SW1"}, SENSOR_WIRING,
        sensor_code("Find the mini gamepad on the I2C bus"),
        "find_gamepad", scan_sketch("Mini I2C gamepad (seesaw).", "Expect 0x50."),
        note="The joystick footprint's pads are drawn but not listed as pins.")

    # ============================================================= 5. PC joystick seesaw
    add_board(
        "adafruit-pc-joystick-seesaw", "Adafruit-PC-Joystick-to-seesaw-PCB", "Adafruit PC Joystick seesaw Breakout.brd",
        {"JP1": ["VIN", "GND", "SCL", "SDA", "IRQ", "UPDI"]}, {},
        "PC joystick to seesaw I2C adapter (Adafruit, STEMMA QT)", "module",
        "A DE-15 game-port socket for classic PC joysticks, read over I2C by an ATtiny816 running seesaw, with an on-board 5V boost for the joystick.",
        ["I2C"],
        [["Port", "15-pin D-Sub (DE-15) socket for a classic analog PC joystick (product page, guide)"],
         ["Reads", "joystick X and Y plus the two buttons (product page)"],
         ["I2C address", "0x49 default (guide)"],
         ["Board", "40.7mm x 29.0mm x 17.0mm (product page)"]],
        ["Joysticks expect 5V; the board has an onboard 5V boost converter for them, so VIN can be 3V on a 3V microcontroller (guide).",
         "The 5V LED lights from the boost converter; the red IRQ LED lights when an interrupt fires (guide).",
         "IRQ can be set to pulse low whenever input from the joystick is detected (guide).",
         "The 15-pin socket pins are drawn but not listed: the guide describes the port as a whole."],
        srcs("5753", "Adafruit PC Joystick to seesaw I2C Adapter - STEMMA QT / Qwiic",
             "DE-15 port, ATtiny816 seesaw helper, 5V power generator, board dimensions",
             "adafruit-pc-joystick-to-seesaw-i2c-adapter", "pinouts", "Adafruit PC Joystick to seesaw I2C Adapter: pinouts",
             "VIN, GND, SCL, SDA, IRQ, UPDI, default address 0x49, 5V boost converter",
             "Adafruit-PC-Joystick-to-seesaw-PCB", "Adafruit PC Joystick seesaw Breakout.brd",
             "board outline, holes, the 6-pin header (labels from Eagle net names), the DE-15 pad row, the seesaw chip and boost converter positions"),
        {"VIN": ("power", "Power in. Give it the same voltage as your microcontroller's logic: 3V for a Feather RP2040, 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND,
         "SCL": ("io", "I2C clock, 10K pullup (guide).", {}),
         "SDA": ("io", "I2C data, 10K pullup (guide).", {}),
         "IRQ": ("sig_out", "Interrupt output: can pulse low on input from the attached joystick (guide).", {}),
         "UPDI": ("io", "Single-pin programming and debug interface for the ATtiny816 (guide). Leave it unconnected.", {})},
        [part("chip", "seesaw chip (Eagle file X1, QFN-20)", "The ATtiny816 running seesaw (Eagle file X1, 20-pin QFN 3mm)."),
         part("boost", "5V boost converter (Eagle file IC1, SOT-23-6)", "The boost converter (Eagle file IC1, 6-pin SOT-23) that makes 5V for the joystick (guide).")],
        {"chip": "X1", "boost": "IC1"}, SENSOR_WIRING,
        sensor_code("Find the PC joystick adapter on the I2C bus"),
        "find_pc_joystick", scan_sketch("PC joystick to seesaw adapter.", "Expect 0x49."),
        note="The Eagle file lists the boost converter as AP3602; the guide just says a 5V boost converter.")

    # ============================================================= 6. ANO rotary navigation encoder breakout PCB
    ano = ["ENCA", "ENCB", "COMA", "SW1", "SW2", "SW3", "SW4", "SW5", "COMB"]
    add_board(
        "adafruit-ano-encoder-breakout", "Adafruit-ANO-Rotary-Navigation-Encoder-Breakout-PCB", "Adafruit ANO Rotary Encoder Breakout.brd",
        {"JP3": ano}, {},
        "ANO rotary navigation encoder breakout PCB (Adafruit)", "module",
        "A breakout PCB that turns the ANO directional-navigation scroll-wheel encoder's odd pin set into a 9-pin breadboard header (the encoder is not included).",
        ["GPIO"],
        [["Pins", "9: 2 encoder pins, 5 button pins and 2 common pins (guide)"],
         ["GPIO needed", "7 in total: 5 buttons and 2 rotary encoder pins (product page)"],
         ["Board", "38.0mm x 35.6mm x 1.6mm (product page)"]],
        ["The encoder is NOT included: this is only the PCB, and you solder the encoder onto it (product page).",
         "There are no pull-up or pull-down resistors on the board. Set COMA and COMB to ground and use the microcontroller's internal pull-ups (guide).",
         "COMA and COMB are separate: COMA is common to SW1, ENCA and ENCB, COMB is common to SW2 to SW5. Wire both or the buttons will not read (guide).",
         "The five buttons are SW1 centre, SW2 down, SW3 right, SW4 up, SW5 left (guide)."],
        srcs("5221", "Adafruit ANO Rotary Navigation Encoder Breakout PCB",
             "PCB only, no pull resistors, 7 GPIO, two COM pins, board dimensions",
             "ano-rotary-encoder", "pinouts", "ANO Directional Navigation and Scroll Wheel Rotary Encoder: pinouts",
             "ENCA, ENCB, SW1-SW5 (centre, down, right, up, left), COMA, COMB meanings",
             "Adafruit-ANO-Rotary-Navigation-Encoder-Breakout-PCB", "Adafruit ANO Rotary Encoder Breakout.brd",
             "board outline, holes, the 9-pin header and its silkscreen labels"),
        {"ENCA": ("io", "Rotary encoder A pin (guide).", {}),
         "ENCB": ("io", "Rotary encoder B pin (guide).", {}),
         "COMA": ("gnd", "Common pin A for SW1, ENCA and ENCB. Set it to ground (usually) or VCC (guide); here wired to GND.", {}),
         "SW1": ("io", "Centre button (guide).", {}),
         "SW2": ("io", "Down button (guide).", {}),
         "SW3": ("io", "Right button (guide).", {}),
         "SW4": ("io", "Up button (guide).", {}),
         "SW5": ("io", "Left button (guide).", {}),
         "COMB": ("gnd", "Common pin B for SW2, SW3, SW4 and SW5. Set it to ground (usually) or VCC (guide); here wired to GND.", {})},
        [], {},
        [dict(pin="ENCA", to=f"{UNO}:D2"), dict(pin="ENCB", to=f"{UNO}:D3"), dict(pin="SW1", to=f"{UNO}:D4"),
         dict(pin="SW2", to=f"{UNO}:D5"), dict(pin="SW3", to=f"{UNO}:D6"), dict(pin="SW4", to=f"{UNO}:D7"),
         dict(pin="SW5", to=f"{UNO}:D8"), dict(pin="COMA", to=f"{UNO}:GND_1"), dict(pin="COMB", to=f"{UNO}:GND_2")],
        dict(title="Read the five buttons and the wheel", fqbn="arduino:avr:uno", libraries=[]),
        "read_ano",
        """
// Read the ANO navigation encoder: five buttons and a two-pin rotary encoder.
// COMA and COMB are wired to GND, so every pin reads LOW when pressed or closed.
// Wiring: ENCA -> D2, ENCB -> D3, SW1 -> D4, SW2 -> D5, SW3 -> D6, SW4 -> D7, SW5 -> D8, COMA -> GND, COMB -> GND.

const byte ENC_A = 2, ENC_B = 3;
const byte BUTTONS[5] = {4, 5, 6, 7, 8};            // SW1..SW5: centre, down, right, up, left
const char *NAMES[5] = {"centre", "down", "right", "up", "left"};
int lastA = HIGH;
long position = 0;

void setup() {
  Serial.begin(9600);
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  for (byte i = 0; i < 5; i++) pinMode(BUTTONS[i], INPUT_PULLUP);
  lastA = digitalRead(ENC_A);
}

void loop() {
  int a = digitalRead(ENC_A);
  if (a != lastA && a == LOW) {                     // one step on the falling edge of A
    position += (digitalRead(ENC_B) == HIGH) ? 1 : -1;
    Serial.print("wheel position ");
    Serial.println(position);
  }
  lastA = a;
  for (byte i = 0; i < 5; i++) {
    if (digitalRead(BUTTONS[i]) == LOW) {
      Serial.print("button ");
      Serial.println(NAMES[i]);
      delay(150);                                   // crude debounce
    }
  }
}
""",
        note="The encoder itself is not part of the PCB file and is not drawn.")

    print("adafruit batch 8 written")
