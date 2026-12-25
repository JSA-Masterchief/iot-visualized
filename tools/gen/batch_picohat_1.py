"""Batch: Waveshare add-on boards (HATs) for the Raspberry Pi Pico (round 10, group pico-hats).

Ten HATs whose pin tables, outlines and pin pictures we could read: Pico-OLED-1.3, Pico-LCD-1.14, Pico-LCD-1.3,
Pico-LCD-1.44, Pico-RTC-DS3231, Pico-10DOF-IMU (Rev2.1), Pico-CAN-B, Pico-8SEG-LED, Pico-2CH-RS232 and
Pico-2CH-RS485. Sources are the Waveshare wiki pages (specification and pin tables), the wiki pinout and dimension
pictures, and the Raspberry Pi Pico datasheet (40-pin numbering). The MCP2515 datasheet gives the SPI instructions
used by the CAN-B sketch.

Not in this batch, and why: Pico-Relay-B (an enclosed unit: the Pico sits inside it), Pico-Environment-Sensor (no
GPIO table in the wiki), Pico-OLED-2.23 / Pico-ePaper-* / Pico-CapTouch-ePaper-2.9 (the outline is the panel and
the Pico socket position is not in the source), Pico-RGB-LED (54 x 26 mm, socket position not given),
Pico-ETH-CH9121 (74.54 mm long), Pico-ResTouch-* (no outline we could read), Pimoroni Pico Display Pack 2.0
(its drawing shows no Pico socket), Pico-Audio (no GPIO table in the wiki).

Every HAT plugs onto a Pico: its pins are the Pico pins it uses, named as on the Pico (GP8, VSYS, 3V3 ...), and
each one sits at the Pico's own position in the 2x20 socket (pin 1 top left with USB at +Y, 2.54 mm pitch, 17.78 mm
between the rows). The socket is a dark block under the board. Wiring examples go to raspberry-pi-pico pins.

    python tools/gen/batch_picohat_1.py      (from tools/gen or the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WS = "https://www.waveshare.com/wiki/"
WS_IMG = "https://www.waveshare.com/w/upload/"
PICO_DS = "https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf"
MCP_DS = "https://ww1.microchip.com/downloads/en/DeviceDoc/MCP2515-Family-Data-Sheet-DS20001801K.pdf"

PITCH = 2.54          # 0.1 in header pitch (Pico datasheet)
ROW_X = 8.89          # the two header rows are 17.78 mm apart (Pico datasheet)
HALF = 24.13          # 20 pins at 2.54 mm: the header runs from y = +24.13 to -24.13
BT = 1.6              # PCB thickness: a standard value, not from the wiki

PCB_RGB = "(0.03, 0.14, 0.42)"   # the blue Waveshare board colour seen in the wiki photos


def pico_xy(no):
    """Position of Pico pin `no` in the socket. Front view, USB at +Y: pins 1-20 down the left, 40-21 down the right."""
    if no <= 20:
        return -ROW_X, round(HALF - (no - 1) * PITCH, 2)
    return ROW_X, round(HALF - (40 - no) * PITCH, 2)


def hp(pid, no, kind, text, name=None, tags=(), **kw):
    """A HAT pin: its Pico pin id `pid` (the same name the Pico uses), Pico pin number `no` and its text."""
    d = pin(pid, name or pid, kind, text, list(tags), **kw)
    return (d, no)


def pcb_code(W, L):
    return (f'kit.box("pcb", {W}, {L}, BT, 0, 0, 0, kit.mat("pcb_ws_hat", {PCB_RGB}, 0, .5), 0.0)\n'
            f'kit.box("socket_left", 2.54, {2 * HALF:.2f}, 8.5, {-ROW_X}, 0, -8.5, P["plastic"], 0.0)\n'
            f'kit.box("socket_right", 2.54, {2 * HALF:.2f}, 8.5, {ROW_X}, 0, -8.5, P["plastic"], 0.0)\n'
            '# open face of the sockets (down): 40 square contact openings, each with a gold contact\n'
            'for _i in range(20):\n'
            f'    for _x in ({-ROW_X}, {ROW_X}):\n'
            f'        kit.box("socket_mouth", 1.5, 1.5, 0.06, _x, {-HALF} + _i * 2.54, -8.56, P["ic"])\n'
            f'        kit.box("socket_contact", 0.9, 0.9, 0.1, _x, {-HALF} + _i * 2.54, -8.6, P["gold"])')


def build_text(doc, W, L, pins, parts, body):
    """build.py for one HAT, written flush left (emit dedents it). pins: [(pin dict, pico pin number)];
    parts: [(part id, x, y, z)]."""
    anchors = []
    for d, no in pins:
        x, y = pico_xy(no)
        lx = x - 3.5 if x < 0 else x + 3.5          # label sits just outside the socket row
        anchors.append(f'kit.pin_anchor("{d["id"]}", {lx:.2f}, {y:.2f}, -4.25)')
    part_lines = [f'kit.part_anchor("{pid}", {x}, {y}, {round(z, 2)})' for pid, x, y, z in parts]
    lines = [
        '"""' + doc + f' Units: mm. Z up, board bottom at z=0, USB end toward +Y, front face up.',
        f'Board {W} x {L} mm (wiki specification or dimension picture). The 2x20 female socket under the board follows the',
        'Pico footprint: 2.54 mm pitch, 17.78 mm between rows, pin 1 top left. The socket is centred on the board because',
        'the wiki gives no header position (approximate). Display, chips and buttons are simplified boxes placed by eye."""',
        'import kit, fam',
        'kit.start()',
        'P = kit.palette()',
        f'BT = {BT}',
        pcb_code(W, L),
    ]
    lines += body
    lines += anchors
    lines += part_lines
    lines.append('kit.export()')
    return "\n".join(lines) + "\n"


def socket_part():
    return part("socket", "2x20 socket", "A row of female sockets that the board plugs onto. Each pin sits on the Pico pin of the same number.")


def emit_hat(cid, doc, W, L, pins, parts, body, data, sketch_name, sketch):
    """parts: [(part dict, x, y, z)] with the socket part added last; the anchors use the same order."""
    part_dicts = [p for p, _x, _y, _z in parts]
    anchors = [(pid, x, y, z) for p, x, y, z in parts for pid in [p["id"]]]
    build = build_text(doc, W, L, pins, anchors, body)
    body_data = dict(data)
    body_data["pins"] = [d for d, _no in pins]
    body_data["parts"] = part_dicts
    emit(cid, build, body_data, sketch_name, sketch)


# Sockets are the same for all: pins 39/40 VSYS and VBUS on the right, 3V3 at 36, GNDs as used.
SOCKET_ANCHOR = (0, -18.0, -4.25)
WIRE = lambda pid, board_pin=None: {"pin": pid, "to": f"raspberry-pi-pico:{board_pin or pid}"}
PICO_DS_SRC = S("Raspberry Pi Pico datasheet (PDF)", PICO_DS,
                "40-pin numbering: which Pico pin is GP8, GP20, VSYS, 3V3 and the GND pins (socket layout)")

SOCKET_PART = socket_part()


