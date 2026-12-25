"""Batch: Arduino Mega 2560 Rev3 (round 5, group arduino-kicad).

Sources that were downloaded and read:
  * Arduino Mega 2560 Rev3 datasheet, A000067 (pin tables 5.1 to 5.6, outline and mount-hole drawing
    on page 14, ratings, USB and VIN limits), https://docs.arduino.cc/resources/datasheets/A000067-datasheet.pdf
  * Arduino Mega 2560 Rev3 pinout picture, A000067 full pinout (page 1, pin names and their order),
    https://docs.arduino.cc/resources/pinouts/A000067-full-pinout.pdf
  * ATmega2560 datasheet (Microchip DS40002211A): operating VCC 1.8 to 5.5 V, absolute maximum 6.0 V,
    40 mA absolute per I/O pin.

No KiCad footprint exists for the Mega in kicad-footprints (Module.pretty has only Arduino_Nano and
Arduino_UNO_R2/R3), so the header positions come from the datasheet outline drawing (page 14).
Geometry is approximate (see model_notes in the part): the pin pitch is 2.54 mm, the header rows were measured
off the drawing and are within about 0.5 mm.
"""
from common import S, pin, part, emit

PITCH = 2.54
BOARD_W, BOARD_H = 98.2, 52.7           # measured on the datasheet outline drawing (scale from its printed 46 mm dimension)
OX, OY = BOARD_W / 2, BOARD_H / 2       # drawing mm -> model mm (board centred on 0,0)

