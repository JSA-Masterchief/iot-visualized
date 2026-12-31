"""Shared helpers for batch_waveshare_5..8.py (round 15, waveshare3 second run). Not a batch file."""
from common import S, pin, part, emit

WIKI = "https://www.waveshare.com/wiki/"
BT = 1.6
PCB = "(0.03, 0.14, 0.42)"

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


def src(label, page, used):
    return S(label, WIKI + page, used)


def build_text(title, geom_note, w, h, pins, dw, dh, dx, dy):
    n = len(pins)
    x0 = -(n - 1) * 1.27
    y0 = -h / 2 + 2.5
    return GEOM.format(title=title, geom_note=geom_note, bt=BT, w=w, h=h, pcb=PCB, pins=repr(pins),
                       x0=round(x0, 2), y0=round(y0, 2), labels=repr({p: p for p in pins}),
                       dw=dw, dh=dh, dx=dx, dy=dy).lstrip()


def mk(cid, name, category, summary, interfaces, specs, pins, gotchas, sources, sketch, sketch_name, wiring,
       geom, title, geom_note, notes, parts_text="The display panel (glass, drawn as a box placed by eye).", fqbn="arduino:avr:uno"):
    w, h, dw, dh, dx, dy = geom
    build = build_text(title, geom_note, w, h, [p["id"] for p in pins], dw, dh, dx, dy)
    data = dict(name=name, category=category, summary=summary, interfaces=interfaces, specs=specs, pins=pins,
                parts=[part("display", "Display panel", parts_text)], gotchas=gotchas, model_notes=notes,
                sources=sources, code=dict(title=sketch[0], fqbn=fqbn, libraries=[]), wiring=wiring)
    emit(cid, build, data, sketch_name, sketch[1])


# ---------------------------------------------------------------- e-Paper modules (8-pin SPI cable, wiki "Manual" pages)

EPD_SKETCH = """
// Wiring check for a Waveshare e-Paper module: pulse RST low then high and print the BUSY level.
// Library-free: it does not draw anything. Use Waveshare's demo code (E-Paper_code) to show an image.
// Wiring is the wiki's Arduino UNO table: DIN D11, CLK D13, CS D10, DC D9, RST D8, BUSY D7{pwr_comment}.
const int PIN_CS = 10;
const int PIN_DC = 9;
const int PIN_RST = 8;
const int PIN_BUSY = 7;
{pwr_decl}
void setup() {{
  Serial.begin(9600);
  pinMode(PIN_CS, OUTPUT);
  pinMode(PIN_DC, OUTPUT);
  pinMode(PIN_RST, OUTPUT);
  pinMode(PIN_BUSY, INPUT);
{pwr_setup}  digitalWrite(PIN_CS, HIGH);
  digitalWrite(PIN_DC, HIGH);
  digitalWrite(PIN_RST, HIGH);
  delay(50);
  digitalWrite(PIN_RST, LOW);
  delay(10);
  digitalWrite(PIN_RST, HIGH);
  delay(200);
  Serial.println("Reset pulse sent.");
}}

void loop() {{
  Serial.print("BUSY pin reads ");
  Serial.println(digitalRead(PIN_BUSY));
  delay(1000);
}}
"""


def _num(s):
    import re
    return [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]