# ------------------------------------------------------------------ Pico-OLED-1.3
OLED_PINS = [
    hp("GND_38", 38, "gnd", "Ground. The wiki table connects the module's GND to the Pico's GND."),
    hp("VSYS", 39, "power", "VCC on the module: the wiki table feeds it from VSYS. The wiki's specification gives a working voltage of 2.6 V to 5.5 V, so VSYS (1.8 to 5.5 V on the Pico) is in range.", "VSYS", accepts=[2.6, 5.5]),
    hp("GP8", 11, "sig_in", "DC: data or command select. High sends data, low sends a command (wiki table: GP8)."),
    hp("GP9", 12, "sig_in", "CS: chip select for the display's SPI, active low (wiki table: GP9)."),
    hp("GP10", 14, "sig_in", "CLK: SPI clock from the Pico (wiki table: GP10, SCK)."),
    hp("GP11", 15, "sig_in", "DIN: SPI data from the Pico to the display (wiki table: GP11, MOSI)."),
    hp("GP12", 16, "sig_in", "RST: display reset, active low (wiki table: GP12)."),
]
OLED_SKETCH = r"""
// Pulse the RST line of the Pico-OLED-1.3 (GP12, reset is active low) and print a message after each pulse.
// The display is SPI by default: DC is GP8, CS is GP9, SCK is GP10 and MOSI is GP11 (wiki pin table).
// This sketch does not send any display commands, so it only shows that the reset line responds.
// No library is used.

const int PIN_DC = 8;
const int PIN_CS = 9;
const int PIN_RST = 12;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_DC, OUTPUT);
  pinMode(PIN_CS, OUTPUT);
  pinMode(PIN_RST, OUTPUT);
  digitalWrite(PIN_CS, HIGH);    // chip select is active low: keep the display deselected
  digitalWrite(PIN_DC, HIGH);
  digitalWrite(PIN_RST, HIGH);
}

void loop() {
  digitalWrite(PIN_RST, LOW);    // reset pulse
  delay(10);
  digitalWrite(PIN_RST, HIGH);
  Serial.println("RST pulsed on GP12");
  delay(1000);
}
"""
OLED_DATA = dict(
    name="Waveshare Pico-OLED-1.3", category="display",
    summary="A 1.3 inch 64 x 128 monochrome OLED that plugs onto a Raspberry Pi Pico and talks SPI on GP8 to GP12.",
    interfaces=["SPI", "I2C (solder change)"],
    specs=[["Display", "1.3 inch OLED, 64 x 128 pixels (wiki)"],
           ["Controller", "SH1107 (wiki)"],
           ["Interface", "4-wire SPI by default; I2C needs a resistor change on the back (wiki)"],
           ["Working voltage", "2.6 V to 5.5 V (wiki specification table)"],
           ["Current", "40 mA (wiki specification table)"],
           ["Outline", "52.00 x 25.00 mm (wiki specification table)"]],
    gotchas=["The pins are SPI. The MISO line is hidden on this module (wiki note), so the display cannot send data back.",
             "I2C needs a resistor change on the back of the module, as the wiki says. These pins are for SPI only.",
             "Plug it in with the USB marking on the module matching the Pico's USB port. The wiki warns about the direction.",
             "GP8 to GP12 are used by the display. A module on the same pins will fight the screen."],
    model_notes="Outline (52 x 25 mm) and the working voltage come from the wiki specification table. The pin names and their Pico pins come from the wiki's connection table; the socket's pin positions are the Pico's own footprint. Display area (14.70 x 29.42 mm) is from the wiki; the panel and its position are approximate. The board thickness and the socket height are standard values.",
    sources=[S("Waveshare wiki: Pico-OLED-1.3", WS + "Pico-OLED-1.3",
               "outline 52.00 x 25.00 mm, 2.6 V to 5.5 V, 40 mA, SH1107 controller, SPI default and I2C resistor note, MISO note, connection table (GP8 DC, GP9 CS, GP10 SCK, GP11 MOSI, GP12 RST, VSYS, GND)"),
             PICO_DS_SRC],
    code=dict(title="Pulse the display reset on GP12", fqbn="rp2040:rp2040:rpipico", libraries=[]),
)
OLED_PARTS = [(part("oled", "1.3 inch OLED panel", "The 64 x 128 monochrome display on the front, driven over SPI from GP8 to GP12."), 0, 6, BT + 1.5),
              (SOCKET_PART, *SOCKET_ANCHOR)]
OLED_PARTS[0] = (OLED_PARTS[0][0], 0, 6, BT + 1.5)
OLED_BODY = ['kit.box("oled_glass", 14.7, 29.4, 1.2, 0, 6, BT, kit.mat("oled_glass", (0.01, 0.01, 0.02), 0, .2), 0.0)']
OLED_WIRING = [WIRE("GND_38"), WIRE("VSYS"), WIRE("GP8"), WIRE("GP9"), WIRE("GP10"), WIRE("GP11"), WIRE("GP12")]


# ------------------------------------------------------------------ Pico-LCD-1.14 (V1, pins from the wiki table)
LCD114_PINS = [
    hp("GND_38", 38, "gnd", "Ground. The wiki table connects the module's GND to the Pico's GND."),
    hp("VSYS", 39, "power", "VCC on the module, fed from VSYS (wiki table). The wiki's specification gives 2.6 V to 5.5 V, so VSYS is in range.", "VSYS", accepts=[2.6, 5.5]),
    hp("GP8", 11, "sig_in", "DC: data or command select, high for data, low for command (wiki table: GP8)."),
    hp("GP9", 12, "sig_in", "CS: chip select, active low (wiki table: GP9)."),
    hp("GP10", 14, "sig_in", "CLK: SPI clock (wiki table: GP10)."),
    hp("GP11", 15, "sig_in", "DIN: SPI data from the Pico to the LCD (wiki table: GP11, MOSI)."),
    hp("GP12", 16, "sig_in", "RST: LCD reset, active low (wiki table: GP12)."),
    hp("GP13", 17, "sig_in", "BL: backlight control (wiki table: GP13). The wiki does not say whether it takes PWM."),
]
LCD114_SKETCH = r"""
// Fade the backlight of the Pico-LCD-1.14 on GP13 (BL, backlight control in the wiki table).
// The LCD itself (ST7789V, per the wiki specification) is not initialised here: the sketch only drives the backlight.
// The wiki does not say the backlight accepts PWM, so the fade is a test, not a guarantee. No library is used.

const int PIN_BL = 13;

void setup() {
  Serial.begin(115200);
  analogWriteRange(255);
  Serial.println("Backlight fade on GP13");
}

void loop() {
  for (int level = 0; level <= 255; level += 5) {
    analogWrite(PIN_BL, level);
    delay(20);
  }
  for (int level = 255; level >= 0; level -= 5) {
    analogWrite(PIN_BL, level);
    delay(20);
  }
}
"""
LCD114_DATA = dict(
    name="Waveshare Pico-LCD-1.14 (V1, no joystick)", category="display",
    summary="A 1.14 inch 135 x 240 colour IPS LCD that plugs onto a Raspberry Pi Pico and talks SPI on GP8 to GP13.",
    interfaces=["SPI", "GPIO"],
    specs=[["Display", "1.14 inch colour IPS, 135 x 240 pixels (wiki)"],
           ["Controller", "ST7789V (wiki specification table)"],
           ["Interface", "4-wire SPI (wiki)"],
           ["Supply voltage", "2.6 V to 5.5 V (wiki specification table)"],
           ["Operating current", "40 mA (wiki specification table)"],
           ["Outline", "25.00 x 52.00 mm (wiki specification table)"]],
    gotchas=["The wiki's pin table is for the V1 board, which has no joystick. The V2 joystick version has more pins that this model does not show.",
             "Plug it in with the USB marking on the module matching the Pico's USB port. The wiki warns about the direction.",
             "GP8 to GP13 are used by the LCD. A module on the same pins will fight the screen.",
             "The wiki does not say the backlight takes PWM. Test the fade on a single pin before relying on it for brightness."],
    model_notes="Outline (25 x 52 mm), supply voltage, controller and pixel size come from the wiki specification table. Pin names and their Pico pins come from the wiki's connection table. The LCD glass (14.86 x 24.91 mm active size from the wiki) is placed by eye. The board thickness and socket height are standard values.",
    sources=[S("Waveshare wiki: Pico-LCD-1.14", WS + "Pico-LCD-1.14",
               "specification table (2.6 V to 5.5 V, 40 mA, ST7789V, 135 x 240 IPS, 25 x 52 mm), connection table (VSYS, GND, GP8 DC, GP9 CS, GP10 CLK, GP11 DIN, GP12 RST, GP13 BL), V1 and V2 note"),
             PICO_DS_SRC],
    code=dict(title="Fade the backlight on GP13", fqbn="rp2040:rp2040:rpipico", libraries=[]),
)
LCD114_BODY = ['kit.box("lcd_glass", 14.9, 24.9, 1.4, 0, 8.0, BT, kit.mat("lcd_glass", (0.03, 0.04, 0.07), 0, .2), 0.0)']
LCD114_PARTS = [(part("lcd", "1.14 inch LCD", "The 135 x 240 colour display on the front, driven over SPI from GP8 to GP12 and dimmed on GP13."), 0, 8.0, BT + 1.6),
                (SOCKET_PART, *SOCKET_ANCHOR)]
