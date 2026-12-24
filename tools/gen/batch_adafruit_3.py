"""Batch: Adafruit displays, e-paper and a keypad (adafruit3 group, batch 3).

Geometry: Adafruit's own Eagle .brd files, read with tools/eagle.py. Each header is only used when its
silkscreen labels line up with the pads (eagle.read reports label_match). Every pin text comes from the
Adafruit product page or learn.adafruit.com guide named in that part's sources; anything the sources do
not state is drawn as a pad but not listed as a pin.

    python batch_adafruit_3.py <folder with the adafruit-boards brd/ tree> <folder with the adafruit3 brd/ tree>
"""
import re
import sys
from pathlib import Path

from common import S, pin, part, emit, UNO

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402

BRD = Path(sys.argv[1])
MIC_BRD = Path(sys.argv[2])
GH = "https://github.com/adafruit/"
LEARN = "https://learn.adafruit.com/"


def pid_of(label):
    s = label.strip()
    neg = s.startswith("!")
    s = s.replace("+", "P").replace("-", "M")
    s = re.sub(r"[^A-Za-z0-9]+", "_", s.lstrip("!")).strip("_")
    return (s + "_N") if neg else s


# ----------------------------------------------------------------- geometry
def read_board(path, header_names, main_key):
    d = eagle.read(str(path))
    els = {e["name"]: e for e in d["elements"]}
    rows, seen = [], set()
    for nm in header_names:
        e = els[nm]
        if not e.get("label_match"):
            raise SystemExit(f"{path.name} {nm}: silkscreen labels do not line up with the pads")
        th = sorted([q for q in e["pads"] if q["drill"] > 0], key=lambda q: int(q["name"]))
        xs, ys = [q["x"] for q in th], [q["y"] for q in th]
        horiz = (max(xs) - min(xs)) >= (max(ys) - min(ys))
        edge = sum(ys if horiz else xs) / len(th)
        pins = []
        for q in th:
            i = pid_of(q["label"])
            while i in seen:
                i += "_2"
            seen.add(i)
            pins.append(dict(x=q["x"], y=q["y"], id=i, label=q["label"]))
        rows.append(dict(horiz=horiz, out=-1 if edge < 0 else 1, pins=pins))
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    other = []
    for e in d["elements"]:
        if e["name"] in header_names:
            continue
        for q in e["pads"]:
            if q["drill"] > 0 and (round(q["x"], 1), round(q["y"], 1)) not in hole_xy and q["drill"] < 2.0:
                other.append((q["x"], q["y"]))
    smd = []
    for e in d["elements"]:
        if e.get("bottom") or not any(q["drill"] == 0 for q in e["pads"]):
            continue
        smd.append(dict(name=e["name"], value=e["value"] or "", package=e["package"] or "",
                        pads=[dict(x=q["x"], y=q["y"], dx=q.get("dx", 0.6), dy=q.get("dy", 0.6))
                              for q in e["pads"] if q["drill"] == 0]))
    main = next((e["name"] for e in smd if main_key.upper() in e["value"].upper()), None)
    if main is None:
        main = max(smd, key=lambda e: len(e["pads"]))["name"]
    g = dict(width=d["width"], height=d["height"], holes=d["holes"], headers=rows, other_th=other, smd=smd,
             main=main)
    return g