def epaper(cid, size, variant, page, pairs, pwr=False, board=None, disp=None, kind="module"):
    """One e-Paper module. pairs = the wiki 'Parameters' table as [key, value]; board/disp override the parsed sizes."""
    d = {k.lower(): v for k, v in pairs}
    if board is None:
        key = [k for k in d if "driver board" in k or "driver)" in k][0]
        board = _num(d[key])[:2]
    if disp is None:
        key = [k for k in d if k.startswith("display dim") or k.startswith("display size") or k.startswith("dimensions (display")][0]
        disp = _num(d[key])[:2]
    volt = [v for k, v in d.items() if "voltage" in k or k == "operating dimensions"][0]
    bw, bh = board
    if disp[0] <= bw - 1.0 and disp[1] <= bh - 6.0:
        dw, dh, dy, fit = disp[0], disp[1], 1.5, "placed on the board"
    else:
        dw, dh, dy, fit = disp[0], disp[1], round(bh / 2 + disp[1] / 2 + 2.0, 2), "placed beside the board (2 mm gap, standing in for the flexible cable) because the panel is larger than the driver board"
    pins = ["VCC", "GND", "DIN", "CLK", "CS", "DC", "RST", "BUSY"] + (["PWR"] if pwr else [])
    n = len(pins)
    col = d.get("display color", d.get("display colour", ""))
    res = d["resolution"]
    nm = f"Waveshare {size} inch e-Paper {kind}" + (f" ({variant})" if variant else "")
    P = [pin("VCC", "VCC", "power", "Power input. The wiki lists 3.3V/5V for the module and its Raspberry Pi table wires it to 3.3V; its Arduino table wires it to 5V. Supply note on the wiki: " + volt + ".", ["3.3 V / 5 V input"], accepts=[3.3, 5.0]),
         pin("GND", "GND", "gnd", "Ground."),
         pin("DIN", "DIN", "sig_in", "SPI data in (MOSI). The wiki's table names it DIN.", ["SPI MOSI"]),
         pin("CLK", "CLK", "sig_in", "SPI clock in (SCLK). The wiki's table names it CLK.", ["SPI SCK"]),
         pin("CS", "CS", "sig_in", "Chip select, low active (wiki: slave chip select, active at low level).", ["SPI CS"]),
         pin("DC", "DC", "sig_in", "Data/command select: low writes a command, high writes data (wiki).", ["D/C"]),
         pin("RST", "RST", "sig_in", "Reset (wiki table: RST).", ["reset"]),
         pin("BUSY", "BUSY", "sig_out", "Busy status output of the panel (wiki table: BUSY). The wiki demo waits on it while the panel refreshes.", ["busy"], drives_v="vcc")]
    if pwr:
        P.append(pin("PWR", "PWR", "sig_in", "Power control input listed as PWR in the wiki's pin table (Raspberry Pi GPIO18, Arduino UNO D6). The wiki FAQ says this driver board has a power-off switch in its drive circuit.", ["power switch"]))
    wire = [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"},
            {"pin": "DIN", "to": "arduino-uno-r3:D11"}, {"pin": "CLK", "to": "arduino-uno-r3:D13"},
            {"pin": "CS", "to": "arduino-uno-r3:D10"}, {"pin": "DC", "to": "arduino-uno-r3:D9"},
            {"pin": "RST", "to": "arduino-uno-r3:D8"}, {"pin": "BUSY", "to": "arduino-uno-r3:D7"}]
    if pwr:
        wire.append({"pin": "PWR", "to": "arduino-uno-r3:D6"})
    sk = EPD_SKETCH.format(
        pwr_comment=", PWR D6" if pwr else "",
        pwr_decl="const int PIN_PWR = 6;\n" if pwr else "",
        pwr_setup="  pinMode(PIN_PWR, OUTPUT);\n  digitalWrite(PIN_PWR, HIGH);\n" if pwr else "")
    gotchas = [
        "The wiki says to put the screen to sleep, or power it off, when it is not refreshing: left powered in its high-voltage state for a long time the panel can be damaged beyond repair.",
        "The wiki recommends refreshing no faster than every 180 s, and at least once every 24 hours. Clear the screen before long storage.",
        "The FPC cable is fragile (wiki): do not bend it along the vertical direction of the screen, bend it repeatedly, or fold it toward the front.",
        "Supply and signals: the wiki's voltage line for this module reads \"" + volt + "\". The example wires 5 V and the Uno's 5 V signals, as the wiki's Arduino UNO table does.",
        "The pin order VCC GND DIN CLK CS DC RST BUSY" + (" PWR" if pwr else "") + " is the wiki's table order, not a printed connector numbering: check the cable's wire colours before plugging in.",
    ]
    specs = [[k, v + " (wiki)"] for k, v in pairs]
    summ = f"A {size} inch {col.lower()} e-Paper display, {res} pixels, on a driver board with an 8-pin SPI cable" + (" plus a PWR pin" if pwr else "") + ". The panel keeps its image with no power."
    srcs = [src(f"Waveshare wiki: {size}inch e-Paper {kind} ({variant}) manual" if variant else f"Waveshare wiki: {size}inch e-Paper {kind} manual", page,
                f"Parameters table ({size} inch, driver board and display sizes, voltage, SPI, resolution, colours, refresh) and the Raspberry Pi / Arduino UNO pin tables VCC GND DIN CLK CS DC RST BUSY" + (" PWR" if pwr else ""))]
    notes = (f"Driver board {bw} x {bh} mm is the wiki's driver board size. The display box is the wiki's display size ({disp[0]} x {disp[1]} mm), "
             f"{fit}. "
             f"The {n} cable pins are drawn in the wiki's table order at 2.54 mm pitch along one edge (a model choice: the real connector is an {n}-pin cable). "
             "The board thickness (1.6 mm) is a typical value.")
    mk(cid, nm, "display", summ, ["SPI"], specs, P, gotchas, srcs,
       ("Pulse the e-Paper reset and read BUSY (wiring check)", sk), "epd_busy_check", wire,
       (bw, bh, round(dw, 2), round(dh, 2), 0.0, dy), nm,
       f"Driver board {bw} x {bh} mm and display {disp[0]} x {disp[1]} mm are from the wiki. The header is drawn by eye along one edge.", notes)