LCD114_WIRING = [WIRE("GND_38"), WIRE("VSYS")] + [WIRE(f"GP{n}") for n in range(8, 14)]


# ------------------------------------------------------------------ Pico-LCD-1.3 (LCD, four keys, joystick)
LCD13_PINS = [
    hp("GND_38", 38, "gnd", "Ground. The wiki table connects the module's GND to the Pico's GND."),
    hp("VSYS", 39, "lead", "VCC on the module, fed from VSYS (wiki table: 'Power input'). The wiki gives no supply voltage range for this module, so none is stated here."),
    hp("GP8", 11, "sig_in", "DC: data or command select, high for data, low for command (wiki table: GP8)."),
    hp("GP9", 12, "sig_in", "CS: chip select, active low (wiki table: GP9)."),
    hp("GP10", 14, "sig_in", "CLK: SPI clock (wiki table: GP10)."),
    hp("GP11", 15, "sig_in", "DIN: SPI data from the Pico to the LCD (wiki table: GP11, MOSI)."),
    hp("GP12", 16, "sig_in", "RST: LCD reset, active low (wiki table: GP12)."),
    hp("GP13", 17, "sig_in", "BL: backlight control (wiki table: GP13)."),
    hp("GP15", 20, "sig_out", "Key A (wiki table: 'User key A'). The key is a switch on the module; the wiki gives no polarity, so check the schematic before choosing pull-up or pull-down.", "GP15"),
    hp("GP17", 22, "sig_out", "Key B (wiki table: 'User key B'). The wiki gives no polarity."),
    hp("GP19", 25, "sig_out", "Key X (wiki table: 'User key X'). The wiki gives no polarity."),
    hp("GP21", 27, "sig_out", "Key Y (wiki table: 'User key Y'). The wiki gives no polarity."),
    hp("GP2", 4, "sig_out", "Joystick up (wiki table: 'Joystick up')."),
    hp("GP18", 24, "sig_out", "Joystick down (wiki table lists it as 'DOWM', a typo for DOWN)."),
    hp("GP16", 21, "sig_out", "Joystick left (wiki table: 'Joystick left')."),
    hp("GP20", 26, "sig_out", "Joystick right (wiki table: 'Joystick right')."),
    hp("GP3", 5, "sig_out", "Joystick press (wiki table: 'Joystick pressed', called CTRL in the wiki)."),
]
LCD13_SKETCH = r"""
// Fade the backlight of the Pico-LCD-1.3 on GP13 (BL, backlight control in the wiki table).
// The LCD is not initialised here and the keys and joystick are not read: this sketch only drives the backlight.
// The wiki does not say the backlight accepts PWM. No library is used.

const int PIN_BL = 13;

void setup() {
  Serial.begin(115200);
  analogWriteRange(255);
  Serial.println("Backlight fade on GP13");
}

void loop() {
  for (int level = 0; level <= 255; level += 5) {
    analogWrite(PIN_BL, level);
    delay(20);
  }
  for (int level = 255; level >= 0; level -= 5) {
    analogWrite(PIN_BL, level);
    delay(20);
  }
}
"""
LCD13_DATA = dict(
    name="Waveshare Pico-LCD-1.3", category="display",
    summary="A 1.3 inch 240 x 240 colour LCD for the Raspberry Pi Pico with four keys and a joystick, all on Pico GPIO.",
    interfaces=["SPI", "GPIO"],
    specs=[["Display", "1.3 inch, 65K colours, 240 x 240 pixels (wiki)"],
           ["Interface", "4-wire SPI (wiki)"],
           ["Inputs", "keys A, B, X, Y and a 5-way joystick (up, down, left, right, press) (wiki table)"],
           ["Outline", "26.5 x 52.00 mm (wiki dimension line)"],
           ["Display size", "23.4 x 23.4 mm (wiki)"]],
    gotchas=["The keys and joystick use GP15 to GP21 and GP2, GP3, GP16 and GP18 to GP20. A module on any of those pins will clash with them.",
             "The wiki does not give a supply voltage range for this module. Do not assume the Pico's VSYS range.",
             "The wiki does not say how the keys and joystick are wired (pull-up or pull-down). Check the schematic before reading them.",
             "The wiki table spells the down key 'DOWM'. The pin is GP18, as the table's pin column shows."],
    model_notes="Outline (26.5 x 52 mm) and the display size (23.4 x 23.4 mm) come from the wiki's dimension and specification text. All pin names and Pico pins come from the wiki's connection table. The LCD glass, the four keys and the joystick are placed by eye; their positions are approximate. The board thickness and socket height are standard values.",
    sources=[S("Waveshare wiki: Pico-LCD-1.3", WS + "Pico-LCD-1.3",
               "connection table (LCD on GP8 to GP13, keys A/B/X/Y on GP15/GP17/GP19/GP21, joystick on GP2/GP16/GP18/GP20/GP3), outline 26.5 x 52 mm, display size 23.4 x 23.4 mm"),
             PICO_DS_SRC],
    code=dict(title="Fade the backlight on GP13", fqbn="rp2040:rp2040:rpipico", libraries=[]),
)
LCD13_BODY = ['kit.box("lcd_glass", 23.4, 23.4, 1.4, 0, 9.0, BT, kit.mat("lcd_glass", (0.03, 0.04, 0.07), 0, .2), 0.0)',
              'kit.box("key_a", 2.4, 2.4, 1.2, 5.0, -16.0, BT, P["steel"], 0.2)',
              'kit.box("key_b", 2.4, 2.4, 1.2, 9.0, -16.0, BT, P["steel"], 0.2)',
              'kit.box("key_x", 2.4, 2.4, 1.2, 5.0, -20.0, BT, P["steel"], 0.2)',
              'kit.box("key_y", 2.4, 2.4, 1.2, 9.0, -20.0, BT, P["steel"], 0.2)',
              'kit.box("joystick", 4.5, 4.5, 2.0, -5.0, -18.0, BT, P["steel"], 0.3)']
LCD13_PARTS = [(part("lcd", "1.3 inch LCD", "The 240 x 240 colour display on the front, driven over SPI from GP8 to GP12 and dimmed on GP13."), 0, 9.0, BT + 1.6),
               (part("keys", "Keys A, B, X, Y", "Four push keys on the front, wired to GP15, GP17, GP19 and GP21."), 7.0, -18.0, BT + 1.2),
               (part("joystick", "Joystick", "A five-way joystick: up GP2, down GP18, left GP16, right GP20, press GP3."), -5.0, -18.0, BT + 2.0),
               (SOCKET_PART, *SOCKET_ANCHOR)]
LCD13_WIRING = [WIRE("GND_38"), WIRE("VSYS")] + [WIRE(f"GP{n}") for n in range(8, 14)]