# ----------------------------------------------------------------- build.py helper (copied into each build.py)
HELPER = '''
import math
import kit, fam


def eagle_multi(g, colour, parts_at, anchored, t=1.6):
    """Breakout from Eagle geometry with one or more labelled header rows.
    Each header row gets its own outward direction; pin anchors only for the ids in `anchored`."""
    p = fam._p()
    fam.board(g["width"], g["height"], t, colour, [(h["x"], h["y"]) for h in g["holes"]],
              hole_r=max(0.6, g["holes"][0]["drill"] / 2) if g["holes"] else 1.25)
    cx = {}
    for e in g["smd"]:
        pads = e["pads"]
        xs = [q["x"] for q in pads]
        ys = [q["y"] for q in pads]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        cx[e["name"]] = (mx, my)
        pk = (e.get("package") or "").upper()
        for q in pads:
            kit.box("pad", q["dx"], q["dy"], 0.04, q["x"], q["y"], t, p["tin"])
        if "JST" in pk or "SH4" in pk or "STEMMA" in pk:
            kit.box("qt_conn", max(x1 - x0, 4.25) + 0.4, max(y1 - y0, 3.0) + 1.2, 2.9, mx, my, t,
                    kit.mat("qt_white", (0.9, 0.88, 0.82), 0, .5), 0.1)
            continue
        if "TERMBLOCK" in pk or "USB" in pk or "MICROSD" in pk:
            continue
        if len(pads) == 2:
            L = math.hypot(x1 - x0, y1 - y0)
            w = min(min(q["dx"], q["dy"]) for q in pads)
            horiz = (x1 - x0) >= (y1 - y0)
            name = e["name"].upper()
            m = p["ceramic"] if name.startswith("C") else (
                kit.mat("diode_black", (0.03, 0.03, 0.03), 0, .4) if name.startswith(("D", "R")) else p["ic"])
            if name.startswith("LED") or "LED" in pk:
                m = kit.mat("led_smd", (0.9, 0.9, 0.85), 0, .3)
            kit.box("passive", (L * 0.85 if horiz else w), (w if horiz else L * 0.85), 0.5, mx, my, t, m, 0.04)
        else:
            dpad = min(min(q["dx"], q["dy"]) for q in pads)
            bw, bh = max(x1 - x0 - dpad * 0.6, 0.8), max(y1 - y0 - dpad * 0.6, 0.8)
            kit.box("ic", bw, bh, 0.9 if bw * bh > 4 else 0.7, mx, my, t, p["ic"], 0.05)
    for (x, y) in g["other_th"]:
        kit.cyl("pad", 0.85, 0.04, x, y, t, p["gold"], 20)
    for hi, row in enumerate(g["headers"]):
        for i, h in enumerate(row["pins"]):
            kit.cyl("pad", 0.85, 0.04, h["x"], h["y"], t, p["gold"], 20)
            kit.male_pin(f"h{hi}_{i}", h["x"], h["y"], t, p["gold"], p["plastic"])
            if h["id"] not in anchored:
                continue
            st = 3.0 if i % 2 == 0 else 6.2
            if row["horiz"]:
                kit.pin_anchor(h["id"], h["x"], h["y"] + row["out"] * st, t + 0.8)
            else:
                kit.pin_anchor(h["id"], h["x"] + row["out"] * st, h["y"], t + 0.8)
    for pid, ename in parts_at.items():
        x, y = cx[ename]
        kit.part_anchor(pid, x, y, t + 2.2)
'''


def build_text(doc, g, colour, parts_at, anchored):
    return f'''"""{doc}"""
{HELPER}

kit.start()
g = {g!r}
eagle_multi(g, colour={colour!r}, parts_at={parts_at!r}, anchored={sorted(anchored)!r})
kit.export()
'''


SCAN = """
// Find the {name} on the I2C bus and print the address it answers at.
// Wiring: {wiring_text}
// {expect}

#include <Wire.h>

void setup() {{
  Serial.begin(9600);
  Wire.begin();
}}

void loop() {{
  int found = 0;
  for (byte a = 1; a < 127; a++) {{
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {{
      Serial.print("device at 0x");
      if (a < 16) Serial.print('0');
      Serial.println(a, HEX);
      found++;
    }}
  }}
  if (!found) Serial.println("nothing found: check power, SDA and SCL");
  Serial.println();
  delay(3000);
}}
"""


