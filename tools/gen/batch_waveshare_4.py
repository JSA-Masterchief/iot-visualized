"""Batch: Waveshare LCD modules and a UART-to-Ethernet module (round 15, group waveshare3, part 2).

LCD modules and the 2-CH UART to Ethernet module with their own wiki pages (waveshare.com/wiki/<name>): pin tables from the wiki's pinout
tables (SPI/I2C or the 8-pin Raspberry Pi table), sizes and chip names from the wiki specification lists, and
the 2-CH UART to Ethernet module from its wiki pinout list. No pin numbers are printed on most wiki pinouts, so
the header pads are drawn in the wiki's listed order at a 2.54 mm pitch (a model choice, not a wiki number).
Boards (anything that needs pincaps.json) are not in this batch.

    python tools/gen/batch_waveshare_4.py      (from the repo root; writes components/<id>/)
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


# ---------------------------------------------------------------- LCD modules (8-pin SPI cable)

LCD_WIRE = [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"},
            {"pin": "DIN", "to": "arduino-uno-r3:D11"}, {"pin": "CLK", "to": "arduino-uno-r3:D13"},
            {"pin": "CS", "to": "arduino-uno-r3:D10"}, {"pin": "DC", "to": "arduino-uno-r3:D9"},
            {"pin": "RST", "to": "arduino-uno-r3:D8"}, {"pin": "BL", "to": "arduino-uno-r3:D6"}]

LCD_PIN_NOTE = ("The wiki's Raspberry Pi table lists the 8 cable pins in this order: VCC, GND, DIN (MOSI), CLK (SCLK), "
                "CS (CE0), DC, RST, BL. The wiki gives no pin numbers, so check the connector's own wire colours.")

LCD_SKETCH = ("Pulse the LCD reset and turn on the backlight (wiring check)", None)

LCD_GOTCHA_SUPPLY = "The wiki says the logic voltage must equal the supply voltage, or the module will not work properly."

mk("waveshare-0-96-lcd-module", "Waveshare 0.96 inch LCD module (ST7735S, 160 x 80)",
   "A 0.96 inch IPS colour LCD, 160 x 80 pixels, on an 8-pin SPI cable. The ST7735S controller is on the module.",
   ["SPI"],
   [["Working voltage", "3.3V/5V (wiki)"], ["Communication interface", "SPI (wiki)"], ["Screen type", "IPS (wiki)"],
    ["Driver", "ST7735S (wiki)"], ["Resolution", "160 (V) RGB x 80 (H) (wiki)"], ["Display dimensions", "21.7 (V) x 10.8 (H) mm (wiki)"],
    ["Outline dimensions", "32.5 x 26.00 mm (wiki)"], ["Working current", "26 mA at 5V, 13 mA at 3.3V (wiki)"]],
   spi_pins(bl=True, vtext="3.3V/5V power input (wiki Raspberry Pi table lists VCC on 3.3V)."),
   [LCD_GOTCHA_SUPPLY,
    "The wiki's cable is an 8-pin PH2.0 connector (wiki). Mixing up the order will not damage it, but nothing will show.",
    "The wiki gives 26 mA at 5V and 13 mA at 3.3V for the whole module (wiki)."],
   [src("Waveshare wiki: 0.96inch LCD Module", "0.96inch_LCD_Module", "parameters (3.3V/5V, SPI, IPS, ST7735S, 160 x 80, display 21.7 x 10.8 mm, outline 32.5 x 26.00 mm, 26 mA / 13 mA) and Raspberry Pi 8-pin table VCC GND DIN CLK CS DC RST BL")],
   ("Pulse the LCD reset and light the backlight (wiring check)", RESET_SKETCH), "lcd_reset_check", LCD_WIRE,
   (32.5, 26.0, 21.7, 10.8, 0.0, 3.0), "Waveshare 0.96 inch LCD module",
   "Outline 32.5 x 26.00 mm and display 21.7 x 10.8 mm are from the wiki. The header is drawn by eye along one edge.",
   "Outline and display sizes are exact from the wiki. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch (a model choice). " + LCD_PIN_NOTE + " The board thickness (1.6 mm) is a typical value.")

mk("waveshare-0-85-lcd-module", "Waveshare 0.85 inch LCD module (GC9107, 128 x 128, 3.3 V)",
   "A 0.85 inch IPS colour LCD, 128 x 128 pixels, on an 8-pin SPI cable that runs at 3.3 V only. The GC9107 controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V (wiki); keep supply and logic voltage the same"], ["Communication interface", "SPI (wiki)"],
    ["Screen type", "IPS (wiki)"], ["Controller", "GC9107 (wiki)"], ["Resolution", "128(H) RGB x 128(V) (wiki)"],
    ["Display size", "15.2064 x 15.2064 mm (wiki)"], ["Dimensions", "19.0 x 22.5 mm (wiki)"], ["Connector", "MX1.25 8PIN (wiki)"]],
   [vcc(3.3, 3.3, "3.3V power input only (wiki). Use a 3.3 V supply, not the Uno's 5V pin."), GND,
    sig("DIN", "DIN", "SPI data input (MOSI). 3.3 V logic only.", ["SPI MOSI"]),
    sig("CLK", "CLK", "SPI clock input (SCLK). 3.3 V logic only.", ["SPI SCK"]),
    sig("CS", "CS", "Chip select, low active. 3.3 V logic only.", ["SPI CS"]),
    sig("DC", "DC", "Data/command select. 3.3 V logic only.", ["D/C"]),
    sig("RST", "RST", "Reset, low active. 3.3 V logic only.", ["reset"]),
    sig("BL", "BL", "Backlight input. 3.3 V logic only.")],
   ["The wiki lists this module as 3.3 V only. A 5 V Uno pin on DIN, CLK, CS, DC, RST or BL would overdrive it, so only VCC and GND are wired in the example.",
    "Give the data lines a 3.3 V source (an ESP32 or RP2040 board, or a level shifter) before you drive the screen.",
    "The wiki's cable is MX1.25 8PIN (wiki). Check the connector before soldering a header."],
   [src("Waveshare wiki: 0.85inch LCD Module", "0.85inch_LCD_Module", "parameters (3.3V only, SPI, IPS, GC9107, 128 x 128, display 15.2064 x 15.2064 mm, dimensions 19.0 x 22.5 mm) and the 8-pin table VCC GND DIN CLK CS DC RST BL")],
   ("Show only the wiring check (3.3 V board)", RESET_SKETCH), "lcd_reset_check",
   [{"pin": "VCC", "to": "arduino-uno-r3:3V3"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"}],
   (19.0, 22.5, 15.2, 15.2, 0.0, 2.5), "Waveshare 0.85 inch LCD module",
   "Dimensions 19.0 x 22.5 mm and display 15.2064 mm are from the wiki. The header is drawn by eye along one edge.",
   "Outline and display are exact from the wiki. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch, a model choice. " + LCD_PIN_NOTE + " The example wires only VCC and GND, because the module is 3.3 V only. The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-14-lcd-module", "Waveshare 1.14 inch LCD module (ST7789, 135 x 240)",
   "A 1.14 inch IPS colour LCD, 135 x 240 pixels, on an 8-pin SPI cable. The ST7789 controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V/5V (wiki)"], ["Interface", "SPI (wiki)"], ["LCD type", "IPS (wiki)"], ["Controller", "ST7789 (wiki)"],
    ["Resolution", "135 (H) RGB x 240 (V) (wiki)"], ["Display area", "14.864 (H) x 24.912 (V) mm (wiki)"], ["Dimension", "35 (H) x 32 (V) mm (wiki)"],
    ["Pixel size", "0.1101 (H) x 0.1035 (V) mm (wiki)"]],
   spi_pins(bl=True, vtext="3.3V/5V power input. The wiki's Raspberry Pi table wires VCC to 5V."),
   [LCD_GOTCHA_SUPPLY,
    "The wiki's Raspberry Pi table wires VCC to 5V for this module, while its specification lists 3.3V/5V. Check the supply on your board before wiring.",
    "The wiki's connector is an 8-pin PH2.0 cable (wiki)."],
   [src("Waveshare wiki: 1.14inch LCD Module", "1.14inch_LCD_Module", "specification (3.3V/5V, SPI, IPS, ST7789, 135 x 240, display 14.864 x 24.912 mm, dimension 35 x 32 mm, pixel 0.1101 x 0.1035 mm) and 8-pin Raspberry Pi table")],
   ("Pulse the LCD reset and light the backlight (wiring check)", RESET_SKETCH), "lcd_reset_check", LCD_WIRE,
   (35.0, 32.0, 14.9, 24.9, 0.0, 3.0), "Waveshare 1.14 inch LCD module",
   "Dimension 35 x 32 mm and display 14.864 x 24.912 mm are from the wiki. The header is drawn by eye along one edge.",
   "Outline and display are exact from the wiki. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch, a model choice. " + LCD_PIN_NOTE + " The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-28-lcd-module", "Waveshare 1.28 inch round LCD module (GC9A01, 240 x 240)",
   "A 1.28 inch round IPS colour LCD, 240 x 240 pixels, on an 8-pin SPI cable. The GC9A01 controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V/5V (wiki)"], ["Interface", "SPI (wiki)"], ["LCD type", "IPS (wiki)"], ["Controller", "GC9A01 (wiki)"],
    ["Resolution", "240 (H) RGB x 240 (V) (wiki)"], ["Display size", "diameter 32.4 mm (wiki)"], ["Dimension", "40.4 x 37.5 mm, diameter 37.5 mm (wiki)"],
    ["Pixel size", "0.135 x 0.135 mm (wiki)"]],
   spi_pins(bl=True, vtext="3.3V/5V power input (wiki pinout table)."),
   [LCD_GOTCHA_SUPPLY,
    "The panel is round: the 240 x 240 pixels are in a square buffer, and the corners are not visible. Draw inside the circle.",
    "The wiki's connector is an 8-pin PH2.0 cable (wiki)."],
   [src("Waveshare wiki: 1.28inch LCD Module", "1.28inch_LCD_Module", "specification (3.3V/5V, SPI, IPS, GC9A01, 240 x 240, display diameter 32.4 mm, dimension 40.4 x 37.5 mm, diameter 37.5 mm, pixel 0.135 mm) and 8-pin table")],
   ("Pulse the LCD reset and light the backlight (wiring check)", RESET_SKETCH), "lcd_reset_check", LCD_WIRE,
   (40.4, 37.5, 32.4, 32.4, 0.0, 2.0), "Waveshare 1.28 inch round LCD module",
   "Dimensions 40.4 x 37.5 mm and the 32.4 mm display diameter are from the wiki. The round panel is drawn as a square box by eye, and the header is placed by eye.",
   "Board outline 40.4 x 37.5 mm is the wiki's dimension. The panel is a square box, not a circle: the wiki gives a diameter, and the model does not copy the round shape. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch, a model choice. " + LCD_PIN_NOTE + " The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-47-lcd-module", "Waveshare 1.47 inch LCD module (ST7789V3, 172 x 320)",
   "A 1.47 inch tall IPS colour LCD, 172 x 320 pixels, on an 8-pin SPI cable. The ST7789V3 controller is on the module.",
   ["SPI"],
   [["Working voltage", "3.3V/5V (wiki)"], ["Communication interface", "SPI (wiki)"], ["Screen type", "IPS (wiki)"],
    ["Control chip", "ST7789V3 (wiki)"], ["Resolution", "172 (H) RGB x 320 (V) (wiki)"], ["Display size", "17.39 x 32.35 mm (wiki)"],
    ["Pixel pitch", "0.0337 (H) x 0.1011 (V) mm (wiki)"], ["Product size", "22.0 x 38.5 mm (wiki)"]],
   spi_pins(bl=True, vtext="3.3V/5V power input (wiki pinout table)."),
   [LCD_GOTCHA_SUPPLY,
    "The 172-column panel is narrower than the 240-column ST7789 buffer: the driver code needs the column offset the wiki's controller notes describe.",
    "The wiki's connector is an 8-pin cable (wiki)."],
   [src("Waveshare wiki: 1.47inch LCD Module", "1.47inch_LCD_Module", "parameters (3.3V/5V, SPI, IPS, ST7789V3, 172 x 320, display 17.39 x 32.35 mm, product 22.0 x 38.5 mm, pixel pitch 0.0337 x 0.1011 mm) and 8-pin table")],
   ("Pulse the LCD reset and light the backlight (wiring check)", RESET_SKETCH), "lcd_reset_check", LCD_WIRE,
   (22.0, 38.5, 17.4, 32.4, 0.0, 3.0), "Waveshare 1.47 inch LCD module",
   "Product size 22.0 x 38.5 mm and display 17.39 x 32.35 mm are from the wiki. The header is drawn by eye along one edge.",
   "Product size and display area are exact from the wiki. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch, a model choice. " + LCD_PIN_NOTE + " The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-69-lcd-module", "Waveshare 1.69 inch LCD module (ST7789V2, 240 x 280)",
   "A 1.69 inch IPS colour LCD, 240 x 280 pixels, on an 8-pin SPI cable. The ST7789V2 controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V/5V (wiki)"], ["Communication interface", "SPI (wiki)"], ["Display panel", "IPS (wiki)"],
    ["Control chip", "ST7789V2 (wiki)"], ["Resolution", "240 (H) RGB x 280 (V) (wiki)"], ["Display size", "27.972 mm x 32.634 mm (wiki)"],
    ["Pixel pitch", "0.11655 mm x 0.11655 mm (wiki)"], ["Dimensions", "31.5 mm x 39.0 mm (wiki)"]],
   spi_pins(bl=True, vtext="3.3V/5V power input (wiki pinout table)."),
   [LCD_GOTCHA_SUPPLY,
    "The wiki says some corners of the 240 x 280 image may not show, because of the module's rounded corners. Keep text away from the edges.",
    "The wiki's connector is a GH1.25 8-pin cable (wiki). It is a different connector from the PH2.0 used on many 0.96 to 1.14 inch modules."],
   [src("Waveshare wiki: 1.69inch LCD Module", "1.69inch_LCD_Module", "specification (3.3V/5V, SPI, IPS, ST7789V2, 240 x 280, display 27.972 x 32.634 mm, pixel 0.11655 mm, dimensions 31.5 x 39.0 mm) and Raspberry Pi 8-pin table")],
   ("Pulse the LCD reset and light the backlight (wiring check)", RESET_SKETCH), "lcd_reset_check", LCD_WIRE,
   (31.5, 39.0, 28.0, 32.6, 0.0, 3.0), "Waveshare 1.69 inch LCD module",
   "Dimensions 31.5 x 39.0 mm and display 27.972 x 32.634 mm are from the wiki. The header is drawn by eye along one edge.",
   "Outline and display area are exact from the wiki. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch, a model choice. " + LCD_PIN_NOTE + " The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-8-lcd-module", "Waveshare 1.8 inch LCD module (ST7735S, 128 x 160)",
   "A 1.8 inch TFT colour LCD, 128 x 160 pixels, on an 8-pin SPI cable. The ST7735S controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V/5V (wiki)"], ["Interface", "SPI (wiki)"], ["LCD type", "TFT (wiki)"], ["Driver", "ST7735S (wiki)"],
    ["Resolution", "128 * 160 pixels (wiki)"], ["Display size", "35.04 (W) x 28.03 (H) mm (wiki)"], ["Pixel size", "0.219 x 0.219 mm (wiki)"],
    ["Dimension", "56.5 x 34 mm (wiki)"]],
   spi_pins(bl=True, vtext="3.3V/5V power input (wiki). The logic level equals the supply voltage."),
   [LCD_GOTCHA_SUPPLY,
    "The wiki says the logic level follows the supply: on 5 V power the logic is 5 V, on 3.3 V power the logic is 3.3 V (wiki). Use the same rail for both.",
    "The wiki's connector is an 8-pin PH2.0 cable (wiki)."],
   [src("Waveshare wiki: 1.8inch LCD Module", "1.8inch_LCD_Module", "specification (3.3V/5V, SPI, TFT, ST7735S, 128 * 160, display 35.04 x 28.03 mm, pixel 0.219 mm, dimension 56.5 x 34 mm) and 8-pin table")],
   ("Pulse the LCD reset and light the backlight (wiring check)", RESET_SKETCH), "lcd_reset_check", LCD_WIRE,
   (56.5, 34.0, 35.0, 28.0, 0.0, 3.0), "Waveshare 1.8 inch LCD module",
   "Dimension 56.5 x 34 mm and display 35.04 x 28.03 mm are from the wiki. The header is drawn by eye along one edge.",
   "Outline and display area are exact from the wiki. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch, a model choice. " + LCD_PIN_NOTE + " The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-9-lcd-module", "Waveshare 1.9 inch LCD module (ST7789V2, 170 x 320)",
   "A 1.9 inch tall IPS colour LCD, 170 x 320 pixels, on an 8-pin SPI cable. The ST7789V2 controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V / 5V (wiki)"], ["Communication interface", "SPI (wiki)"], ["Driver", "ST7789V2 (wiki)"],
    ["Resolution", "170 (H) RGB x 320 (V) (wiki)"], ["Display dimensions", "22.70 x 42.72 mm (wiki)"], ["Module dimensions", "27.3 x 51.2 mm (wiki)"],
    ["Connector", "MX1.25 8PIN (wiki)"]],
   spi_pins(bl=True, vtext="3.3V/5V power input (wiki pinout table)."),
   [LCD_GOTCHA_SUPPLY,
    "The wiki's note asks for the supply and logic voltage to match: a 5 V supply with 3.3 V logic will not work correctly.",
    "The wiki's connector is an MX1.25 8-pin cable, not the PH2.0 of the 0.96 and 1.8 inch modules (wiki)."],
   [src("Waveshare wiki: 1.9inch LCD Module", "1.9inch_LCD_Module", "specification (3.3V/5V, SPI, ST7789V2, 170 x 320, display 22.70 x 42.72 mm, module 27.3 x 51.2 mm) and 8-pin table")],
   ("Pulse the LCD reset and light the backlight (wiring check)", RESET_SKETCH), "lcd_reset_check", LCD_WIRE,
   (27.3, 51.2, 22.7, 42.7, 0.0, 3.0), "Waveshare 1.9 inch LCD module",
   "Module 27.3 x 51.2 mm and display 22.70 x 42.72 mm are from the wiki. The header is drawn by eye along one edge.",
   "Module and display sizes are exact from the wiki. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch, a model choice. " + LCD_PIN_NOTE + " The board thickness (1.6 mm) is a typical value.")

mk("waveshare-2-4-lcd-module", "Waveshare 2.4 inch TFT LCD module (ILI9341, 240 x 320)",
   "A 2.4 inch TFT colour LCD, 240 x 320 pixels, on an 8-pin SPI cable. The ILI9341 controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V/5V (wiki)"], ["Interface", "SPI (wiki)"], ["LCD type", "TFT (wiki)"], ["Controller", "ILI9341 (the wiki spells it IL9341)"],
    ["Resolution", "240 (V) x 320 (H) RGB (wiki)"], ["Display size", "36.72 (H) x 48.96 (V) mm (wiki)"], ["Pixel size", "0.153 x 0.153 mm (wiki)"],
    ["Dimension", "70.5 x 43.3 mm (wiki)"]],
   spi_pins(bl=True, vtext="3.3V/5V power input (wiki pinout table)."),
   [LCD_GOTCHA_SUPPLY,
    "The wiki's specification spells the controller 'IL9341'. The chip is the ILI9341; the wiki's own text uses both spellings.",
    "The wiki's connector is an 8-pin PH2.0 cable (wiki). It is the largest of the 8-pin modules here, so check the mounting space."],
   [src("Waveshare wiki: 2.4inch LCD Module", "2.4inch_LCD_Module", "specification (3.3V/5V, SPI, TFT, controller, 240 x 320, display 36.72 x 48.96 mm, pixel 0.153 mm, dimension 70.5 x 43.3 mm) and 8-pin table")],
   ("Pulse the LCD reset and light the backlight (wiring check)", RESET_SKETCH), "lcd_reset_check", LCD_WIRE,
   (70.5, 43.3, 36.7, 49.0, 0.0, 3.0), "Waveshare 2.4 inch LCD module",
   "Dimension 70.5 x 43.3 mm and display 36.72 x 48.96 mm are from the wiki. The header is drawn by eye along one edge.",
   "Module and display sizes are exact from the wiki. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch, a model choice. " + LCD_PIN_NOTE + " The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-54-lcd-module", "Waveshare 1.54 inch LCD module (ST7789, 240 x 240)",
   "A 1.54 inch square IPS colour LCD, 240 x 240 pixels, on an 8-pin SPI cable. The ST7789 controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V/5V (wiki)"], ["Communication interface", "SPI (wiki)"], ["LCD type", "IPS (wiki)"], ["Controller chip", "ST7789 (wiki)"],
    ["Resolution", "240 (H) RGB x 240 (V) (wiki)"], ["Display size", "27.72 x 27.72 mm (wiki)"], ["Pixel size", "0.1155 x 0.1155 mm (wiki)"],
    ["Dimensions", "50 x 35 mm (wiki)"]],
   spi_pins(bl=True, vtext="3.3V/5V power input. The wiki's Raspberry Pi table wires VCC to 5V."),
   [LCD_GOTCHA_SUPPLY,
    "The wiki's Raspberry Pi table wires VCC to 5V for this module, while its specification lists 3.3V/5V. Check the supply on your board before wiring.",
    "The wiki's connector is an 8-pin PH2.0 cable (wiki)."],
   [src("Waveshare wiki: 1.54inch LCD Module", "1.54inch_LCD_Module", "specification (3.3V/5V, SPI, IPS, ST7789, 240 x 240, display 27.72 x 27.72 mm, pixel 0.1155 mm, dimensions 50 x 35 mm) and 8-pin Raspberry Pi table (VCC 5V)")],
   ("Pulse the LCD reset and light the backlight (wiring check)", RESET_SKETCH), "lcd_reset_check", LCD_WIRE,
   (50.0, 35.0, 27.7, 27.7, 0.0, 3.0), "Waveshare 1.54 inch LCD module",
   "Dimensions 50 x 35 mm and display 27.72 x 27.72 mm are from the wiki. The header is drawn by eye along one edge.",
   "Module and display sizes are exact from the wiki. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch, a model choice. " + LCD_PIN_NOTE + " The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-5-lcd-module", "Waveshare 1.5 inch LCD module (NV3030B, 240 x 280)",
   "A 1.5 inch IPS colour LCD, 240 x 280 pixels, on an 8-pin SPI cable. The NV3030B controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3V/5V (wiki)"], ["Communication interface", "SPI (wiki)"], ["Screen type", "IPS (wiki)"],
    ["Controller", "NV3030B (wiki)"], ["Resolution", "240(H) RGB x 280(V) (wiki)"], ["Display size", "24.768 x 28.896 mm (wiki)"],
    ["Dimensions", "28.5 x 35 mm (wiki)"]],
   spi_pins(bl=True, vlo=3.0, vhi=5.0, vtext="3V/5V power input (wiki specification)."),
   [LCD_GOTCHA_SUPPLY,
    "The NV3030B is a different controller from the ST7789 on the 1.54 and 1.69 inch modules, so a driver written for one will not run on the other without changes.",
    "The wiki's connector is a GH1.25 8-pin cable (wiki)."],
   [src("Waveshare wiki: 1.5inch LCD Module", "1.5inch_LCD_Module", "specification (3V/5V, SPI, IPS, NV3030B, 240 x 280, display 24.768 x 28.896 mm, dimensions 28.5 x 35 mm) and 8-pin table")],
   ("Pulse the LCD reset and light the backlight (wiring check)", RESET_SKETCH), "lcd_reset_check", LCD_WIRE,
   (28.5, 35.0, 24.8, 28.9, 0.0, 3.0), "Waveshare 1.5 inch LCD module",
   "Dimensions 28.5 x 35 mm and display 24.768 x 28.896 mm are from the wiki. The header is drawn by eye along one edge.",
   "Module and display sizes are exact from the wiki. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch, a model choice. " + LCD_PIN_NOTE + " The board thickness (1.6 mm) is a typical value.")


UART_ETH_SKETCH = """
// Echo bytes that arrive on the 2-CH UART to Ethernet module's UART1 to the USB serial monitor.
// Uses SoftwareSerial on D2 (RX, from the module's TXD1) and D3 (TX, to the module's RXD1), because the
// Uno's hardware UART pins D0 and D1 are the USB link. SoftwareSerial ships with the core: no library install.
// 9600 baud is an example. Set the module's UART1 baud rate to the same value with its host software.
#include <SoftwareSerial.h>