# ------------------------------------------------------------------ Pico-LCD-1.44 (LCD, four keys)
LCD144_PINS = [
    hp("GND_38", 38, "gnd", "Ground. The wiki table connects the module's GND to the Pico's GND."),
    hp("VSYS", 39, "lead", "VCC on the module, fed from VSYS (wiki table: 'Power input'). The wiki gives no supply voltage range for this module, so none is stated here."),
    hp("GP8", 11, "sig_in", "DC: data or command select (wiki table: GP8)."),
    hp("GP9", 12, "sig_in", "CS: chip select, active low (wiki table: GP9)."),
    hp("GP10", 14, "sig_in", "CLK: SPI clock (wiki table: GP10)."),
    hp("GP11", 15, "sig_in", "DIN: SPI data from the Pico to the LCD (wiki table: GP11, MOSI)."),
    hp("GP12", 16, "sig_in", "RST: LCD reset, active low (wiki table: GP12)."),
    hp("GP13", 17, "sig_in", "BL: backlight control (wiki table: GP13)."),
    hp("GP15", 20, "sig_out", "KEY0 (wiki table: 'User key KEY0'). The wiki gives no polarity; check the schematic."),
    hp("GP17", 22, "sig_out", "KEY1 (wiki table: 'User key KEY1'). The wiki gives no polarity."),
    hp("GP2", 4, "sig_out", "KEY2 (wiki table: 'User key KEY2'). The wiki gives no polarity."),
    hp("GP3", 5, "sig_out", "KEY3 (wiki table: 'User key KEY3'). The wiki gives no polarity."),
]
LCD144_SKETCH = r"""
// Fade the backlight of the Pico-LCD-1.44 on GP13 (BL, backlight control in the wiki table).
// The LCD is not initialised and the four keys are not read here. No library is used.

const int PIN_BL = 13;

void setup() {
  Serial.begin(115200);
  analogWriteRange(255);
  Serial.println("Backlight fade on GP13");
}

void loop() {
  for (int level = 0; level <= 255; level += 5) {
    analogWrite(PIN_BL, level);
    delay(20);
  }
  for (int level = 255; level >= 0; level -= 5) {
    analogWrite(PIN_BL, level);
    delay(20);
  }
}
"""
LCD144_DATA = dict(
    name="Waveshare Pico-LCD-1.44", category="display",
    summary="A 1.44 inch 128 x 128 colour LCD for the Raspberry Pi Pico with four keys, all on Pico GPIO.",
    interfaces=["SPI", "GPIO"],
    specs=[["Display", "1.44 inch, 65K colours, 128 x 128 pixels (wiki)"],
           ["Interface", "4-wire SPI (wiki)"],
           ["Inputs", "four keys, KEY0 to KEY3 (wiki table)"],
           ["Product size", "52.00 x 30.00 mm (wiki specification text)"],
           ["Display size", "25.5 x 26.5 mm (wiki specification text)"]],
    gotchas=["GP2 and GP3 are also the joystick pins on the Pico-LCD-1.3. They are different modules, so do not mix the two sketches.",
             "The wiki gives no supply voltage range for this module. Do not assume the Pico's VSYS range.",
             "The wiki does not say how the keys are wired. Check the schematic before reading them.",
             "GP8 to GP13 are used by the LCD. A module on the same pins will fight the screen."],
    model_notes="Product size (52 x 30 mm) and display size (25.5 x 26.5 mm) come from the wiki's specification text. Pin names and Pico pins come from the wiki's connection table. The LCD glass and the four keys are placed by eye. The board thickness and socket height are standard values.",
    sources=[S("Waveshare wiki: Pico-LCD-1.44", WS + "Pico-LCD-1.44",
               "connection table (LCD on GP8 to GP13, keys KEY0 to KEY3 on GP15, GP17, GP2, GP3), product size 52 x 30 mm, display size 25.5 x 26.5 mm, 128 x 128 pixels"),
             PICO_DS_SRC],
    code=dict(title="Fade the backlight on GP13", fqbn="rp2040:rp2040:rpipico", libraries=[]),
)
LCD144_BODY = ['kit.box("lcd_glass", 25.5, 26.5, 1.4, 0, 8.0, BT, kit.mat("lcd_glass", (0.03, 0.04, 0.07), 0, .2), 0.0)',
               'kit.box("key0", 2.4, 2.4, 1.2, -8.0, -18.0, BT, P["steel"], 0.2)',
               'kit.box("key1", 2.4, 2.4, 1.2, -4.0, -18.0, BT, P["steel"], 0.2)',
               'kit.box("key2", 2.4, 2.4, 1.2, 4.0, -18.0, BT, P["steel"], 0.2)',
               'kit.box("key3", 2.4, 2.4, 1.2, 8.0, -18.0, BT, P["steel"], 0.2)']
LCD144_PARTS = [(part("lcd", "1.44 inch LCD", "The 128 x 128 colour display on the front, driven over SPI from GP8 to GP12 and dimmed on GP13."), 0, 8.0, BT + 1.6),
                (part("keys", "Keys KEY0 to KEY3", "Four push keys on the front, wired to GP15, GP17, GP2 and GP3."), 0, -18.0, BT + 1.2),
                (SOCKET_PART, *SOCKET_ANCHOR)]
LCD144_WIRING = [WIRE("GND_38"), WIRE("VSYS")] + [WIRE(f"GP{n}") for n in range(8, 14)]


# ------------------------------------------------------------------ Pico-RTC-DS3231
RTC_PINS = [
    hp("3V3", 36, "power", "3V3(OUT) from the Pico. The wiki specification says the module runs at 3.3 V, so feed it from 3V3, not VSYS.", "3V3", accepts=[3.3, 3.3]),
    hp("GND_18", 18, "gnd", "Ground. The wiki's pinout picture marks GND on pin 18."),
    hp("GP20", 26, "io", "I2C0 SDA, data to the DS3231 (wiki pinout picture: GP20 SDA, labelled I2C0)."),
    hp("GP21", 27, "sig_in", "I2C0 SCL, clock from the Pico to the DS3231 (wiki pinout picture: GP21 SCL, labelled I2C0)."),
]
RTC_SKETCH = r"""
// Scan the I2C bus on the Pico-RTC-DS3231. The module uses I2C0 on GP20 (SDA) and GP21 (SCL), as the wiki's
// pinout picture labels them. The sketch lists the addresses that answer; it does not read the clock, so no
// register map is assumed. No library is used (Wire is part of the core).

#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.setSDA(20);
  Wire.setSCL(21);
  Wire.begin();
  Serial.println("I2C scan on GP20 (SDA) and GP21 (SCL)");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  Serial.print("devices: ");
  Serial.println(found);
  delay(2000);
}
"""
RTC_DATA = dict(
    name="Waveshare Pico-RTC-DS3231", category="module",
    summary="A real-time clock board for the Raspberry Pi Pico: a DS3231 on I2C0 (GP20, GP21) with a CR1220 backup cell.",
    interfaces=["I2C"],
    specs=[["RTC chip", "DS3231 (wiki and chip marking in the pinout picture)"],
           ["Operating voltage", "3.3 V (wiki specification)"],
           ["Backup battery", "2.3 V to 5.5 V (wiki specification); CR1220 holder (pinout picture)"],
           ["Operating temperature", "-40 C to 85 C (wiki specification)"],
           ["Current with backup", "100 nA to keep time and date (wiki specification)"],
           ["Outline", "21.00 x 52.00 mm (wiki dimension picture)"]],
    gotchas=["Power it from the Pico's 3V3(OUT) pin (3.3 V). The wiki specification says 3.3 V operation.",
             "The module's I2C is on GP20 and GP21 (I2C0). The Pico's default Wire pins are different, so set them in the sketch.",
             "The INT pin is not connected by default. The wiki says zero-ohm resistors R5, R6 and R7 connect it to GP3, 3V3_EN or RUN, and each has side effects (R6 and R7 can switch off or reset the Pico).",
             "The backup cell is a CR1220 in the holder. Without it the clock stops when the Pico loses power."],
    model_notes="Outline (21 x 52 mm), the 48.26 mm header span and the 17.78 mm row spacing come from the wiki's dimension picture. Pin names and Pico pins (3V3, GND, GP20 SDA, GP21 SCL) come from the wiki's pinout picture. The DS3231 chip, the CR1220 holder and its cell are simplified and placed by eye; the cell size is a standard value. The board thickness and socket height are standard values.",
    sources=[S("Waveshare wiki: Pico-RTC-DS3231", WS + "Pico-RTC-DS3231",
               "specification (3.3 V, backup 2.3 V to 5.5 V, -40 to 85 C, 100 nA), INT resistor options R5/R6/R7, Pico-RTC-DS3231 description"),
             S("Waveshare pinout picture (Pico-RTC-DS3231)", WS_IMG + "4/40/Pico-RTC-DS3231-details-inter.jpg",
               "pin highlights: 3V3(OUT), GND, GP20 SDA and GP21 SCL labelled I2C0, DS3231SN chip and CR1220 cell"),
             S("Waveshare dimension picture (Pico-RTC-DS3231)", WS_IMG + "a/ad/Pico-RTC-DS3231-details-dimension.jpg",
               "21.00 x 52.00 mm outline, 48.26 mm header span, 17.78 mm row spacing, 2.54 mm pitch"),
             PICO_DS_SRC],
    code=dict(title="Scan the I2C bus on GP20 and GP21", fqbn="rp2040:rp2040:rpipico", libraries=[]),
)
RTC_BODY = ['kit.box("ds3231", 6.0, 6.0, 1.2, 0, 2.0, BT, kit.mat("ic_ds3231", (0.03, 0.03, 0.035), 0, .4), 0.0)',
            'kit.cyl("cr1220_holder", 7.2, 1.2, 0, -10.0, BT, P["steel"], 40)',
            'kit.cyl("cr1220", 6.25, 2.0, 0, -10.0, BT + 1.2, P["steel"], 40)']