# (id, label, kind, text, gpio-number or None)
TOP_ROW = [   # top edge, left to right: 26 pins in three groups of 10, 8 and 8
    ("D21_SCL", "D21/SCL", "gpio", "Digital pin 21. Also the I2C clock (SCL), the same signal as the SCL pin on the header. I2C needs pull-up resistors.", 21),
    ("D20_SDA", "D20/SDA", "gpio", "Digital pin 20. Also the I2C data line (SDA), the same signal as the SDA pin on the header. I2C needs pull-up resistors.", 20),
    ("AREF", "AREF", "analog", "Optional ADC reference. Use only with analogReference(EXTERNAL), never above 5 V.", None),
    ("GND_T", "GND", "gnd", "Ground.", None),
    ("D13", "D13", "gpio", "Digital pin 13. Also drives the on-board L LED (LED_BUILTIN).", 13),
    ("D12", "D12", "gpio", "Digital pin 12. 5 V logic, 20 mA per pin recommended.", 12),
    ("D11", "D11", "gpio", "Digital pin 11. 5 V logic, 20 mA per pin recommended.", 11),
    ("D10", "D10", "gpio", "Digital pin 10. 5 V logic, 20 mA per pin recommended.", 10),
    ("D9", "D9", "gpio", "Digital pin 9. 5 V logic, 20 mA per pin recommended.", 9),
    ("D8", "D8", "gpio", "Digital pin 8. 5 V logic, 20 mA per pin recommended.", 8),
    ("D7", "D7", "gpio", "Digital pin 7. 5 V logic, 20 mA per pin recommended.", 7),
    ("D6", "D6", "gpio", "Digital pin 6. 5 V logic, 20 mA per pin recommended.", 6),
    ("D5", "D5", "gpio", "Digital pin 5. 5 V logic, 20 mA per pin recommended.", 5),
    ("D4", "D4", "gpio", "Digital pin 4. 5 V logic, 20 mA per pin recommended.", 4),
    ("D3", "D3", "gpio", "Digital pin 3. 5 V logic, 20 mA per pin recommended.", 3),
    ("D2", "D2", "gpio", "Digital pin 2. 5 V logic, 20 mA per pin recommended.", 2),
    ("D1", "D1/TX0", "uart", "TX0: Serial transmit. It goes to the USB-serial chip, so Serial.print shows up on the PC. Anything wired here can block uploads.", 1),
    ("D0", "D0/RX0", "uart", "RX0: Serial receive. It comes from the USB-serial chip. Anything wired here can block uploads.", 0),
    ("D14", "D14/TX3", "gpio", "TX3: Serial3 transmit.", 14),
    ("D15", "D15/RX3", "gpio", "RX3: Serial3 receive.", 15),
    ("D16", "D16/TX2", "gpio", "TX2: Serial2 transmit.", 16),
    ("D17", "D17/RX2", "gpio", "RX2: Serial2 receive.", 17),
    ("D18", "D18/TX1", "gpio", "TX1: Serial1 transmit.", 18),
    ("D19", "D19/RX1", "gpio", "RX1: Serial1 receive.", 19),
    ("D20", "D20", "gpio", "Digital pin 20, the same signal as D20/SDA on the top header. The Mega has two copies of SDA and SCL.", 20),
    ("D21", "D21", "gpio", "Digital pin 21, the same signal as D21/SCL on the top header.", 21),
]
BOTTOM_POWER = [   # bottom edge, left group of eight
    ("NC", "NC", "nc", "Not connected.", None),
    ("IOREF", "IOREF", "power", "Logic reference: 5 V on this board. Shields read it to match their logic level.", None),
    ("RESET", "RESET", "ctl", "Pull low to reset the board (same as the reset button).", None),
    ("3V3", "+3V3", "power", "3.3 V output from the on-board regulator. Small current only, about 50 mA per the pinout.", None),
    ("5V", "+5V", "power", "5 V output from USB or from the regulator. Its current is shared with the whole board.", None),
    ("GND_B1", "GND", "gnd", "Ground.", None),
    ("GND_B2", "GND", "gnd", "Ground.", None),
    ("VIN", "VIN", "power", "Unregulated input, 6 to 20 V on the pinout (7 to 12 V recommended in the datasheet). The regulator turns it into 5 V.", None),
]
ANALOG = [("A%d" % i, "A%d" % i, "analog", "Analog input %d (10-bit ADC, 0 to 5 V). Also digital pin D%d, so it is also a digital I/O." % (i, 54 + i), 54 + i) for i in range(16)]
RIGHT_LHS = [("5V_L", "+5V", "power", "5 V output from USB or the regulator. Top of the left 18-pin column.", None)]
RIGHT_RHS = [("5V_R", "+5V", "power", "5 V output from USB or the regulator. Top of the right 18-pin column.", None)]
for k in range(32):
    d = 22 + k
    (RIGHT_LHS if d % 2 == 0 else RIGHT_RHS).append(("D%d" % d, "D%d" % d, "gpio", "Digital pin %d, 5 V logic, 20 mA per pin recommended." % d, d))
RIGHT_LHS.append(("GND_L", "GND", "gnd", "Ground. Bottom of the left column.", None))
RIGHT_RHS.append(("GND_R", "GND", "gnd", "Ground. Bottom of the right column.", None))

# ---- positions, measured on the outline drawing (mm, origin at the board's bottom-left corner)
def top_x(group_starts):
    xs = []
    for start, n in group_starts:
        xs += [start + k * PITCH for k in range(n)]
    return xs

TOP_X = top_x([(19.13, 10), (44.73, 8), (67.79, 8)])
BOT_X = top_x([(28.8, 8), (50.1, 8), (72.9, 8)])
TOP_Y, BOT_Y = 50.5, 2.5
RIGHT_Y = [TOP_Y - k * PITCH for k in range(18)]
LHS_X, RHS_X = 93.5, 96.0

layout = []   # (id, label, kind, text, gpio, x, y)
for (pid, lab, kind, text, g), x in zip(TOP_ROW, TOP_X):
    layout.append((pid, lab, kind, text, g, x, TOP_Y))
for (pid, lab, kind, text, g), x in zip(BOTTOM_POWER + ANALOG, BOT_X):
    layout.append((pid, lab, kind, text, g, x, BOT_Y))
for (pid, lab, kind, text, g), y in zip(RIGHT_LHS, RIGHT_Y):
    layout.append((pid, lab, kind, text, g, LHS_X, y))
