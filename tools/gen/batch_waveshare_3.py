"""Batch: Waveshare displays and interface modules (round 15, group waveshare3).

OLED and LCD modules with their own wiki pages (waveshare.com/wiki/<name>): pin tables from the wiki's pinout
tables (SPI/I2C or the 8-pin Raspberry Pi table), sizes and chip names from the wiki specification lists, and
the 2-CH UART to Ethernet module from its wiki pinout list. No pin numbers are printed on most wiki pinouts, so
the header pads are drawn in the wiki's listed order at a 2.54 mm pitch (a model choice, not a wiki number).
Boards (anything that needs pincaps.json) are not in this batch.

    python tools/gen/batch_waveshare_3.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://www.waveshare.com/wiki/"
BT = 1.6
PCB = "(0.03, 0.14, 0.42)"

# ---------------------------------------------------------------- templates

GEOM = '''
"""{title}. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
{geom_note}
The panel is a simple box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = {bt}
fam.board({w}, {h}, BT, {pcb}, holes=[], hole_r=1.6)
fam.header_row({pins}, {x0}, {y0}, BT, direction="x", label_side=1, label_text={labels})
kit.box("panel", {dw}, {dh}, 1.2, {dx}, {dy}, BT, kit.mat("panel_glass", (0.01, 0.01, 0.02), 0, .2), 0.1)
kit.part_anchor("display", {dx}, {dy}, BT + 2.6)
kit.export()
'''

SCAN_SKETCH = """
// Scan the I2C bus and print the address of the display.
// Library-free: uses only the Wire library that ships with the Arduino core.
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
  Serial.println("Scanning the I2C bus...");
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Device at 0x");
      if (addr < 16) Serial.print("0");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("No device found. Check VCC, GND, SDA and SCL.");
  Serial.println("Scan done.");
  delay(3000);
}
"""

RESET_SKETCH = """
// Wiring check for an SPI display: pulse RST low then high, then turn the backlight on.
// Library-free: it does not draw anything. Add the panel's driver library to draw text or images.
const int PIN_RST = 8;
const int PIN_DC = 9;
const int PIN_CS = 10;
const int PIN_BL = 6;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_RST, OUTPUT);
  pinMode(PIN_DC, OUTPUT);
  pinMode(PIN_CS, OUTPUT);
  pinMode(PIN_BL, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  digitalWrite(PIN_DC, HIGH);
  digitalWrite(PIN_RST, HIGH);
  delay(50);
  digitalWrite(PIN_RST, LOW);
  delay(100);
  digitalWrite(PIN_RST, HIGH);
  delay(100);
  digitalWrite(PIN_BL, HIGH);
  Serial.println("Reset pulse sent. Backlight on.");
}

void loop() {}
"""

RESET_NOBL_SKETCH = """
// Wiring check for an SPI OLED: pulse RST low then high. The OLED has no backlight pin.
// Library-free: it does not draw anything. Add the panel's driver library to draw text or images.
const int PIN_RST = 8;
const int PIN_DC = 9;
const int PIN_CS = 10;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_RST, OUTPUT);
  pinMode(PIN_DC, OUTPUT);
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  digitalWrite(PIN_DC, HIGH);
  digitalWrite(PIN_RST, HIGH);
  delay(50);
  digitalWrite(PIN_RST, LOW);
  delay(100);
  digitalWrite(PIN_RST, HIGH);
  delay(100);
  Serial.println("Reset pulse sent.");
}

void loop() {}
"""

# ---------------------------------------------------------------- pin helpers

def vcc(lo, hi, text):
    return pin("VCC", "VCC", "power", text, ["3.3 V / 5 V input"] if hi == 5.0 else ["3.3 V input"], accepts=[lo, hi])


GND = pin("GND", "GND", "gnd", "Ground.")


def sig(pid, name, text, tags=()):
    return pin(pid, name, "sig_in", text, list(tags))


def spi_pins(rst_label="RST", dc_label="DC", bl=False, cs_label="CS", vlo=3.3, vhi=5.0, vtext=""):
    """SPI order of the wiki tables: VCC, GND, DIN, CLK, CS, DC, RST (and BL on the 8-pin LCD cable)."""
    out = [vcc(vlo, vhi, vtext or "Power input. The wiki lists 3.3V/5V; the logic level follows the supply."), GND,
           sig("DIN", "DIN", "SPI data in (MOSI). The wiki's table names it DIN.", ["SPI MOSI"]),
           sig("CLK", "CLK", "SPI clock in (SCLK). The wiki's table names it CLK.", ["SPI SCK"]),
           sig("CS", "CS", "Chip select, low active (wiki).", ["SPI CS"]),
           sig("DC", "DC", "Data/command select: low for a command, high for data (wiki).", ["D/C"]),
           sig("RST", "RST", "Reset, low active (wiki).", ["reset"])]
    if bl:
        out.append(sig("BL", "BL", "Backlight input (wiki 8-pin table). Tie it high for always-on, or drive it from a PWM pin to dim."))
    return out


def i2c_pins(vlo=3.3, vhi=5.0, vtext=""):
    return [vcc(vlo, vhi, vtext or "3.3V/5V power input (wiki pinout table)."), GND,
            pin("SDA", "SDA", "io", "I2C data (bidirectional). Needs pull-up resistors on the host bus (the module's own pull-ups are not stated on the wiki).", ["I2C SDA"]),
            pin("SCL", "SCL", "io", "I2C clock. Needs pull-up resistors on the host bus.", ["I2C SCL"])]


def uno_spi(bl=False):
    w = [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"},
         {"pin": "DIN", "to": "arduino-uno-r3:D11"}, {"pin": "CLK", "to": "arduino-uno-r3:D13"},
         {"pin": "CS", "to": "arduino-uno-r3:D10"}, {"pin": "DC", "to": "arduino-uno-r3:D9"},
         {"pin": "RST", "to": "arduino-uno-r3:D8"}]
    if bl:
        w.append({"pin": "BL", "to": "arduino-uno-r3:D6"})
    return w


UNO_I2C = [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"},
           {"pin": "SDA", "to": "arduino-uno-r3:SDA"}, {"pin": "SCL", "to": "arduino-uno-r3:SCL"}]


def header_geom(pins, w, h, dw, dh, dx, dy):
    """Header of len(pins) pads on the -Y edge (2.54 mm pitch, centred), display box at (dx, dy)."""
    n = len(pins)
    x0 = -(n - 1) * 1.27
    y0 = -h / 2 + 2.5
    return x0, y0


def build_text(title, geom_note, w, h, pins, dw, dh, dx, dy):
    x0, y0 = header_geom(pins, w, h, dw, dh, dx, dy)
    labels = {p: p for p in pins}
    return GEOM.format(title=title, geom_note=geom_note, bt=BT, w=w, h=h, pcb=PCB,
                       pins=repr(pins), x0=round(x0, 2), y0=round(y0, 2), labels=repr(labels),
                       dw=dw, dh=dh, dx=dx, dy=dy).lstrip()


def mk(cid, name, summary, interfaces, specs, pins, gotchas, sources, sketch, sketch_name, wiring,
       geom, title, geom_note, notes, uno_fqbn="arduino:avr:uno", parts_text="The display panel (glass, drawn as a box placed by eye)."):
    w, h, dw, dh, dx, dy = geom
    pin_ids = [p["id"] for p in pins]
    build = build_text(title, geom_note, w, h, pin_ids, dw, dh, dx, dy)
    data = dict(
        name=name, category="display", summary=summary, interfaces=interfaces,
        specs=specs, pins=pins,
        parts=[part("display", "Display panel", parts_text)],
        gotchas=gotchas,
        model_notes=notes,
        sources=sources,
        code=dict(title=sketch[0], fqbn=uno_fqbn, libraries=[]),
        wiring=wiring,
    )
    emit(cid, build, data, sketch_name, sketch[1])


def src(label, page, used):
    return S(label, WIKI + page, used)


# ---------------------------------------------------------------- OLED modules

mk("waveshare-0-96-oled-module", "Waveshare 0.96 inch OLED module (SSD1315, 128 x 64)",
   "A 26 x 26 mm white-and-blue OLED with 128 x 64 pixels, selectable between a 4-wire SPI bus and I2C. The SSD1315 controller is on the module.",
   ["SPI", "I2C"],
   [["Operating voltage", "3.3V/5V (wiki)"], ["Interface", "4-wire SPI / I2C (wiki)"], ["Driver", "SSD1315 (wiki)"],
    ["Resolution", "128 x 64 pixels (wiki)"], ["Outline dimensions", "26.0 mm x 26.0 mm (wiki)"],
    ["Display size", "21.74 mm x 11.18 mm (wiki)"], ["Operating temperature", "-20 C to 70 C (wiki)"],
    ["Current", "about 25 mA full on and 1.5 mA full off at 3.3 V (wiki FAQ)"]],
   [vcc(3.3, 5.0, "3.3V/5V power input (wiki pinout table)."), GND,
    sig("DIN", "DIN", "SPI data input (wiki). In I2C mode this pin is SDA.", ["SPI MOSI"]),
    sig("CLK", "CLK", "SPI clock input (wiki). In I2C mode this pin is SCL.", ["SPI SCK"]),
    sig("CS", "CS", "Chip select, low active (wiki). Not used in I2C mode.", ["SPI CS"]),
    sig("DC", "DC", "Data/command: low for a command, high for data (wiki). In I2C mode it sets the address (0x3C or 0x3D).", ["D/C"]),
    sig("RST", "RST", "Reset, low active (wiki, pin label RES).", ["reset"])],
   ["Default bus is 4-wire SPI. Solder the 0 ohm R1 for SPI or R2 for I2C on the back (wiki hardware configuration), so check the bus before wiring.",
    "The wiki's Arduino demo wires DIN to D11 and CLK to D13 (SPI). This OLED is a 3.3 V and 5 V module, but the wiki says the logic level follows the supply.",
    "OLED pixels burn in: do not leave one screen on for a long time (wiki FAQ).",
    "The module lights only after the program drives it; VCC and GND alone leave the panel dark (wiki FAQ)."],
   [src("Waveshare wiki: 0.96inch OLED Module", "0.96inch_OLED_Module", "spec list (SSD1315, 128 x 64, 26.0 mm outline, 21.74 x 11.18 mm display), pin table, bus option resistors, FAQ current figures"),],
   ("Pulse the OLED reset (wiring check)", RESET_NOBL_SKETCH), "spi_reset_check",
   [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"}, {"pin": "DIN", "to": "arduino-uno-r3:D11"},
    {"pin": "CLK", "to": "arduino-uno-r3:D13"}, {"pin": "CS", "to": "arduino-uno-r3:D10"}, {"pin": "DC", "to": "arduino-uno-r3:D9"},
    {"pin": "RST", "to": "arduino-uno-r3:D8"}],
   (26.0, 26.0, 21.74, 11.18, 0.0, 2.0), "Waveshare 0.96 inch OLED module",
   "Module 26.0 x 26.0 mm and display 21.74 x 11.18 mm are from the wiki's specification list. The 2.54 mm header pitch and the header position are drawn by eye, because the wiki gives no pad drawing.",
   "Module outline (26.0 x 26.0 mm) and display area (21.74 x 11.18 mm) are exact from the wiki. The board thickness (1.6 mm) is a typical PCB value, not from the wiki. The seven pins are drawn in the wiki's table order along one edge at 2.54 mm pitch, a model choice (the wiki prints no pin numbers). The wiring example uses the SPI bus, as the wiki's Arduino demo does.")

# ---------------------------------------------------------------- more OLED modules

def spi_oled_pins(dc="DC", rst="RST", clk="CLK", extra_nc=False):
    return [vcc(3.3, 5.0, "3.3V/5V power input (wiki pinout table)."), GND,
            sig("DIN", "DIN", "SPI data input (wiki). In I2C mode this pin is SDA.", ["SPI MOSI"]),
            sig(clk, clk, "SPI clock input (wiki). In I2C mode this pin is SCL.", ["SPI SCK"]),
            sig("CS", "CS", "Chip select, low active (wiki).", ["SPI CS"]),
            sig(dc, dc, "Data/command: low for a command, high for data (wiki).", ["D/C"]),
            sig(rst, rst, "Reset, low active (wiki).", ["reset"])]


SPI_OLED_WIRE = [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"},
                 {"pin": "DIN", "to": "arduino-uno-r3:D11"}, {"pin": "CLK", "to": "arduino-uno-r3:D13"},
                 {"pin": "CS", "to": "arduino-uno-r3:D10"}, {"pin": "DC", "to": "arduino-uno-r3:D9"},
                 {"pin": "RST", "to": "arduino-uno-r3:D8"}]

mk("waveshare-0-91-oled-module", "Waveshare 0.91 inch OLED module (SSD1306, 128 x 32, I2C)",
   "A 36 x 12.5 mm white OLED with 128 x 32 pixels on a four-pin I2C connection. The SSD1306 controller is on the module.",
   ["I2C"],
   [["Operating voltage", "3.3V (wiki specification list)"], ["Power input", "3.3V/5V (wiki pinout table)"],
    ["Interface", "I2C (wiki)"], ["Driver", "SSD1306 (wiki)"], ["Resolution", "128 x 32 (wiki)"],
    ["Dimension", "36 x 12.5 mm (wiki)"], ["Display colour", "White (wiki)"]],
   i2c_pins(3.3, 5.0),
   ["The module is I2C only with four pins (wiki). Do not wire SPI signals to it.",
    "The SSD1306 has 128 x 64 pixels but this panel uses only the top half, 128 x 32 (wiki). Set the panel height to 32 rows in the driver.",
    "The wiki gives 3.3 V in the specification list and 3.3V/5V in the pinout table. Use 3.3 V if you are unsure of the module's regulator.",
    "The wiki does not say whether the module has I2C pull-ups. If the scan finds nothing, check the bus pull-ups."],
   [src("Waveshare wiki: 0.91inch OLED Module", "0.91inch_OLED_Module", "specification list (3.3V, I2C, SSD1306, 128 x 32, 36 x 12.5 mm), four-pin table VCC GND SDA SCL")],
   ("Scan the I2C bus", SCAN_SKETCH), "scan_i2c", UNO_I2C,
   (36.0, 12.5, 30.0, 8.0, 0.0, 1.0), "Waveshare 0.91 inch OLED module",
   "Module 36 x 12.5 mm from the wiki. The panel box is placed by eye: the wiki gives no active-area size. The 2.54 mm pitch and the header position are drawn by eye.",
   "Module outline (36 x 12.5 mm) is exact from the wiki. The active-area box (30 x 8 mm) is a placeholder by eye, not a wiki number. The four pins are drawn in the wiki's order (VCC, GND, SDA, SCL) at 2.54 mm pitch on one edge, a model choice because the wiki prints no pad drawing. The board thickness (1.6 mm) is a typical value.")

mk("waveshare-0-49-oled-module", "Waveshare 0.49 inch OLED module (SSD1315, 64 x 32, I2C)",
   "A 15.5 x 13 mm OLED with 64 x 32 pixels on a four-pin I2C connection. The SSD1315 controller is on the module.",
   ["I2C"],
   [["Operating voltage", "5V/3.3V (wiki specification list)"], ["Interface", "I2C (wiki)"], ["Chip", "SSD1315 (wiki)"],
    ["Resolution", "64 x 32 (wiki)"], ["Board size", "15.50 x 13.00 mm (wiki)"], ["Display size", "14.4 x 11.5 mm (wiki)"],
    ["Pixel size", "0.155 x 0.155 mm (wiki)"], ["Display colour", "Black, White (wiki)"]],
   i2c_pins(3.3, 5.0, "3.3V / 5V power input (wiki pinout table)."),
   ["The module is I2C only (wiki). It has no SPI option, so the four pins are all it needs.",
    "The SSD1315 has 128 x 64 pixels but this panel uses only the top half of its buffer, 64 x 32 (wiki). Set the driver to 64 x 32 columns and rows.",
    "The wiki does not state the module's I2C pull-up resistors. If the scan finds nothing, check the bus pull-ups.",
    "At this size the header pads are fine-pitch on many units; solder with care."],
   [src("Waveshare wiki: 0.49inch OLED Module", "0.49inch_OLED_Module", "specification list (5V/3.3V, I2C, SSD1315, 64 x 32, board 15.50 x 13.00 mm, display 14.4 x 11.5 mm, pixel 0.155 mm), pinout VCC GND SDA SCL")],
   ("Scan the I2C bus", SCAN_SKETCH), "scan_i2c", UNO_I2C,
   (15.5, 13.0, 14.4, 11.5, 0.0, 1.0), "Waveshare 0.49 inch OLED module",
   "Board 15.50 x 13.00 mm and display 14.4 x 11.5 mm are from the wiki. The header position and pitch are drawn by eye (the wiki gives no pad drawing).",
   "Board outline and display area are exact from the wiki. The four pins are drawn in the wiki's order at 2.54 mm pitch on one edge, a model choice because the wiki prints no pad drawing. The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-27-rgb-oled-module", "Waveshare 1.27 inch RGB OLED module (SSD1351, 128 x 96)",
   "A 1.27 inch full-colour OLED with 128 x 96 pixels and 262K colours, on a 4-wire SPI bus. The SSD1351 controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V/5V (wiki); the power and logic voltage must match"], ["Interface", "4-wire SPI, 3-wire SPI (wiki)"],
    ["Controller", "SSD1351 (wiki)"], ["Resolution", "128(H) RGB x 96(V) (wiki)"], ["Dimension", "25.708 x 19.28 mm (wiki)"],
    ["Pixel size", "0.047 x 0.185 mm (wiki)"], ["Display colour", "262K colour (wiki)"]],
   [vcc(3.3, 5.0, "Power input, 3.3V/5V (wiki). Keep the power and logic voltage the same."), GND,
    sig("DIN", "DIN", "SPI data input (MOSI).", ["SPI MOSI"]),
    sig("SCL", "SCL", "SPI clock input (wiki labels it SCL).", ["SPI SCK"]),
    sig("CS", "CS", "Chip select, active low (wiki).", ["SPI CS"]),
    sig("DC", "DC", "Data/command: low for command, high for data (wiki).", ["D/C"]),
    sig("RST", "RST", "Reset signal, active low (wiki).", ["reset"])],
   ["The module is SPI only (wiki). Its PS note says to pay attention to the bus; wire DIN and SCL to the SPI pins.",
    "Keep the power and logic voltage the same: the wiki warns the module will not work properly otherwise.",
    "The wiki gives one dimension (25.708 x 19.28 mm) and does not say whether it is the module or the active area. The model uses it as the module outline."],
   [src("Waveshare wiki: 1.27inch RGB OLED Module", "1.27inch_RGB_OLED_Module", "specification list (SSD1351, 128(H) RGB x 96(V), 25.708 x 19.28 mm, 262K colour, 3.3V/5V) and pinout table VCC GND DIN SCL CS DC RST")],
   ("Pulse the OLED reset (wiring check)", RESET_NOBL_SKETCH), "spi_reset_check",
   [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"},
    {"pin": "DIN", "to": "arduino-uno-r3:D11"}, {"pin": "SCL", "to": "arduino-uno-r3:D13"},
    {"pin": "CS", "to": "arduino-uno-r3:D10"}, {"pin": "DC", "to": "arduino-uno-r3:D9"},
    {"pin": "RST", "to": "arduino-uno-r3:D8"}],
   (25.708, 19.28, 21.7, 15.3, 0.0, 2.0), "Waveshare 1.27 inch RGB OLED module",
   "Outline 25.708 x 19.28 mm from the wiki's single dimension. The header pitch and position are drawn by eye.",
   "The outline is the wiki's only dimension and is used as the module outline (the wiki does not say module or active area). The active-area box is a placeholder by eye. Seven pins are drawn in the wiki's order at 2.54 mm pitch, a model choice. The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-5-rgb-oled-module", "Waveshare 1.5 inch RGB OLED module (SSD1351, 128 x 128)",
   "A 1.5 inch square full-colour OLED with 128 x 128 pixels and 65K colours on a 4-wire SPI bus. The SSD1351 controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V/5V (wiki)"], ["Interface", "4-wire SPI, 3-wire SPI (wiki)"], ["Controller", "SSD1351 (wiki)"],
    ["Resolution", "128(H) RGB x 128(V) (wiki)"], ["Dimension", "26.855 x 26.855 mm (wiki)"],
    ["Pixel size", "0.045 x 0.194 mm (wiki)"], ["Display colour", "65K colour (wiki)"]],
   [vcc(3.3, 5.0, "3.3V/5V power input (wiki pinout table)."), GND,
    sig("DIN", "DIN", "SPI data input (MOSI).", ["SPI MOSI"]),
    sig("SCL", "SCL", "SPI clock input (wiki labels it SCL).", ["SPI SCK"]),
    sig("CS", "CS", "Chip select, active low (wiki).", ["SPI CS"]),
    sig("DC", "DC", "Data/command: low for command, high for data (wiki).", ["D/C"]),
    sig("RST", "RST", "Reset signal, active low (wiki).", ["reset"])],
   ["SPI only (wiki PS note). Wire DIN and SCL to the board's SPI pins, not to any other pins.",
    "The wiki says to keep the power and logic voltages the same, or the module will not work properly.",
    "The pixel pitch is 0.045 mm across and 0.194 mm down (wiki), so the panel is not square in pixel terms; the drawing code needs that in mind."],
   [src("Waveshare wiki: 1.5inch RGB OLED Module", "1.5inch_RGB_OLED_Module", "specification list (SSD1351, 128(H) RGB x 128(V), 26.855 x 26.855 mm, 65K colour, 3.3V/5V) and pinout VCC GND DIN SCL CS DC RST")],
   ("Pulse the OLED reset (wiring check)", RESET_NOBL_SKETCH), "spi_reset_check",
   [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"},
    {"pin": "DIN", "to": "arduino-uno-r3:D11"}, {"pin": "SCL", "to": "arduino-uno-r3:D13"},
    {"pin": "CS", "to": "arduino-uno-r3:D10"}, {"pin": "DC", "to": "arduino-uno-r3:D9"},
    {"pin": "RST", "to": "arduino-uno-r3:D8"}],
   (26.855, 26.855, 22.0, 22.0, 0.0, 2.0), "Waveshare 1.5 inch RGB OLED module",
   "Outline 26.855 x 26.855 mm from the wiki. The header pitch and position are drawn by eye.",
   "The outline is the wiki's dimension (26.855 x 26.855 mm) and is used as the module outline. The active-area box is a placeholder by eye. Seven pins are drawn in the wiki's order at 2.54 mm pitch, a model choice. The board thickness (1.6 mm) is a typical value.")

mk("waveshare-0-95-rgb-oled", "Waveshare 0.95 inch RGB OLED (SSD1331, 96 x 64)",
   "A 0.95 inch full-colour OLED, 96 x 64 pixels and 65K colours, on a 4-wire SPI bus with a curved horizontal header. The SSD1331 controller is on the module.",
   ["SPI"],
   [["Working voltage", "3.3V/5V (wiki)"], ["Communication interface", "SPI (wiki)"], ["Driver chip", "SSD1331 (wiki)"],
    ["Resolution", "96 x 64 pixel (wiki)"], ["Dimension", "31.7 x 37 mm (wiki)"], ["Display colour", "RGB, 65K (wiki)"],
    ["Operating temperature", "-20 C to 70 C (wiki)"], ["Visible angle", "> 160 degrees (wiki)"]],
   [vcc(3.3, 5.0, "3.3V/5V power input (wiki pinout table)."), GND,
    pin("NC", "NC", "nc", "Not connected (wiki pinout table lists NC between GND and DIN)."),
    sig("DIN", "DIN", "SPI data input (MOSI).", ["SPI MOSI"]),
    sig("CLK", "CLK", "SPI clock input.", ["SPI SCK"]),
    sig("CS", "CS", "Chip select, low active (wiki).", ["SPI CS"]),
    sig("DC", "D/C", "Command signal: low for command, high for data (wiki).", ["D/C"]),
    sig("RST", "RES", "Reset signal, low active (wiki labels it RES).", ["reset"])],
   ["SPI only (wiki PS note). The NC pin between GND and DIN has no connection.",
    "The wiki labels the reset pin RES and the command pin D/C. The model uses RST and DC ids for the same two pins.",
    "The module's logic level follows its supply (3.3V/5V, wiki). Keep both the same."],
   [src("Waveshare wiki: 0.95inch RGB OLED (A)", "0.95inch_RGB_OLED_(A)", "introduction (curved/horizontal pinheader), specification list (SSD1331, 96 x 64, 31.7 x 37 mm, RGB 65K, 3.3V/5V), pinout VCC GND NC DIN CLK CS D/C RES")],
   ("Pulse the OLED reset (wiring check)", RESET_NOBL_SKETCH), "spi_reset_check",
   [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"},
    {"pin": "DIN", "to": "arduino-uno-r3:D11"}, {"pin": "CLK", "to": "arduino-uno-r3:D13"},
    {"pin": "CS", "to": "arduino-uno-r3:D10"}, {"pin": "DC", "to": "arduino-uno-r3:D9"},
    {"pin": "RST", "to": "arduino-uno-r3:D8"}],
   (31.7, 37.0, 24.0, 16.0, 0.0, 6.0), "Waveshare 0.95 inch RGB OLED",
   "Outline 31.7 x 37 mm from the wiki. The header is drawn along one edge; the wiki calls it a curved horizontal pinheader, which this model does not copy.",
   "Outline 31.7 x 37 mm is the wiki's dimension and is used as the module outline. The active-area box is a placeholder by eye. Seven pins plus one NC pad are drawn in the wiki's order at 2.54 mm pitch; the curved header of the real module is not modelled. The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-54-oled-module", "Waveshare 1.54 inch OLED module (SSD1309, 128 x 64)",
   "A 1.54 inch white OLED, 128 x 64 pixels, on a 4-wire SPI bus or I2C. The SSD1309 controller is on the module.",
   ["SPI", "I2C"],
   [["Operating voltage", "3.3V / 5V (wiki)"], ["Communication interface", "SPI / I2C (wiki)"], ["Driver", "SSD1309 (wiki)"],
    ["Resolution", "128 x 64 pixels (wiki)"], ["Pixel size", "0.254 x 0.254 mm (wiki)"], ["Display size", "35.05 x 17.52 mm (wiki)"],
    ["Module size", "43 x 37.5 mm (wiki)"]],
   [vcc(3.3, 5.0, "5V/3.3V power input (wiki pinout table)."), GND,
    sig("DIN", "DIN", "SPI data input. In I2C mode this pin is SDA (wiki).", ["SPI MOSI"]),
    sig("CLK", "CLK", "SPI clock input. In I2C mode this pin is SCL (wiki).", ["SPI SCK"]),
    sig("CS", "CS", "Chip selection, low active (wiki). Not used in I2C mode.", ["SPI CS"]),
    sig("DC", "DC", "Data/command: low for command, high for data. In I2C mode it sets the I2C address (wiki).", ["D/C"]),
    sig("RST", "RST", "Reset, low active (wiki).", ["reset"])],
   ["Two buses: the wiki's default table is SPI, and the same header carries I2C with DIN as SDA and CLK as SCL. Pick the bus before you wire.",
    "The module lights only after the program drives it (wiki FAQ). VCC and GND alone leave the panel dark.",
    "Do not leave a static picture on the panel for long: OLED burn-in is permanent (wiki FAQ)."],
   [src("Waveshare wiki: 1.54inch OLED Module", "1.54inch_OLED_Module", "parameters (3.3V/5V, SPI/I2C, SSD1309, 128 x 64, pixel 0.254 mm, display 35.05 x 17.52 mm, module 43 x 37.5 mm) and pinout table")],
   ("Pulse the OLED reset (wiring check)", RESET_NOBL_SKETCH), "spi_reset_check", SPI_OLED_WIRE,
   (43.0, 37.5, 35.05, 17.52, 0.0, 4.0), "Waveshare 1.54 inch OLED module",
   "Module 43 x 37.5 mm and display 35.05 x 17.52 mm are from the wiki. The header is drawn by eye along one edge.",
   "Module outline and display area are exact from the wiki. The seven pins are drawn in the wiki's order at 2.54 mm pitch, a model choice. The board thickness (1.6 mm) is a typical value. The wiring example uses SPI.")

mk("waveshare-2-42-oled-module", "Waveshare 2.42 inch OLED module (SSD1309, 128 x 64)",
   "A 2.42 inch white OLED, 128 x 64 pixels, with a 4-wire SPI default and an I2C option. The SSD1309 controller is on the module.",
   ["SPI", "I2C"],
   [["Operating voltage", "3.3V / 5V (wiki)"], ["Communication interface", "4-wire SPI (default) / I2C (wiki)"],
    ["Driver chip", "SSD1309 (wiki)"], ["Resolution", "128 x 64 pixels (wiki)"], ["Display size", "55.01 x 27.49 mm (wiki)"],
    ["Pixel size", "0.4 x 0.4 mm (wiki)"], ["Module size", "61.50 x 39.50 mm (wiki)"]],
   [vcc(3.3, 5.0, "3.3V/5V power input (wiki pinout table)."), GND,
    sig("DIN", "DIN", "SPI data input. In I2C mode this pin is SDA (wiki).", ["SPI MOSI"]),
    sig("CLK", "CLK", "SPI clock input. In I2C mode this pin is SCL (wiki).", ["SPI SCK"]),
    sig("CS", "CS", "Chip selection, low active (wiki).", ["SPI CS"]),
    pin("NC", "NC", "nc", "Not connected (wiki pinout table)."),
    sig("DC", "DC", "Data/command: low for command, high for data (wiki).", ["D/C"]),
    sig("ADDR", "Address", "I2C address selection in I2C mode (wiki pinout table).", ["I2C address"]),
    sig("RST", "RES", "Reset, low active (wiki labels it RES).", ["reset"])],
   ["The wiki's default bus is 4-wire SPI. Switching to I2C changes what DIN, CLK and DC do, so set the module's bus before you wire.",
    "The panel is large: the wiki's module size (61.50 x 39.50 mm) is about three times the 1.54 inch module's, so check the mounting space.",
    "The wiki's FAQ sets the 2.42 inch OLED's full-on current at about 196 mA at 3.3 V (wiki FAQ). Power it from a supply that can deliver that."],
   [src("Waveshare wiki: 2.42inch OLED Module", "2.42inch_OLED_Module", "parameters (3.3V/5V, 4-wire SPI default / I2C, SSD1309, 128 x 64, display 55.01 x 27.49 mm, module 61.50 x 39.50 mm), pinout table, FAQ current 196 mA"),],
   ("Pulse the OLED reset (wiring check)", RESET_NOBL_SKETCH), "spi_reset_check", SPI_OLED_WIRE,
   (61.5, 39.5, 55.01, 27.49, 0.0, 3.0), "Waveshare 2.42 inch OLED module",
   "Module 61.50 x 39.50 mm and display 55.01 x 27.49 mm are from the wiki. The header is drawn by eye along one edge.",
   "Module outline and display area are exact from the wiki. The nine pins are drawn in the wiki's table order at 2.54 mm pitch, a model choice. The board thickness (1.6 mm) is a typical value. The wiring example uses SPI.")

mk("waveshare-1-32-oled-module", "Waveshare 1.32 inch OLED module (SSD1327, 128 x 96)",
   "A 1.32 inch monochrome OLED, 128 x 96 pixels, on a 4-wire SPI bus. The SSD1327 controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V/5V (wiki)"], ["Controller", "SSD1327 (wiki)"], ["Resolution", "128 x 96 pixels (wiki)"],
    ["Outline dimensions", "32.6 mm x 28.3 mm (wiki)"], ["Display dimensions", "26.86 mm x 20.14 mm (wiki)"]],
   [vcc(3.3, 5.0, "3.3V/5V power supply (wiki). IO high level equals the supply voltage."), GND,
    sig("DIN", "DIN", "SPI data input (wiki).", ["SPI MOSI"]),
    sig("CLK", "CLK", "SPI clock input (wiki).", ["SPI SCK"]),
    sig("CS", "CS", "Chip selection, low active (wiki).", ["SPI CS"]),
    pin("NC1", "NC", "nc", "Not connected in SPI mode (wiki pinout table)."),
    sig("DC", "DC", "Data/command: low for commands, high for data (wiki).", ["D/C"]),
    pin("NC2", "NC (address)", "nc", "Address selection pin in I2C mode; not connected in SPI mode (wiki pinout table)."),
    sig("RST", "RES", "Reset, low active (wiki labels it RES).", ["reset"])],
   ["The wiki says the IO high level and the supply voltage must match (3.3V/5V). Feeding 5 V logic into a 3.3 V supply, or the reverse, is not supported.",
    "Two pins are NC in SPI mode (wiki). Leave them unconnected in the SPI wiring used here."],
   [src("Waveshare wiki: 1.32inch OLED Module", "1.32inch_OLED_Module", "parameters (3.3V/5V, SSD1327, 128 x 96 pixels, outline 32.6 mm x 28.3 mm, display 26.86 mm x 20.14 mm) and function-pin table")],
   ("Pulse the OLED reset (wiring check)", RESET_NOBL_SKETCH), "spi_reset_check", SPI_OLED_WIRE,
   (32.6, 28.3, 26.86, 20.14, 0.0, 2.0), "Waveshare 1.32 inch OLED module",
   "Outline 32.6 x 28.3 mm and display 26.86 x 20.14 mm are from the wiki. The header is drawn by eye along one edge.",
   "Outline and display area are exact from the wiki. The nine pins are drawn in the wiki's table order at 2.54 mm pitch, a model choice. The two NC pins are kept so the header count matches the table. The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-5-oled-module", "Waveshare 1.5 inch OLED module (SSD1327, 128 x 128)",
   "A 1.5 inch monochrome OLED, 128 x 128 pixels, with a 4-wire SPI or I2C interface. The SSD1327 controller is on the module.",
   ["SPI", "I2C"],
   [["Controller", "SSD1327 (wiki)"], ["Resolution", "128 x 128 (wiki)"], ["Display size", "1.5 inch (wiki)"],
    ["Dimensions", "44.5 mm x 37 mm (wiki)"], ["Working voltage", "3.3V/5V (wiki)"], ["Support interface", "4-wire SPI / I2C (wiki)"]],
   [vcc(3.3, 5.0, "Power input, 3.3V/5V (wiki)."), GND,
    sig("DIN", "DIN", "Data input (wiki). In I2C mode it is SDA.", ["SPI MOSI"]),
    sig("CLK", "CLK", "Clock input (wiki). In I2C mode it is SCL.", ["SPI SCK"]),
    sig("CS", "CS", "Chip selection (wiki).", ["SPI CS"]),
    sig("DC", "DC", "Data/command selection (wiki).", ["D/C"]),
    sig("RST", "RST", "Reset (wiki).", ["reset"])],
   ["The wiki gives 4-wire SPI or I2C. Choose the bus on the module before you wire it (the wiki's pinout lists both names on the same pins).",
    "The wiki gives the display size only as 1.5 inch; the active-area size in mm is not stated, so the model draws its panel by eye.",
    "The wiki's Working voltage is 3.3V/5V. Keep the logic voltage equal to the supply voltage."],
   [src("Waveshare wiki: 1.5inch OLED Module", "1.5inch_OLED_Module", "parameters (SSD1327, 128 x 128, 1.5 inch display, 44.5 mm x 37 mm, 3.3V/5V, 4-wire SPI / I2C) and pinout VCC GND DIN CLK CS DC RST")],
   ("Pulse the OLED reset (wiring check)", RESET_NOBL_SKETCH), "spi_reset_check", SPI_OLED_WIRE,
   (44.5, 37.0, 34.0, 34.0, 0.0, 2.0), "Waveshare 1.5 inch OLED module",
   "Dimensions 44.5 x 37 mm are from the wiki. The panel box is a placeholder by eye (the wiki gives no active-area size in mm).",
   "Module outline 44.5 x 37 mm is exact from the wiki. The active-area box is a placeholder by eye, not a wiki number. Seven pins are drawn in the wiki's order at 2.54 mm pitch, a model choice. The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-3-oled-module-c", "Waveshare 1.3 inch OLED module (C) (SH1107, 64 x 128)",
   "A 1.3 inch monochrome OLED module with an SH1107 controller, on a 4-wire SPI bus or I2C. The wiki's page title says OLED Module (C), while its heading reads LCD HAT.",
   ["SPI", "I2C"],
   [["Working voltage", "3.3V (wiki)"], ["Communication interface", "SPI/IIC (wiki)"], ["Controller", "SH1107 (wiki)"],
    ["Resolution", "64 x 128 (wiki)"], ["Pixel size", "0.15 x 0.15 mm (wiki)"], ["Dimension", "30 x 39.5 mm (wiki)"]],
   [vcc(3.3, 3.3, "Power input, 3.3V (wiki). Use a 3.3 V supply."), GND,
    sig("DIN", "DIN", "MOSI, data input (wiki). In I2C mode it is SDA.", ["SPI MOSI"]),
    sig("CLK", "CLK", "SCLK, clock input (wiki). In I2C mode it is SCL.", ["SPI SCK"]),
    sig("CS", "CS", "Chip selection, low active (wiki).", ["SPI CS"]),
    sig("DC", "DC", "Data/command: low for command, high for data (wiki).", ["D/C"]),
    sig("RST", "RST", "Reset, low active (wiki).", ["reset"])],
   ["The wiki gives 3.3V as the working voltage. Do not power it from the Uno's 5 V pin, and do not drive its inputs from 5 V logic.",
    "The wiki's page title is OLED Module (C), but its heading says LCD HAT. The part is modelled as a plain module, not as a HAT.",
    "The wiki gives no active-area size in mm, so the panel box in the model is a placeholder by eye."],
   [src("Waveshare wiki: 1.3inch OLED Module (C)", "1.3inch_OLED_Module_(C)", "parameters (working voltage 3.3V, SPI/IIC, SH1107, 64 x 128, pixel 0.15 x 0.15 mm, dimension 30 x 39.5 mm) and pinout VCC GND DIN CLK CS DC RST")],
   ("Pulse the OLED reset (wiring check)", RESET_NOBL_SKETCH), "spi_reset_check",
   [{"pin": "VCC", "to": "arduino-uno-r3:3V3"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"},
    {"pin": "DIN", "to": "arduino-uno-r3:D11"}, {"pin": "CLK", "to": "arduino-uno-r3:D13"},
    {"pin": "CS", "to": "arduino-uno-r3:D10"}, {"pin": "DC", "to": "arduino-uno-r3:D9"},
    {"pin": "RST", "to": "arduino-uno-r3:D8"}],
   (30.0, 39.5, 24.0, 30.0, 0.0, 2.0), "Waveshare 1.3 inch OLED module (C)",
   "Dimension 30 x 39.5 mm is from the wiki. The panel box is a placeholder by eye (no active area in the wiki). The header is drawn along one edge.",
   "The module outline (30 x 39.5 mm) is exact from the wiki. The active-area box is a placeholder by eye. The seven pins are drawn in the wiki's order at 2.54 mm pitch, a model choice. The wiring example uses 3V3 because the wiki gives 3.3 V only. The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-5-oled-module-b", "Waveshare 1.5 inch OLED module (B) (SH1107, 128 x 128)",
   "A 1.5 inch black-and-white OLED, 128 x 128 pixels, with a 4-wire SPI or I2C interface. The SH1107 controller is on the module.",
   ["SPI", "I2C"],
   [["Driver", "SH1107 (wiki)"], ["Support interface", "4-wire SPI / I2C (wiki)"], ["Resolution", "128 x 128 (wiki)"],
    ["Display size", "1.5 inch (wiki)"], ["Outline dimensions", "44.5 x 38.5 mm (wiki)"], ["Operating voltage", "3.3V/5V (wiki)"],
    ["Display colours", "Black and White (wiki)"]],
   [vcc(3.3, 5.0, "Power input, 3.3V/5V (wiki)."), GND,
    sig("DIN", "DIN", "Data input (wiki). In I2C mode it is SDA.", ["SPI MOSI"]),
    sig("CLK", "CLK", "Clock input (wiki). In I2C mode it is SCL.", ["SPI SCK"]),
    sig("CS", "CS", "Chip selection (wiki).", ["SPI CS"]),
    sig("DC", "DC", "Data/command selection (wiki).", ["D/C"]),
    sig("RST", "RST", "Reset (wiki).", ["reset"])],
   ["The wiki's page (B) and page (A) are different controllers (SH1107 here, SSD1327 on the 1.5 inch OLED (A)). Check which one you have before you write a driver.",
    "The wiki gives the display size as 1.5 inch only, with no active-area size in mm, so the panel box in the model is a placeholder.",
    "The wiki gives 3.3V/5V and asks for the supply and logic voltage to be the same."],
   [src("Waveshare wiki: 1.5inch OLED Module (B)", "1.5inch_OLED_Module_(B)", "parameters (SH1107, 4-wire SPI / I2C, 128*128, 1.5inch display, outline 44.5*38.5 mm, 3.3V/5V, black and white) and pinout VCC GND DIN CLK CS DC RST")],
   ("Pulse the OLED reset (wiring check)", RESET_NOBL_SKETCH), "spi_reset_check", SPI_OLED_WIRE,
   (44.5, 38.5, 34.0, 34.0, 0.0, 2.0), "Waveshare 1.5 inch OLED module (B)",
   "Outline 44.5 x 38.5 mm is from the wiki. The panel box is a placeholder by eye. The header is drawn along one edge.",
   "The outline (44.5 x 38.5 mm) is exact from the wiki. The active-area box is a placeholder by eye. The seven pins are drawn in the wiki's order at 2.54 mm pitch, a model choice. The board thickness (1.6 mm) is a typical value. The wiring example uses SPI.")