RTC_PARTS = [(part("rtc", "DS3231 real-time clock", "The clock chip. It keeps time and date and talks to the Pico over I2C on GP20 and GP21."), 0, 2.0, BT + 1.2),
             (part("battery", "CR1220 backup cell", "A coin cell that keeps the clock running while the Pico has no power."), 0, -10.0, BT + 3.2),
             (SOCKET_PART, *SOCKET_ANCHOR)]
RTC_WIRING = [WIRE("3V3"), WIRE("GND_18"), WIRE("GP20"), WIRE("GP21")]


# ------------------------------------------------------------------ Pico-10DOF-IMU (Rev2.1)
DOF_PINS = [
    hp("VSYS", 39, "power", "5 V power for the module. The wiki's pinout picture says 5 V and the module is powered from VSYS by default.", "VSYS", accepts=[5.0, 5.0]),
    hp("GND_38", 38, "gnd", "Ground. The wiki's pinout picture marks GND on pin 38."),
    hp("GP4", 6, "sig_out", "MPU.INT: interrupt output from the MPU9250 (wiki pinout picture; the default route, with a 0-ohm option to GP22)."),
    hp("GP5", 7, "sig_out", "LPS.INT: interrupt output from the LPS22HB barometer (wiki pinout picture; default route)."),
    hp("GP6", 9, "io", "SDA, I2C1 data (wiki: SDA fixed to GPIO6; the pinout picture labels it SDA)."),
    hp("GP7", 10, "sig_in", "SCL, I2C1 clock (wiki: SCL fixed to GPIO7; the pinout picture labels it SCL)."),
    hp("GP22", 29, "sig_in", "FSYNC: MPU9250 frame sync input (wiki pinout picture: default route, with a 0-ohm option to GP16)."),
]
DOF_SKETCH = r"""
// Scan the I2C bus on the Pico-10DOF-IMU (Rev2.1). The sensors sit on I2C1: SDA on GP6 and SCL on GP7
// (wiki: "SDA (GPIO6), SCL (GPIO7) pins are fixedly connected"). The sketch only lists the addresses that answer;
// no sensor register map is used. No library is used.

#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire1.setSDA(6);
  Wire1.setSCL(7);
  Wire1.begin();
  Serial.println("I2C scan on GP6 (SDA) and GP7 (SCL)");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire1.beginTransmission(addr);
    if (Wire1.endTransmission() == 0) {
      Serial.print("found device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  Serial.print("devices: ");
  Serial.println(found);
  delay(2000);
}
"""
DOF_DATA = dict(
    name="Waveshare Pico-10DOF-IMU (Rev2.1)", category="sensor",
    summary="A 10-degree-of-freedom sensor board for the Raspberry Pi Pico: an MPU9250 (accelerometer, gyro, magnetometer) and an LPS22HB barometer on I2C1.",
    interfaces=["I2C", "GPIO"],
    specs=[["Accelerometer", "16-bit, +/-2, 4, 8 or 16 g (wiki)"],
           ["Gyroscope", "16-bit, +/-250 to 2000 deg/s (wiki)"],
           ["Magnetometer", "14-bit, +/-4800 uT on the MPU9250 (wiki)"],
           ["Barometer", "260 to 1260 hPa, +/-0.025 hPa at room temperature (wiki)"],
           ["Operating voltage", "5 V (wiki specification)"],
           ["Board", "21.00 x 52.00 mm (wiki dimension picture)"]],
    gotchas=["This model is Rev2.1 (MPU9250). Rev3.1 uses an ICM20948 and its pins are not in the wiki's pin table here, so it is not modelled.",
             "The 40-pin power comes from VSYS by default. The wiki says zero-ohm resistors R13 to R15 let GP14 switch the module's power instead.",
             "The interrupt pins are routed by zero-ohm resistors: the default MPU INT is GP4, FSYNC is GP22 and LPS INT is GP5. The wiki gives the alternatives (INT GP22, FSYNC GP16, LPS INT GP3).",
             "The sensor I2C is on GP6 and GP7 (I2C1). Use Wire1 in the sketch, not the default Wire."],
    model_notes="Board 21 x 52 mm and the 48.26 mm header span are from the wiki's dimension picture. Pin names and Pico pins come from the wiki's Rev2.1 pinout picture and text. The MPU9250 and LPS22HB chips, the GP14 and resistor-option pads are simplified or placed by eye. The board thickness and socket height are standard values.",
    sources=[S("Waveshare wiki: Pico-10DOF-IMU", WS + "Pico-10DOF-IMU",
               "sensor specifications, Rev2.1 pinout text (SDA GPIO6, SCL GPIO7, MPU9250 INT GPIO4, FSYNC GPIO22, LPS22HB INT GPIO5, alternative 0-ohm routes), VSYS power and GPIO14 switch option, revision list"),
             S("Waveshare pinout picture (Pico-10DOF-IMU Rev2.1)", WS_IMG + "9/9a/Pico-10DOF-IMU-details.jpg",
               "pin names and order: VSYS 5 V, GND, GP4 MPU.INT, GP5 LPS.INT, GP6 SDA, GP7 SCL, GP22 FSYNC"),
             S("Waveshare dimension picture (Pico-10DOF-IMU)", WS_IMG + "f/f2/Pico-10DOF-IMU-details-size02.jpg",
               "21.00 x 52.00 mm outline, 48.26 mm header span, 17.78 mm row spacing"),
             PICO_DS_SRC],
    code=dict(title="Scan the I2C bus on GP6 and GP7", fqbn="rp2040:rp2040:rpipico", libraries=[]),
)
DOF_BODY = ['kit.box("mpu9250", 3.0, 3.0, 0.9, 0, 6.0, BT, kit.mat("ic_mpu", (0.03, 0.03, 0.035), 0, .4), 0.0)',
            'kit.box("lps22hb", 2.0, 2.0, 0.8, 4.0, -2.0, BT, kit.mat("ic_lps", (0.03, 0.03, 0.035), 0, .4), 0.0)']