for (pid, lab, kind, text, g), y in zip(RIGHT_RHS, RIGHT_Y):
    layout.append((pid, lab, kind, text, g, RHS_X, y))

assert len(layout) == 86, len(layout)
assert len({r[0] for r in layout}) == 86

PINS = []
for pid, lab, kind, text, g, x, y in layout:
    kw = {}
    if g is not None:
        kw["gpio"] = g
    if pid in ("5V", "5V_L", "5V_R", "IOREF"):
        PINS.append(pin(pid, lab, "power", text, [lab], volts=5.0, **kw))
    elif pid == "3V3":
        PINS.append(pin(pid, lab, "power", text, [lab], volts=3.3, **kw))
    elif pid == "VIN":
        PINS.append(pin(pid, lab, "power", text, [lab], volts=9.0, **kw))
    else:
        PINS.append(pin(pid, lab, kind, text, [lab], **kw))

# model positions of every pin, in model mm
POS = [(r[0], round(r[5] - OX, 2), round(r[6] - OY, 2)) for r in layout]
PARTS_POS = {   # part id: (x, y, sx, sy, sz) in drawing mm, approximate (placed from the pinout picture)
    "mcu": (55.0, 27.0, 14.0, 14.0, 1.6),
    "usb_chip": (20.0, 38.0, 7.0, 7.0, 1.2),
    "usb": (1.7, 37.6, 16.0, 12.0, 10.0),
    "power_jack": (3.8, 7.4, 14.4, 9.2, 10.0),
    "reset": (7.5, 22.0, 4.0, 4.0, 2.0),
    "crystal": (33.0, 36.0, 11.0, 4.0, 4.0),
    "leds": (32.0, 46.0, 8.0, 2.0, 1.2),
    "icsp": (70.0, 28.0, 5.1, 7.6, 2.5),
}
HOLES = [(15.2, 50.4), (89.5, 50.4), (13.9, 2.5), (96.0, 2.5), (65.5, 35.3), (65.5, 7.5)]

def _groups(vals, gap=2.6):
    vals = sorted(vals)
    out, cur = [], [vals[0]]
    for v in vals[1:]:
        if v - cur[-1] > gap:
            out.append(cur); cur = [v]
        else:
            cur.append(v)
    out.append(cur)
    return out


HDRS = []   # (centre x, centre y, width, depth) of each female header housing, from the pin positions
for _row_y in sorted({y for _i, x, y in POS if x < 43}):
    for g in _groups([x for _i, x, y in POS if y == _row_y and x < 43]):
        HDRS.append((round((g[0] + g[-1]) / 2, 3), _row_y, round(g[-1] - g[0] + 2.54, 3), 2.54))
_col = [(x, y) for _i, x, y in POS if x > 43]
_xs, _ys = sorted({x for x, y in _col}), sorted({y for x, y in _col})
HDRS.append((round((_xs[0] + _xs[-1]) / 2, 3), round((_ys[0] + _ys[-1]) / 2, 3), round(_xs[-1] - _xs[0] + 2.54, 3), round(_ys[-1] - _ys[0] + 2.54, 3)))