# ---------------------------------------------------------------- small sensor modules (wiki pin table)

GEOM2 = '''
"""{title}. Units: mm. Z up, board bottom at z=0, header on the -Y edge.
Board size from the wiki; the sensor body is a box placed by eye; the chip is not modelled."""
import kit, fam
kit.start()
P = kit.palette()
BT = {bt}
fam.board({w}, {h}, BT, {pcb}, holes=[], hole_r=1.0)
fam.header_row({pins}, {x0}, {y0}, BT, direction="x", label_side=1, label_text={labels})
kit.box("sensor", {sw}, {sh}, 1.5, 0.0, {sy}, BT, kit.mat("sensor_body", (0.05, 0.05, 0.06), 0, .4), 0.1)
kit.part_anchor("sensor", 0.0, {sy}, BT + 2.0)
kit.export()
'''

SK_AD = """
// Read the analog and digital outputs of the module and print them.
// Library-free. Wiring: AOUT to A0{dline}.
const int PIN_AOUT = A0;
{ddecl}
void setup() {{
  Serial.begin(9600);
{dsetup}}}

void loop() {{
  Serial.print("AOUT = ");
  Serial.print(analogRead(PIN_AOUT));
{dprint}  delay(500);
}}
"""

SK_DOUT = """
// Print the digital output (DOUT) of the module. Library-free. Wiring: DOUT to D2.
const int PIN_DOUT = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_DOUT, INPUT);
}

void loop() {
  Serial.print("DOUT = ");
  Serial.println(digitalRead(PIN_DOUT));
  delay(300);
}
"""

SK_AOUT = """
// Print the analog output (AOUT) of the module. Library-free. Wiring: AOUT to A0.
void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.print("AOUT = ");
  Serial.println(analogRead(A0));
  delay(300);
}
"""

SK_SCAN = """
// Scan the I2C bus and print the address of the module. Library-free: uses the Wire library of the Arduino core.
#include <Wire.h>

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Device at 0x");
      Serial.println(addr, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("No device found. Check VCC, GND, SDA and SCL.");
  delay(3000);
}
"""


def sensor_module(cid, name, summary, interfaces, specs, pins, gotchas, page, used, size, sketch, sketch_name, wiring, notes, category="sensor", fqbn="arduino:avr:uno"):
    w, h = size
    pids = [p["id"] for p in pins]
    n = len(pids)
    x0 = round(-(n - 1) * 1.27, 2)
    y0 = round(-h / 2 + 2.5, 2)
    sw, sh = min(8.0, w - 4.0), min(6.0, h - 7.0)
    sy = round(2.0, 2)
    build = GEOM2.format(title=name, bt=BT, w=w, h=h, pcb=PCB, pins=repr(pids), x0=x0, y0=y0, labels=repr({p: p for p in pids}), sw=sw, sh=sh, sy=sy).lstrip()
    data = dict(name=name, category=category, summary=summary, interfaces=interfaces, specs=specs, pins=pins,
                parts=[part("sensor", "Sensor", "The sensing element (drawn as a box placed by eye).")], gotchas=gotchas,
                model_notes=notes + f" Board {w} x {h} mm is the wiki's dimension; the {n} header pins are drawn in the wiki's pin-table order at 2.54 mm pitch along one edge (a model choice). The board thickness (1.6 mm) is a typical value.",
                sources=[src(f"Waveshare wiki: {name}", page, used)],
                code=dict(title=sketch[0], fqbn=fqbn, libraries=[]), wiring=wiring)
    emit(cid, build, data, sketch_name, sketch[1])


def vccp(lo, hi, text):
    return pin("VCC", "VCC", "power", text, [f"{lo} to {hi} V input"], accepts=[lo, hi])


GNDP = pin("GND", "GND", "gnd", "Ground (wiki).")


def aout(text="Analog data output (wiki). The level rises with the measured quantity as the wiki describes."):
    return pin("AOUT", "AOUT", "sig_out", text, ["analog out"], drives_v="vcc")


def dout(text="Digital data output (wiki). The wiki's modules use an LM393 comparator with an adjustable threshold where stated."):
    return pin("DOUT", "DOUT", "sig_out", text, ["digital out"], drives_v="vcc")


W5 = lambda **k: [{"pin": "VCC", "to": "arduino-uno-r3:5V"}, {"pin": "GND", "to": "arduino-uno-r3:GND_1"}] + [{"pin": a, "to": b} for a, b in k.items()]