DOF_PARTS = [(part("imu", "MPU9250 motion sensor", "Accelerometer, gyroscope and magnetometer in one chip. Its interrupt is on GP4 and its frame sync on GP22."), 0, 6.0, BT + 1.0),
             (part("baro", "LPS22HB barometer", "Air pressure sensor on the same I2C bus. Its interrupt is on GP5."), 4.0, -2.0, BT + 1.0),
             (SOCKET_PART, *SOCKET_ANCHOR)]
DOF_WIRING = [WIRE("VSYS"), WIRE("GND_38"), WIRE("GP4"), WIRE("GP5"), WIRE("GP6"), WIRE("GP7"), WIRE("GP22")]


# ------------------------------------------------------------------ Pico-CAN-B
CAN_PINS = [
    hp("VSYS", 39, "power", "Power input (pinout chart: VSYS 1.8 V to 5.5 V power supply). The module can also take VBUS.", "VSYS", accepts=[1.8, 5.5]),
    hp("VBUS", 40, "power", "Power input (pinout chart: VBUS 3.3 V to 5.5 V power supply). Not wired in the example.", "VBUS", accepts=[3.3, 5.5]),
    hp("GND_38", 38, "gnd", "Ground (pinout chart: GND on pin 38)."),
    hp("GP4", 6, "sig_out", "SPI0_MISO: data from the MCP2515 to the Pico (pinout chart). Use the Pico's SPI0 pins as the chart shows."),
    hp("GP5", 7, "sig_in", "SPI_CS0: chip select for the MCP2515, active low (pinout chart: 'default')."),
    hp("GP6", 9, "sig_in", "SPI_SCLK: SPI clock from the Pico (pinout chart)."),
    hp("GP7", 10, "sig_in", "SPI0_MOSI: data from the Pico to the MCP2515 (pinout chart)."),
    hp("GP19", 25, "sig_in", "SPI_CS1: second chip select, optional (pinout chart)."),
    hp("GP21", 27, "sig_out", "INT1: interrupt output from the MCP2515 (pinout chart: 'default')."),
    hp("GP22", 29, "sig_out", "INT2: second interrupt output, optional (pinout chart)."),
]
CAN_SKETCH = r"""
// Reset the MCP2515 CAN controller on the Pico-CAN-B over SPI, then read its CANSTAT register and print it.
// Wiring (wiki pinout chart): GP4 = MISO, GP5 = CS, GP6 = SCK, GP7 = MOSI. INT1 is on GP21.
// Instructions from the MCP2515 datasheet, table 12-1: RESET is 0xC0 and READ is 0x03.
// CANSTAT is register address 0x0E (MCP2515 register map). Its top three bits (OPMOD) show the operating mode;
// after RESET the chip is in configuration mode (table 12-1). No library is used.

#include <SPI.h>

const int PIN_CS = 5;

uint8_t readRegister(uint8_t addr) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(0x03);
  SPI.transfer(addr);
  uint8_t value = SPI.transfer(0x00);
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
  return value;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  SPI.setRX(4);
  SPI.setSCK(6);
  SPI.setTX(7);
  SPI.begin();
  delay(100);

  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(0xC0);            // RESET instruction
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
  delay(10);

  Serial.print("CANSTAT after reset = 0x");
  Serial.println(readRegister(0x0E), HEX);
}

void loop() {
  delay(1000);
}
"""
CAN_DATA = dict(
    name="Waveshare Pico-CAN-B", category="module",
    summary="A CAN bus module for the Raspberry Pi Pico: an MCP2515 CAN controller on SPI0 and an SIT65HVD230DR transceiver, with a screw terminal.",
    interfaces=["SPI", "CAN"],
    specs=[["CAN controller", "MCP2515, SPI interface (wiki)"],
           ["CAN transceiver", "SIT65HVD230DR (wiki)"],
           ["Baud rate", "5 kbit/s to 1000 kbit/s (wiki)"],
           ["Operating voltage", "3.3 V to 5 V (wiki specification)"],
           ["Termination", "120 ohm jumper (silkscreen: ON, 120R, OFF)"],
           ["Outline", "52 x 21 mm (wiki specification)"]],
    gotchas=["The CAN lines are on the screw terminal (H, L, G), not on the Pico's pins. Connect the module's H and L to the other node's H and L.",
             "Set the 120 ohm jumper only at the two ends of the bus. Leaving it on at a middle node, or off at both ends, changes the bus behaviour.",
             "The module's SPI is on GP4 to GP7 (SPI0 in the pinout chart). Set those pins in the sketch, because a different core may use different default SPI pins.",
             "INT1 (GP21) is the default interrupt. GP19 (CS1) and GP22 (INT2) are optional and not needed for one CAN controller."],
    model_notes="Outline (52 x 21 mm) and the pin names and Pico pins come from the wiki's pinout chart and dimension picture. The MCP2515 controller, the transceiver, the screw terminal and the 120 ohm jumper are simplified and placed by eye. The board thickness and socket height are standard values.",
    sources=[S("Waveshare wiki: Pico-CAN-B", WS + "Pico-CAN-B",
               "features (MCP2515 over SPI, SIT65HVD230DR transceiver, Pico header), specification (3.3 V to 5 V, 5 kbit/s to 1000 kbit/s, 52 x 21 mm)"),
             S("Waveshare pinout chart (Pico-CAN-B)", WS_IMG + "5/5f/Pico-can-b_Pinout.jpg",
               "pin names and order, SPI0_MISO GP4, SPI_CS0 GP5 (default), SPI_SCLK GP6, SPI0_MOSI GP7, SPI_CS1 GP19, INT1 GP21 (default), INT2 GP22, VBUS and VSYS power ranges"),
             S("Waveshare dimension picture (Pico-CAN-B)", WS_IMG + "9/99/Pico-can-b_Pinout2.jpg",
               "52 x 21 mm outline and board layout"),
             S("MCP2515 datasheet (Microchip, DS20001801K)", MCP_DS,
               "SPI instruction set table 12-1 (RESET 1100 0000, READ 0000 0011) and the register map (CANSTAT at 0x0E)"),
             PICO_DS_SRC],
    code=dict(title="Reset the MCP2515 and read CANSTAT", fqbn="rp2040:rp2040:rpipico", libraries=[]),
)
CAN_BODY = ['kit.box("terminal", 9.0, 8.0, 7.0, 0, 16.0, BT, P["plastic"], 0.5)',
            'kit.box("mcp2515", 6.0, 9.0, 1.4, 1.5, -2.0, BT, kit.mat("ic_mcp2515", (0.03, 0.03, 0.035), 0, .4), 0.0)',
            'kit.box("sit65", 4.0, 5.0, 1.2, -4.0, -2.0, BT, kit.mat("ic_sit65", (0.03, 0.03, 0.035), 0, .4), 0.0)',
            'kit.box("jumper", 4.5, 2.5, 1.2, -5.0, 9.0, BT, P["plastic"], 0.2)']
CAN_PARTS = [(part("mcp2515", "MCP2515 CAN controller", "The CAN controller. It talks to the Pico over SPI0 (GP4 to GP7) and raises INT1 on GP21."), 1.5, -2.0, BT + 1.4),
             (part("transceiver", "SIT65HVD230DR transceiver", "Turns the controller's logic signals into CAN bus levels on the terminal."), -4.0, -2.0, BT + 1.2),
             (part("terminal", "CAN screw terminal", "The bus connection, labelled H, L and G on the silkscreen."), 0, 16.0, BT + 4.0),
             (part("term_jumper", "120 ohm termination jumper", "Switches the bus termination on or off. Set it on at the two ends of the bus."), -5.0, 9.0, BT + 1.4),
             (SOCKET_PART, *SOCKET_ANCHOR)]