def simple_board(cid, path, header_names, main_key, name, category, summary, specs, gotchas, sources,
                 spec_map, parts, parts_at, interfaces, wiring, code, sketch_name, sketch, note="",
                 camera=(18, 36, 34), colour=(0.02, 0.02, 0.025), repo=""):
    g = read_board(path, header_names, main_key=main_key)
    pins_by_id = {h["id"]: h for row in g["headers"] for h in row["pins"]}
    missing = [k for k in spec_map if k not in pins_by_id]
    assert not missing, f"{cid}: spec ids not on the board: {missing}"
    pins = [pin(pid, pins_by_id[pid]["label"], kind, text, [], **ex) for pid, (kind, text, ex) in spec_map.items()]
    names = {e["name"] for e in g["smd"]}
    for pid, ename in parts_at.items():
        assert ename in names, f"{cid}: part {pid} element {ename} not found"
    build = build_text(f"{name}. Units: mm. Outline, holes, header pads with their silkscreen labels and the component "
                       f"positions come from Adafruit's Eagle file {path.name}. Components are simplified boxes. "
                       f"Header pins are drawn fitted. " + note,
                       g, colour, parts_at, set(spec_map))
    d = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), specs=specs, pins=pins,
             parts=parts, gotchas=gotchas,
             model_notes=(f"Outline, holes, header pads with silkscreen labels and component positions are exact, from "
                          f"{GH}{repo} ({path.name}). Component bodies are simplified boxes sized to their pads. "
                          "Pins are only those the product page or guide describes; header pads without a "
                          "described function are drawn but not listed. " + note),
             sources=sources, code=dict(title=code["title"], fqbn=code["fqbn"], libraries=list(code.get("libraries", []))),
             camera=list(camera))
    if category == "board":
        d["max_input_v"] = 3.3
    if wiring:
        d["wiring"] = wiring
    emit(cid, build, d, sketch_name, sketch)




# ================================================================= 2.8 in TFT breakout v2 (SPI / 8-bit)
TFT_SKETCH = """
// Read the four resistive touch pads of the 2.8 TFT breakout v2 on the analog pins A0 to A3.
// Wiring: X+ -> A0, Y+ -> A1, X- -> A2, Y- -> A3.
// The guide says the pads can be read with analog pins. This sketch only reads the pads as they are;
// it does not drive them. Measuring a touch point needs the pads driven in turn, which is a separate step.

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.print("X+ "); Serial.print(analogRead(A0));
  Serial.print("  Y+ "); Serial.print(analogRead(A1));
  Serial.print("  X- "); Serial.print(analogRead(A2));
  Serial.print("  Y- "); Serial.println(analogRead(A3));
  delay(200);
}
"""