BUILD = '''
"""Arduino Mega 2560 Rev3. Units: mm, Z up.
Board outline is about 98.2 x 52.7 mm: measured on the datasheet outline drawing (A000067 page 14), scaled from its printed
46 mm dimension. Not an exact value. Pin names and their order along each header are from the datasheet pin tables and the
pinout picture. Header pitch is 2.54 mm; the positions are measured off the drawing (about 0.5 mm accuracy). The 18-pin
column that holds the 5V and GND pins of D22-D53 is placed on the inner side (left column = LHS in the datasheet); the
Arduino's full-pinout PDF (page 3, D22-D53) confirms it: even pins D22-D52 in the inner column, odd pins D23-D53 at the board edge, +5V at the digital-header end. The chips, connectors,
LEDs, crystal, reset button and ICSP header are placed by eye from the pinout picture (approximate).
The shield headers are drawn as female housings (8.5 mm) over the pin positions, and the DC jack as a black barrel socket.
"""
import kit
kit.start()
P = kit.palette()
BT = 1.6
W, H = {W}, {H}
OX, OY = W / 2, H / 2
board = kit.box("pcb", W, H, BT, 0, 0, 0, P["pcb_blue"])
for hx, hy in {HOLES}:
    x, y = hx - OX, hy - OY
    kit.drill(board, 1.6, x, y)
    kit.torus("hole_ring", 2.0, 0.2, x, y, BT, P["tin"])

for pid, x, y in {POS}:
    kit.drill(board, 0.5, x, y)
    for zz in (BT, -0.035):
        kit.cyl("pad", 0.8, 0.035, x, y, zz, P["gold"], 24)
    kit.box("mouth", 1.0, 1.0, 0.05, x, y, BT + 8.5, P["gold"])
    kit.pin_anchor(pid, x, y, BT + 9.0)

# female shield headers (black housings 8.5 mm tall; each pin position above shows a gold contact opening)
for cx, cy, hw, hh in {HDRS}:
    kit.box("header", hw, hh, 8.5, cx, cy, BT, P["plastic"], 0.12)

for name, (x, y, sx, sy, sz) in {PARTS}.items():
    mx, my = x - OX, y - OY
    color = P["ic"] if name in ("mcu", "usb_chip") else P["steel"] if name in ("usb", "reset") else P["plastic"] if name == "power_jack" else P["ic"]
    kit.box(name, sx, sy, sz, mx, my, BT, color, 0.1)
    if name == "power_jack":   # the round barrel opening on the outer face
        kit.cyl("power_jack_hole", 3.0, 0.3, mx - sx / 2 - 0.1, my, BT + sz / 2, P["ic"], 32, axis="X")
    kit.part_anchor(name, mx, my, BT + sz)
kit.export()
'''.replace("{W}", repr(BOARD_W)).replace("{H}", repr(BOARD_H)).replace("{HOLES}", repr([(round(a, 2), round(b, 2)) for a, b in HOLES])) \
    .replace("{HDRS}", repr(HDRS)).replace("{POS}", repr(POS)).replace("{PARTS}", repr(PARTS_POS))

PARTS = [
    part("mcu", "ATmega2560", "The main chip: 16 MHz, 256 KB flash, 8 KB SRAM. It runs your sketch. Its pins reach the headers."),
    part("usb_chip", "ATmega16U2", "The second chip. It is a USB-to-serial bridge: it talks to your PC on USB and to the main chip on the serial pins."),
    part("usb", "USB-B connector", "The square USB port for power and programming (the printer-style socket)."),
    part("power_jack", "Power jack", "Barrel jack for an external supply. Use it with VIN if you do not run the board from USB."),
    part("reset", "RESET button", "Restarts the sketch. Pressing it pulls the RESET pin low."),
    part("crystal", "16 MHz crystal", "Sets the clock for the main chip. The Mega runs at 16 MHz."),
    part("leds", "On-board LEDs", "The power LED (ON), the USB TX and RX LEDs, and the L LED on D13 (LED_BUILTIN)."),
    part("icsp", "ICSP header", "A 2x3 pin header for programming the main chip directly, without the bootloader."),
]

SKETCH_NAME = "serial_ports"
SKETCH = """// Arduino Mega 2560: four hardware serial ports.
// Serial is the USB port (shows in the Serial Monitor). Serial1, Serial2 and Serial3 are on the headers:
//   Serial1: TX1 = D18, RX1 = D19
//   Serial2: TX2 = D16, RX2 = D17
//   Serial3: TX3 = D14, RX3 = D15
// Serial0 (D0 and D1) is the USB line, so it is not used here.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  Serial1.begin(9600);
  Serial2.begin(9600);
  Serial3.begin(9600);
  Serial.println("Mega 2560 ready");
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  Serial1.println("hello from Serial1");
  Serial2.println("hello from Serial2");
  Serial3.println("hello from Serial3");
  Serial.println("sent to Serial1, Serial2 and Serial3");
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
"""