CAN_WIRING = [WIRE("VSYS"), WIRE("GND_38"), WIRE("GP4"), WIRE("GP5"), WIRE("GP6"), WIRE("GP7"), WIRE("GP21")]


# ------------------------------------------------------------------ Pico-8SEG-LED
SEG_PINS = [
    hp("VSYS", 39, "lead", "VCC on the module, fed from VSYS (wiki table: 'Power input'). The wiki gives no supply voltage range for this module, so none is stated here."),
    hp("GND_38", 38, "gnd", "Ground (wiki table: GND on the Pico's GND pins)."),
    hp("GP11", 15, "sig_in", "DIN: serial data input to the display's shift register (wiki table: 'Serial data input')."),
    hp("GP10", 14, "sig_in", "CLK: data input clock (wiki table: 'Data input clock pin')."),
    hp("GP9", 12, "sig_in", "RCLK: output latch clock (wiki table: 'Output latch register clock pin')."),
]
SEG_SKETCH = r"""
// Walk one lit bit along the Pico-8SEG-LED's serial shift register: DIN on GP11, CLK on GP10, latch (RCLK) on GP9.
// The wiki names the three lines (serial data input, data input clock, output latch clock) but does not give which
// bit drives which segment, so this sketch only moves one bit at a time. No library is used.

const int PIN_DIN = 11;
const int PIN_CLK = 10;
const int PIN_RCLK = 9;

void sendByte(uint8_t value) {
  digitalWrite(PIN_RCLK, LOW);
  shiftOut(PIN_DIN, PIN_CLK, MSBFIRST, value);
  digitalWrite(PIN_RCLK, HIGH);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_DIN, OUTPUT);
  pinMode(PIN_CLK, OUTPUT);
  pinMode(PIN_RCLK, OUTPUT);
  Serial.println("Walking one lit bit on GP11 (DIN), GP10 (CLK), GP9 (RCLK)");
}

void loop() {
  for (int bit = 0; bit < 8; bit++) {
    sendByte(1 << bit);
    delay(300);
  }
}
"""
SEG_DATA = dict(
    name="Waveshare Pico-8SEG-LED", category="display",
    summary="A 4-digit 8-segment display board (0.4 inch digits) for the Raspberry Pi Pico, driven by three serial lines on GP9 to GP11.",
    interfaces=["GPIO", "serial shift register"],
    specs=[["Display", "4-digit, 8-segment, 0.4 inch digits (wiki title and specification)"],
           ["Interface", "serial: data input, data clock and output latch (wiki pin table)"],
           ["Outline", "21 x 52.00 mm (wiki specification)"]],
    gotchas=["The wiki gives no supply voltage range. VSYS is shown as a lead with no range, so do not assume the Pico's VSYS figure.",
             "The wiki does not say which bit lights which segment or digit. Use the wiki's demo code for the mapping.",
             "GP9 to GP11 are used by the display. A module on those pins will fight the display."],
    model_notes="Outline (21 x 52 mm), the 0.4 inch digit size and the three-line interface come from the wiki. Pin names and Pico pins come from the wiki's connection table. The display window is placed by eye and its segment layout is not modelled. The board thickness and socket height are standard values.",
    sources=[S("Waveshare wiki: Pico-8SEG-LED", WS + "Pico-8SEG-LED",
               "title (4-digit 8-segment display), specification (0.4 inch digits, 21 x 52 mm), connection table (VSYS, GND, GP11 serial data, GP10 clock, GP9 latch)"),
             PICO_DS_SRC],
    code=dict(title="Walk one bit along the shift register", fqbn="rp2040:rp2040:rpipico", libraries=[]),
)
SEG_BODY = ['kit.box("digits", 13.0, 40.0, 1.4, 0, 0, BT, kit.mat("seg_window", (0.04, 0.02, 0.02), 0, .25), 0.0)']
SEG_PARTS = [(part("display", "4-digit 8-segment display", "Four 0.4 inch digits in a row along the board. The three serial lines drive all segments through the shift register."), 0, 0, BT + 1.4),
             (SOCKET_PART, *SOCKET_ANCHOR)]
SEG_WIRING = [WIRE("VSYS"), WIRE("GND_38"), WIRE("GP11"), WIRE("GP10"), WIRE("GP9")]


# ------------------------------------------------------------------ Pico-2CH-RS232 and Pico-2CH-RS485
def uart_pins(names):
    """names: (ch0 tx, ch0 rx, ch1 tx, ch1 rx) as the wiki's connection table spells them."""
    t0, r0, t1, r1 = names
    return [
        hp("VSYS", 39, "lead", "VCC on the module, fed from VSYS (wiki table: 'Power input'). The wiki gives no supply voltage range for this module, so none is stated here."),
        hp("GND_38", 38, "gnd", "Ground (wiki table: the module's GND is on the Pico's GND pins)."),
        hp("GP0", 1, "uart", f"Channel 0 transmit line on GP0 (wiki table: {t0}, listed against the Pico's UART transmit pin). GP0 is UART0 on the Pico."),
        hp("GP1", 2, "uart", f"Channel 0 receive line on GP1 (wiki table: {r0}, listed against the Pico's UART receive pin). GP1 is UART0 on the Pico."),
        hp("GP4", 6, "uart", f"Channel 1 transmit line on GP4 (wiki table: {t1}, the UART transmit pin)."),
        hp("GP5", 7, "uart", f"Channel 1 receive line on GP5 (wiki table: {r1}, the UART receive pin)."),
    ]