SoftwareSerial module(2, 3);   // RX = D2, TX = D3

void setup() {
  Serial.begin(9600);
  module.begin(9600);
}

void loop() {
  while (module.available() > 0) {
    Serial.write(module.read());
  }
}
"""


mk("waveshare-2ch-uart-to-eth", "Waveshare 2-CH UART to Ethernet module (CH9121)",
   "A 53 x 22 mm module that turns two UART serial ports into 10/100M Ethernet, using a CH9121 chip and an RJ45 jack.",
   ["UART", "Ethernet"],
   [["Operating voltage", "3.3V/5V (wiki)"], ["Communication interface", "10/100M Ethernet RJ45 (wiki)"],
    ["Dimensions", "53.00 x 22.00 mm (wiki)"], ["Operating temperature", "-40 C to 85 C (wiki)"],
    ["Chip", "CH9121 (wiki)"], ["UARTs", "two, UART1 and UART2 (wiki pinout)"]],
   [pin("5V", "5V/3V3", "power", "Power in: use either the 5V or the 3V3 pin of the host (wiki: any 5V/3.3V pin).", ["5V or 3V3"], accepts=[3.3, 5.0]),
    pin("GND", "GND", "gnd", "Ground (wiki)."),
    pin("RST1", "RST1", "sig_in", "External reset input, low active (wiki)."),
    pin("RESET", "RESET", "ctl", "Restore to factory settings; detected at power-on, low active (wiki)."),
    pin("TXD1", "TXD1", "uart", "UART 1 data output, asynchronous, enabled by default (wiki). Wire it to the host's RX.", ["UART1 TX out"]),
    pin("TXD2", "TXD2", "uart", "UART 2 data output, disabled by default (wiki)."),
    pin("RXD1", "RXD1", "uart", "UART 1 data input, enabled by default (wiki). Wire it to the host's TX.", ["UART1 RX in"]),
    pin("RXD2", "RXD2", "uart", "UART 2 data input, disabled by default (wiki)."),
    pin("CFG0", "CFG0", "ctl", "UART config mode: low to enter configuration, high to exit (wiki)."),
    pin("RUN", "RUN", "sig_out", "Operating status indicating pin (wiki)."),
    pin("DIR1", "DIR1", "ctl", "UART 1 RS485 RX/TX switch, to an external RS485 controller (wiki)."),
    pin("DIR2", "DIR2", "ctl", "UART 2 RS485 RX/TX switch, to an external RS485 controller (wiki).")],
   ["Serial wiring crosses: the module's TXD1 goes to the board's receive pin (D2 here, a SoftwareSerial RX) and RXD1 to its transmit pin (D3). D0 and D1 are the USB serial pins, so they are not used.",
    "The wiki lists 5V/3V3 as the power pin: the module takes either rail, so do not feed it from the Uno's 5V and a different supply at once.",
    "The module's network settings come from host software or UART commands (wiki). A factory reset comes from the RESET pin at power-on."],
   [src("Waveshare wiki: 2-CH UART to ETH", "2-CH_UART_TO_ETH", "features (10/100M RJ45, UART config), operating voltage 3.3V/5V, dimensions 53.00 x 22.00 mm, operating temperature -40 C to 85 C, pinout list (5V/3V3, GND, RST1, RESET, TXD1, TXD2, RXD1, RXD2, CFG0, RUN, DIR1, DIR2)")],
   ("Echo bytes from the module's UART1 to the USB monitor", UART_ETH_SKETCH), "uart_eth_read",
   [{"pin": "5V", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"},
    {"pin": "TXD1", "to": "arduino-uno-r3:D2"}, {"pin": "RXD1", "to": "arduino-uno-r3:D3"}],
   (53.0, 22.0, 45.0, 14.0, 0.0, 2.0), "Waveshare 2-CH UART to Ethernet module",
   "Dimensions 53.00 x 22.00 mm are from the wiki. The 12-pin header is drawn by eye along one edge, in the wiki's pinout order.",
   "Board outline 53.00 x 22.00 mm is exact from the wiki. The 12 pins are drawn in the wiki's listed order at 2.54 mm pitch, a model choice (the wiki prints no pin numbers). The RJ45 jack and the CH9121 chip are simplified boxes placed by eye. The board thickness (1.6 mm) is a typical value.")

mk("waveshare-1-3-lcd-module", "Waveshare 1.3 inch LCD module (ST7789, 240 x 240)",
   "A 1.3 inch square IPS colour LCD, 240 x 240 pixels, on an 8-pin SPI cable. The ST7789 controller is on the module.",
   ["SPI"],
   [["Operating voltage", "3.3V/5V (wiki)"], ["Interface", "SPI (wiki)"], ["LCD type", "IPS (wiki)"], ["Controller", "ST7789 (wiki)"],
    ["Resolution", "240(H) RGB x 240(V) (wiki)"], ["Pixel size", "0.0975 x 0.0975 mm (wiki)"], ["Dimension", "45 x 31 mm (wiki)"]],
   spi_pins(bl=True, vtext="3.3V/5V power input (wiki pinout table)."),
   [LCD_GOTCHA_SUPPLY,
    "The wiki gives 45 x 31 mm as the dimension but no active-area size in mm: the panel box in the model is a placeholder.",
    "The wiki's connector is an 8-pin PH2.0 cable (wiki)."],
   [src("Waveshare wiki: 1.3inch LCD Module", "1.3inch_LCD_Module", "parameters (3.3V/5V, SPI, IPS, ST7789, 240(H) RGB x 240(V), pixel 0.0975 mm, dimension 45 x 31 mm) and 8-pin Raspberry Pi table")],
   ("Pulse the LCD reset and light the backlight (wiring check)", RESET_SKETCH), "lcd_reset_check", LCD_WIRE,
   (45.0, 31.0, 28.0, 28.0, 0.0, 3.0), "Waveshare 1.3 inch LCD module",
   "Dimension 45 x 31 mm is from the wiki. The panel box is a placeholder by eye, and the header is drawn along one edge.",
   "The outline (45 x 31 mm) is exact from the wiki. The active-area box is a placeholder by eye. The eight pins are drawn in the wiki's cable order at 2.54 mm pitch, a model choice. " + LCD_PIN_NOTE + " The board thickness (1.6 mm) is a typical value.")