simple_board(
    "adafruit-tft-2-8-breakout-v2", BRD / "2.8-TFT-Breakout-PCB" / "Adafruit 2.8 TFT Breakout v2.brd",
    ["JP1"], "LCD", "2.8 in TFT touch breakout v2 (Adafruit)", "display",
    "A 2.8 inch 320x240 colour TFT with resistive touch and a microSD socket. The 20-pin header is the 8-bit parallel interface; the guide also describes the SPI mode.",
    [["Panel", "2.8 in colour TFT, 320 x 240 (product page)"], ["Interfaces", "SPI or 8-bit parallel, set by the onboard jumpers (guide)"],
     ["Touch", "4-wire resistive (X+, Y+, X-, Y-)"], ["Logic", "3 to 5 V logic (guide)"]],
    ["The header shown here is the 8-bit parallel side. SPI mode uses a different set of pins on the other side of the board, and the two modes cannot run at the same time (guide).",
     "The guide says the logic pins are 3 to 5 V compatible, and that the data output is 3.3 V.",
     "The RST pin is not required: the breakout has auto-reset circuitry (guide)."],
    [S("Adafruit product 1770: 2.8 TFT LCD with Touchscreen Breakout Board w/MicroSD Socket [ILI9341]", "https://www.adafruit.com/product/1770",
       "product name, touchscreen and microSD socket"),
     S("Adafruit 2.8 and 3.2 TFT Touchscreen Breakout v2 guide, pinouts", "https://learn.adafruit.com/adafruit-2-8-and-3-2-color-tft-touchscreen-breakout-v2/pinouts",
       "meaning of every pin in 8-bit and SPI mode: 3-5V/Vin 3-5 VDC, CS, C/D, WR, RD, RST, Backlite, D0 to D7, X+ Y+ X- Y- touch pads, microSD, auto-reset"),
     S("Adafruit 2.8 TFT Breakout v2 Eagle file (2.8-TFT-Breakout-PCB)", GH + "2.8-TFT-Breakout-PCB",
       "board outline, holes, 20-pin header pads and silkscreen labels (GND, 3-5V, CS, C/D, WR, RD, RST, Backlite, X+, Y+, X-, Y-, D0 to D7)")],
    {"GND": ("gnd", "Ground: the power and signal ground.", {}),
     "3M5V": ("power", "Power in, 3 to 5 VDC. It has reverse polarity protection (guide).", dict(accepts=[3.0, 5.0])),
     "CS": ("sig_in", "TFT chip select, 8-bit mode. It is also the SPI-mode CS pin (guide).", {}),
     "C_D": ("sig_in", "8-bit mode command or data select. It is the same pin as the SPI clock in SPI mode (guide).", {}),
     "WR": ("sig_in", "8-bit mode write strobe. It is also the SPI-mode D/C pin (guide).", {}),
     "RD": ("sig_in", "8-bit mode read strobe. You can leave it unconnected if you never read from the display (guide).", {}),
     "RST": ("sig_in", "TFT reset. Connect to ground to reset the TFT. Not required: the breakout has auto-reset circuitry (guide).", {}),
     "Backlite": ("sig_in", "Backlight PWM input. Pulled high by default (backlight on); pull it down to turn the backlight off (guide).", {}),
     "XP": ("analog", "X+ touch pad. Read with an analog pin, and separate from the TFT electrically (guide).", {}),
     "YP": ("analog", "Y+ touch pad. Read with an analog pin (guide).", {}),
     "XM": ("analog", "X- touch pad. Read with an analog pin (guide).", {}),
     "YM": ("analog", "Y- touch pad. Read with an analog pin (guide).", {}),
     "D0": ("io", "8-bit data bit 0 (least significant). The data output is 3.3 V (guide).", dict(drives_v=3.3)),
     "D1": ("io", "8-bit data bit 1. The data output is 3.3 V (guide).", dict(drives_v=3.3)),
     "D2": ("io", "8-bit data bit 2. The data output is 3.3 V (guide).", dict(drives_v=3.3)),
     "D3": ("io", "8-bit data bit 3. The data output is 3.3 V (guide).", dict(drives_v=3.3)),
     "D4": ("io", "8-bit data bit 4. The data output is 3.3 V (guide).", dict(drives_v=3.3)),
     "D5": ("io", "8-bit data bit 5. The data output is 3.3 V (guide).", dict(drives_v=3.3)),
     "D6": ("io", "8-bit data bit 6. The data output is 3.3 V (guide).", dict(drives_v=3.3)),
     "D7": ("io", "8-bit data bit 7 (most significant). The data output is 3.3 V (guide).", dict(drives_v=3.3))},
    [part("panel_level", "74LVC245 level shifter (Eagle file)", "A 74LVC245 buffer on the back of the board. The guide says the 74LVX245 chips perform the level shifting; the part number here is from the Eagle file."),
     part("sd_socket", "microSD card socket", "The socket on the board that takes a microSD card. It shares the SPI bus in SPI mode (guide)."),
     part("reset", "Auto-reset chip (Eagle file)", "The reset circuit (APX803 per the Eagle file) that resets the TFT on power-up (guide).")],
    {"panel_level": "IC2", "sd_socket": "X1", "reset": "IC4"}, [],
    None,
    dict(title="Read the touch pads on analog pins", fqbn="arduino:avr:uno", libraries=[]), "touch_pads",
    TFT_SKETCH,
    repo="2.8-TFT-Breakout-PCB",
    note="The 20-pin header JP1 is labelled for the 8-bit side; the unlabelled header JP2 (SPI side) is drawn but not listed.")