UART_PINS = uart_pins(("TXD0", "RXD0", "TXD1", "RXD1"))
RS485_PINS = uart_pins(("TX_CH0", "RX_CH0", "TX_CH1", "RX_CH1"))
RS232_SKETCH = r"""
// Bridge the two UART channels of the Pico-2CH-RS232 module: channel 0 on GP0 (TX) and GP1 (RX), channel 1 on
// GP4 (TX) and GP5 (RX). Bytes arriving on one channel go out on the other. The pin names come from the wiki's table.
// The sketch sets each UART's pins before begin(), so it does not depend on the core's defaults. No library is used.

void setup() {
  Serial.begin(115200);
  Serial1.setTX(0);
  Serial1.setRX(1);
  Serial1.begin(115200);
  Serial2.setTX(4);
  Serial2.setRX(5);
  Serial2.begin(115200);
  Serial.println("Bridging GP0/GP1 with GP4/GP5 at 115200 baud");
}

void loop() {
  while (Serial1.available() > 0) {
    Serial2.write(Serial1.read());
  }
  while (Serial2.available() > 0) {
    Serial1.write(Serial2.read());
  }
}
"""
RS485_SKETCH = r"""
// Bridge the two UART channels of the Pico-2CH-RS485 module: channel 0 on GP0 (TX) and GP1 (RX), channel 1 on
// GP4 (TX) and GP5 (RX). Bytes arriving on one channel go out on the other. The wiki's pin table lists no
// direction-control pin for the RS485 transceiver, so this sketch does not switch driver direction: check the
// wiki's demo before using it on a real bus. No library is used.

void setup() {
  Serial.begin(115200);
  Serial1.setTX(0);
  Serial1.setRX(1);
  Serial1.begin(115200);
  Serial2.setTX(4);
  Serial2.setRX(5);
  Serial2.begin(115200);
  Serial.println("Bridging GP0/GP1 with GP4/GP5 at 115200 baud");
}

void loop() {
  while (Serial1.available() > 0) {
    Serial2.write(Serial1.read());
  }
  while (Serial2.available() > 0) {
    Serial1.write(Serial2.read());
  }
}
"""
RS232_DATA = dict(
    name="Waveshare Pico-2CH-RS232", category="module",
    summary="A two-channel RS232 module for the Raspberry Pi Pico: two UART channels (GP0/GP1 and GP4/GP5) converted to RS232 by an SP3232EEN.",
    interfaces=["UART", "RS232"],
    specs=[["Transceiver", "SP3232EEN (wiki title)"],
           ["Channels", "2 (wiki title)"],
           ["Pico pins", "GP0, GP1 (channel 0) and GP4, GP5 (channel 1) (wiki table)"],
           ["Outline", "21.00 x 52.00 mm (wiki specification)"]],
    gotchas=["GP0 and GP1 are UART0 on the Pico. Anything else on those pins (including a USB serial bridge) will fight the module.",
             "The wiki gives no supply voltage range for this module, so none is stated here. Do not assume the Pico's VSYS figure.",
             "The Pico pins are 3.3 V logic. The RS232 side has its own levels, set by the transceiver, so do not connect an RS232 line directly to a GPIO."],
    model_notes="Outline (21 x 52 mm) and the transceiver name come from the wiki. Pin names and Pico pins come from the wiki's connection table. The transceiver, the connector and the other parts are simplified and placed by eye. The board thickness and socket height are standard values.",
    sources=[S("Waveshare wiki: Pico-2CH-RS232", WS + "Pico-2CH-RS232",
               "title (2-channel RS232, SP3232EEN transceiver), specification (21.00 x 52.00 mm), connection table (VSYS, GND, GP0 TXD0, GP1 RXD0, GP4 TXD1, GP5 RXD1)"),
             PICO_DS_SRC],
    code=dict(title="Bridge the two UART channels", fqbn="rp2040:rp2040:rpipico", libraries=[]),
)
RS485_DATA = dict(
    name="Waveshare Pico-2CH-RS485", category="module",
    summary="A two-channel RS485 module for the Raspberry Pi Pico: two UART channels (GP0/GP1 and GP4/GP5) converted to RS485 by an SP3485.",
    interfaces=["UART", "RS485"],
    specs=[["Transceiver", "SP3485 (wiki title)"],
           ["Channels", "2 (wiki title)"],
           ["Pico pins", "GP0, GP1 (channel 0) and GP4, GP5 (channel 1) (wiki table)"],
           ["Outline", "52.5 x 21 mm (wiki specification)"]],
    gotchas=["The wiki's pin table lists no direction-control pin for the RS485 transceiver. Check the wiki's demo before assuming the driver switches itself.",
             "GP0 and GP1 are UART0 on the Pico. Anything else on those pins will fight the module.",
             "The wiki gives no supply voltage range for this module, so none is stated here. Do not assume the Pico's VSYS figure.",
             "The Pico pins are 3.3 V logic. The bus side has its own levels, set by the transceiver."],
    model_notes="Outline (52.5 x 21 mm) and the transceiver name come from the wiki. Pin names and Pico pins come from the wiki's connection table. The transceiver, the terminal and the other parts are simplified and placed by eye. The board thickness and socket height are standard values.",
    sources=[S("Waveshare wiki: Pico-2CH-RS485", WS + "Pico-2CH-RS485",
               "title (2-channel RS485, SP3485 transceiver), specification (52.5 x 21 mm), connection table (VSYS, GND, GP0 TX_CH0, GP1 RX_CH0, GP4 TX_CH1, GP5 RX_CH1)"),
             PICO_DS_SRC],
    code=dict(title="Bridge the two UART channels", fqbn="rp2040:rp2040:rpipico", libraries=[]),
)
UART_BODY = ['kit.box("transceiver", 5.0, 4.0, 1.2, 0, 0, BT, kit.mat("ic_sp3", (0.03, 0.03, 0.035), 0, .4), 0.0)',
             'kit.box("connector", 12.0, 8.0, 8.0, 0, 16.0, BT, P["plastic"], 0.4)']
UART_PARTS = [(part("transceiver", "RS232 transceiver", "Converts the Pico's UART lines to RS232 levels for the two channels."), 0, 0, BT + 1.2),
              (part("connector", "Two-channel connector", "The external connector for both channels, placed by eye."), 0, 16.0, BT + 4.0),
              (SOCKET_PART, *SOCKET_ANCHOR)]
RS485_PARTS = [(part("transceiver", "RS485 transceiver", "Converts the Pico's UART lines to RS485 differential levels for the two channels."), 0, 0, BT + 1.2),
               (part("connector", "Two-channel terminal", "The external terminal for both channels, placed by eye."), 0, 16.0, BT + 4.0),
               (SOCKET_PART, *SOCKET_ANCHOR)]
UART_WIRING = [WIRE("VSYS"), WIRE("GND_38"), WIRE("GP0"), WIRE("GP1"), WIRE("GP4"), WIRE("GP5")]


# ------------------------------------------------------------------ emit everything
def emit_all():
    emit_hat("waveshare-pico-oled-1-3", "Waveshare Pico-OLED-1.3.", 25, 52,
             OLED_PINS, OLED_PARTS, OLED_BODY, dict(OLED_DATA, wiring=OLED_WIRING), "reset_pulse", OLED_SKETCH)
    emit_hat("waveshare-pico-lcd-1-14", "Waveshare Pico-LCD-1.14 (V1).", 25, 52,
             LCD114_PINS, LCD114_PARTS, LCD114_BODY, dict(LCD114_DATA, wiring=LCD114_WIRING), "backlight_fade", LCD114_SKETCH)
    emit_hat("waveshare-pico-lcd-1-3", "Waveshare Pico-LCD-1.3.", 26.5, 52,
             LCD13_PINS, LCD13_PARTS, LCD13_BODY, dict(LCD13_DATA, wiring=LCD13_WIRING), "backlight_fade", LCD13_SKETCH)
    emit_hat("waveshare-pico-lcd-1-44", "Waveshare Pico-LCD-1.44.", 30, 52,
             LCD144_PINS, LCD144_PARTS, LCD144_BODY, dict(LCD144_DATA, wiring=LCD144_WIRING), "backlight_fade", LCD144_SKETCH)
    emit_hat("waveshare-pico-rtc-ds3231", "Waveshare Pico-RTC-DS3231.", 21, 52,
             RTC_PINS, RTC_PARTS, RTC_BODY, dict(RTC_DATA, wiring=RTC_WIRING), "i2c_scan", RTC_SKETCH)
    emit_hat("waveshare-pico-10dof-imu", "Waveshare Pico-10DOF-IMU Rev2.1.", 21, 52,
             DOF_PINS, DOF_PARTS, DOF_BODY, dict(DOF_DATA, wiring=DOF_WIRING), "i2c_scan", DOF_SKETCH)
    emit_hat("waveshare-pico-can-b", "Waveshare Pico-CAN-B.", 21, 52,
             CAN_PINS, CAN_PARTS, CAN_BODY, dict(CAN_DATA, wiring=CAN_WIRING), "canstat_read", CAN_SKETCH)
    emit_hat("waveshare-pico-8seg-led", "Waveshare Pico-8SEG-LED.", 21, 52,
             SEG_PINS, SEG_PARTS, SEG_BODY, dict(SEG_DATA, wiring=SEG_WIRING), "shift_walk", SEG_SKETCH)
    emit_hat("waveshare-pico-2ch-rs232", "Waveshare Pico-2CH-RS232.", 21, 52,
             UART_PINS, UART_PARTS, UART_BODY, dict(RS232_DATA, wiring=UART_WIRING), "uart_bridge", RS232_SKETCH)
    emit_hat("waveshare-pico-2ch-rs485", "Waveshare Pico-2CH-RS485.", 21, 52.5,
             RS485_PINS, RS485_PARTS, UART_BODY, dict(RS485_DATA, wiring=UART_WIRING), "uart_bridge", RS485_SKETCH)


if __name__ == "__main__":
    emit_all()
    print("wrote 10 HAT components")