DATA = dict(
    name="Arduino Mega 2560 Rev3",
    category="board",
    summary="The big Arduino: an ATmega2560 with 54 digital pins, 16 analog inputs and four hardware serial ports, on a 98 x 53 mm board.",
    logic_v=5.0,
    max_input_v=5.5,
    interfaces=["UART", "I2C", "SPI", "ADC", "PWM"],
    camera=[25, 150, 75],
    specs=[
        ["Microcontroller", "ATmega2560, 16 MHz"],
        ["Flash / SRAM / EEPROM", "256 KB (8 KB used by the bootloader) / 8 KB / 4 KB"],
        ["Digital I/O", "54 (D0 to D53)"],
        ["Analog inputs", "16 (A0 to A15)"],
        ["Serial ports", "4 UARTs: Serial to Serial3"],
        ["USB-serial chip", "ATmega16U2"],
        ["Logic level", "5 V (IOREF is 5 V)"],
        ["Power in", "USB 5 V, or VIN 6 to 20 V (7 to 12 V recommended)"],
        ["Current per I/O pin", "20 mA recommended (40 mA absolute maximum)"],
        ["Board size", "about 98 x 53 mm (approximate)"],
    ],
    pins=PINS,
    parts=PARTS,
    gotchas=[
        "D0 and D1 are the USB serial line (RX0 and TX0). Keep them free while you upload, or the upload fails.",
        "Serial1 to Serial3 use D18/D19, D16/D17 and D14/D15. Do not reuse those pins while the port is in use.",
        "The 3V3 pin gives only about 50 mA, and every I/O pin is limited to 20 mA. Power motors and LED strips from their own supply, with a common ground.",
        "The Mega has two copies of SDA and SCL: on the top header (D20/SDA, D21/SCL) and on the digital pins D20 and D21. They are the same signals.",
    ],
    model_notes=("Pin names, their order along each header, the 16 analog pins (D54 to D69) and the power pins are from the datasheet pin tables and "
                 "the pinout picture. Board size (98.2 x 52.7 mm), the header rows and the four 1.6 mm holes near the header are measured from the "
                 "datasheet outline drawing (scale taken from its printed 46 mm dimension): approximate, about 0.5 mm. The 2.54 mm pitch is exact. "
                 "The D22-D53 columns follow page 3 of Arduino's full-pinout PDF: even pins inner, odd pins at the board edge, +5V at the end nearest the main digital header. The chips, USB and "
                 "power connectors, reset button, crystal, LEDs and ICSP header are placed by eye from the pinout picture: approximate."),
    sources=[
        S("Arduino Mega 2560 Rev3 datasheet (A000067)", "https://docs.arduino.cc/resources/datasheets/A000067-datasheet.pdf",
          "pin tables 5.1 to 5.6, ratings, board outline and mount-hole drawing (page 14), USB and VIN limits"),
        S("Arduino Mega 2560 Rev3 full pinout (A000067)", "https://docs.arduino.cc/resources/pinouts/A000067-full-pinout.pdf",
          "pin names next to each header position, the power and analog pin order, the 20 mA per I/O and 50 mA per 3V3 notes"),
        S("Arduino Mega 2560 Rev3 product page", "https://docs.arduino.cc/hardware/mega-2560/",
          "board family and the official product description"),
        S("ATmega2560 datasheet (Microchip DS40002211A)",
          "https://ww1.microchip.com/downloads/en/DeviceDoc/ATmega640-1280-1281-2560-2561-Datasheet-DS40002211A.pdf",
          "VCC 1.8 to 5.5 V operating range, 6.0 V maximum operating voltage, 40 mA absolute per I/O pin"),
    ],
    code=dict(title="Four serial ports at once", fqbn="arduino:avr:mega", libraries=[]),
)

emit("arduino-mega-2560", BUILD, DATA, SKETCH_NAME, SKETCH)
print("arduino-mega-2560 written")