# ================================================================= e-Paper breakouts (2.13, 2.7, 2.9)
EPAPER_SPEC = {
    "VIN": ("power", "Power in, 3 to 5 VDC. It has reverse polarity protection (guide).", dict(accepts=[3.0, 5.0])),
    "3V3": ("power", "3.3 V output from the onboard regulator. You can borrow about 100 mA for other 3.3 V logic (guide).", dict(volts=3.3)),
    "GND": ("gnd", "Ground: the power and signal ground.", {}),
    "SCK": ("sig_in", "SPI clock input, required for the e-Ink display, the SRAM and the SD card (guide).", {}),
    "MISO": ("sig_out", "SPI data from the board to the microcontroller. Used by the SD card and SRAM; the e-Ink panel is write-only (guide). Output is 3.3 V logic (guide).", dict(drives_v=3.3)),
    "MOSI": ("sig_in", "SPI data from the microcontroller to the SD card, SRAM and e-Ink display (guide).", {}),
    "ECS": ("sig_in", "e-Ink chip select, required to control the display (guide).", {}),
    "D_C": ("sig_in", "e-Ink data or command select, required to control the display (guide).", {}),
    "SRCS": ("sig_in", "SRAM chip select, for the onboard SPI RAM (guide).", {}),
    "SDCS": ("sig_in", "SD card chip select. You can leave it disconnected if you do not use the SD card (guide).", {}),
    "RST": ("sig_in", "e-Ink reset. The guide says it may be shared with the microcontroller reset, but a digital pin is better (guide).", {}),
    "BUSY": ("sig_out", "e-Ink busy detect. Optional: without it the code waits a fixed time (guide). The guide does not give its logic level; this model assumes 3.3 V.", dict(drives_v=3.3)),
    "ENA": ("ctl", "Enable for the onboard regulator that powers everything. Pull it low for the lowest power draw, but that cuts power to the display, the SRAM (erasing it) and the SD card (guide).", {}),
}
EPAPER_GOTCHA = [
    "ENA cuts power to the whole board when pulled low, including the SRAM, which loses its contents (guide).",
    "BUSY is optional: without it, your code has to wait a fixed time after each update (guide).",
    "The guide says the pinouts are identical across the 2.13 in, 2.7 in and 2.9 in displays (guide)."]
EPAPER_SKETCH = """
// Power the e-Paper breakout and read its BUSY pin, so you can see the panel is responding.
// Wiring: VIN -> 5V, GND -> GND, ENA -> D2, BUSY -> D3.
// ENA high keeps the regulator on. The guide says that pulling ENA low cuts power to the panel and the SRAM.
// The full refresh sequence needs the panel's own driver code (see the library the guide names), so this sketch only reads BUSY.

const int ENA_PIN = 2;
const int BUSY_PIN = 3;

void setup() {
  pinMode(ENA_PIN, OUTPUT);
  digitalWrite(ENA_PIN, HIGH);
  pinMode(BUSY_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.print("BUSY = ");
  Serial.println(digitalRead(BUSY_PIN) == HIGH ? "high (idle or busy, see the guide)" : "low");
  delay(1000);
}
"""
EPAPER_WIRING = [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
                 dict(pin="ENA", to=f"{UNO}:D2"), dict(pin="BUSY", to=f"{UNO}:D3")]


def epaper(cid, fname, product, summary, specs, parts_map, parts, note, guide):
    simple_board(
        cid, BRD / "Adafruit-E-Paper-Display-Breakout-PCBs" / fname,
        ["JP2"], "IC1", product[1], "display", summary, specs, EPAPER_GOTCHA,
        [S(f"Adafruit product {product[0]}", f"https://www.adafruit.com/product/{product[0]}", "product name and panel size"),
         S("Adafruit e-Paper breakout guide, pinouts", guide,
           "meaning of each header pin: VIN 3-5 VDC, 3V3 output (about 100 mA), SCK, MISO, MOSI, ECS, D/C, SRCS, SDCS, RST, BUSY, ENA"),
         S(f"Adafruit e-Paper Eagle file ({fname})", GH + "Adafruit-E-Paper-Display-Breakout-PCBs",
           "board outline, holes, 13-pin header pads and silkscreen labels (VIN, 3V3, GND, SCK, MISO, MOSI, ECS, D/C, SRCS, SDCS, RST, BUSY, ENA)")],
        EPAPER_SPEC, parts, parts_map, ["SPI"], EPAPER_WIRING,
        dict(title="Power the e-Paper and read BUSY", fqbn="arduino:avr:uno", libraries=[]), "power_busy",
        EPAPER_SKETCH, repo="Adafruit-E-Paper-Display-Breakout-PCBs", note=note)


EP_PARTS = [
    part("ram", "SPI SRAM chip (Eagle file)", "The SPI RAM that buffers the display image (guide: SPI RAM for buffering, the part is from the Eagle file)."),
    part("sd_socket", "microSD card socket", "The microSD holder on the board, on the same SPI bus (guide)."),
    part("regulator", "3.3 V regulator (Eagle file)", "The onboard regulator that powers the board. ENA switches it (guide)."),
    part("buffer", "74HCT245 buffer (Eagle file)", "A 74HCT245 chip on the board (part number from the Eagle file). The guide does not describe its function."),
]

epaper(
    "adafruit-eink-2-13-tri-color", "Adafruit 2.13in Tri-Color eInk Display.brd", (4086, "2.13 in Tri-Color eInk display breakout"),
    "A 2.13 inch red, black and white e-paper panel on a breakout with SRAM and microSD: it keeps its image with no power, and updates over SPI.",
    [["Panel", "2.13 in tri-colour (red, black, white), 250 x 122 (guide)"], ["Interface", "SPI, with SRAM and microSD on the same bus"],
     ["Supply", "3 to 5 VDC in, 3.3 V out (about 100 mA)"], ["Pins", "13-pin header"]],
    {"ram": "U4", "sd_socket": "X1", "regulator": "U2", "buffer": "IC1"}, EP_PARTS,
    "The header pins are the same on the 2.13 and 2.7 in boards (per the guide). The product page variant (with SRAM) is the one modelled here.",
    "https://learn.adafruit.com/adafruit-2-13-eink-display-breakouts-and-featherwings")

epaper(
    "adafruit-eink-2-7-tri-color", "Adafruit 2.7in Tri-Color eInk Display.brd", (4098, "2.7 in Tri-Color eInk display breakout"),
    "A 2.7 inch red, black and white e-paper panel on a breakout with SRAM and microSD, driven over SPI.",
    [["Panel", "2.7 in tri-colour (red, black, white), 264 x 176 (guide)"], ["Interface", "SPI, with SRAM and microSD on the same bus"],
     ["Supply", "3 to 5 VDC in, 3.3 V out (about 100 mA)"], ["Pins", "13-pin header"]],
    {"ram": "U4", "sd_socket": "X1", "regulator": "U2", "buffer": "IC1"}, EP_PARTS,
    "The 2.7 in guide says the pinouts are identical to the 2.13 in breakout. The product page variant (with SRAM) is the one modelled here.",
    "https://learn.adafruit.com/adafruit-2-7-eink-display-breakouts-and-shields")

# The 2.9 in e-ink was removed: product 4262 is a bare flexible panel, not the breakout in this Eagle file.



# ================================================================= NeoKey 1x4 QT I2C
NK_SKETCH = SCAN.format(name="NeoKey 1x4 QT", wiring_text="VIN -> 5V, GND -> GND, C -> SCL, D -> SDA",
                        expect="The guide gives the default address as 0x30.")
simple_board(
    "adafruit-neokey-1x4-qt", MIC_BRD / "Adafruit-NeoKey-1x4-PCB" / "Adafruit NeoKey 1x4 QT I2C.brd",
    ["JP1"], "IC2", "NeoKey 1x4 QT I2C (Adafruit)", "module",
    "Four mechanical key switches with NeoPixel backlights, on a seesaw I2C chip with STEMMA QT connectors.",
    [["Keys", "4 mechanical key switches, each with a NeoPixel"], ["I2C address", "0x30 by default (guide), up to 0x3F with the jumpers"],
     ["Supply", "3 to 5 VDC in, 3.3 V out (up to 100 mA, guide)"], ["Connectors", "STEMMA QT / Qwiic, plus a header"]],
    ["The default I2C address is 0x30. Four address jumpers on the back change it (guide).",
     "INT goes low when a key is pressed (guide).",
     "The NeoPixels are driven over I2C through the seesaw library, not by a separate data line (guide)."],
    [S("Adafruit product 4980: NeoKey 1x4 QT I2C - Four Mechanical Key Switches with NeoPixels [STEMMA QT / Qwiic]", "https://www.adafruit.com/product/4980",
       "product name and features"),
     S("Adafruit NeoKey 1x4 QT I2C guide, pinouts", "https://learn.adafruit.com/neokey-1x4-qt-i2c/pinouts",
       "VIN 3-5 VDC, 3.3 V output up to 100 mA, I2C C and D with level shifting and 10K pull-ups, INT, default address 0x30 and the address jumpers"),
     S("Adafruit NeoKey 1x4 QT I2C Eagle file (Adafruit NeoKey 1x4 QT I2C.brd)", GH + "Adafruit-NeoKey-1x4-PCB",
       "board outline, holes, header pads and silkscreen labels (VIN, 3, -, C, D, INT)")],
    {"VIN": ("power", "Power in, 3 to 5 VDC. Give it the same voltage as your microcontroller logic (guide).", dict(accepts=[3.0, 5.0])),
     "3": ("power", "3.3 V output from the onboard regulator, up to 100 mA (guide).", dict(volts=3.3)),
     "M": ("gnd", "Ground (labelled - on the board): the common ground for power and logic (guide).", {}),
     "C": ("sig_in", "I2C clock, level shifted so 3 to 5 V logic is fine, with a 10K pull-up (guide).", {}),
     "D": ("io", "I2C data, level shifted, with a 10K pull-up (guide). The level follows the logic side (VIN).", dict(drives_v="vcc")),
     "INT": ("sig_out", "Interrupt. The seesaw chip pulls it low when a key is pressed (guide).", dict(drives_v="vcc"))},
    [part("seesaw", "seesaw chip ATSAMD09 (Eagle file)", "The seesaw chip (ATSAMD09 per the Eagle file) that reads the keys, drives the NeoPixels and talks I2C."),
     part("regulator", "3.3 V regulator (Eagle file)", "The AP2112K-3.3 regulator (part number from the Eagle file) that makes the 3.3 V output."),
     part("level", "74AHCT1G125 level shifter (Eagle file)", "The level shifter (part number from the Eagle file) on the I2C side.")],
    {"seesaw": "IC2", "regulator": "U2", "level": "IC3"}, ["I2C"],
    [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="M", to=f"{UNO}:GND_1"),
     dict(pin="C", to=f"{UNO}:SCL"), dict(pin="D", to=f"{UNO}:SDA")],
    dict(title="Scan the I2C bus for the NeoKey", fqbn="arduino:avr:uno", libraries=[]), "find_neokey",
    NK_SKETCH,
    repo="Adafruit-NeoKey-1x4-PCB",
    note="The header pins for the STEMMA QT connectors and the through-hole header are drawn; only the labelled header pads are listed.")

print("adafruit batch 3 written")
