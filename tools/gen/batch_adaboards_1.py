"""Batch: Adafruit dev boards, audio, GPS, displays and LED backpacks (adafruit-boards group, part 1).

Geometry: Adafruit's own Eagle .brd files, read with tools/eagle.py. Every header pad must carry a silkscreen
label that agrees with the pinout in the matching learn.adafruit.com guide (quoted in each part's sources).
Pads whose voltage or function the sources do not state are drawn but are not listed as pins.

    python batch_adaboards_1.py <folder with the adafruit-boards brd/ tree>
"""
import re
import sys
from pathlib import Path

from common import S, pin, part, emit, UNO

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402

BRD = Path(sys.argv[1])
GH = "https://github.com/adafruit/"
LEARN = "https://learn.adafruit.com/"


def pid_of(label):
    s = label.strip()
    neg = s.startswith("!")
    s = s.replace("+", "P").replace("-", "M")
    s = re.sub(r"[^A-Za-z0-9]+", "_", s.lstrip("!")).strip("_")
    return (s + "_N") if neg else s


# ----------------------------------------------------------------- geometry
def read_board(folder, fname, header_names, main_key, usb_key=None):
    d = eagle.read(str(BRD / folder / fname))
    els = {e["name"]: e for e in d["elements"]}
    rows, seen = [], set()
    for nm in header_names:
        e = els[nm]
        if not e.get("label_match"):
            raise SystemExit(f"{fname} {nm}: silkscreen labels do not line up with the pads")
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
    usb = None
    if usb_key:
        usb = next((e["name"] for e in smd if usb_key in e["package"].upper()), None)
        assert usb, f"{fname}: no {usb_key} element"
    g = dict(width=d["width"], height=d["height"], holes=d["holes"], headers=rows, other_th=other, smd=smd,
             main=main)
    return g, usb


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
        if "TERMBLOCK" in pk:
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
            if e["name"] == g["main"] and e.get("value"):
                fam.chip_text(e["value"][:10], min(bw, bh) * 0.2 + 0.25, mx, my, t + 0.92)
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
// Find the {name} on the I2C bus and print its address.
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

BLINK_SERIAL = """
// Blink the board's own LED and print a counter over USB serial.
// No wiring needed. The LED is the one Adafruit labels as pin 13.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  delay(1000);
}

void loop() {
  static unsigned long count = 0;
  digitalWrite(LED_BUILTIN, HIGH);
  Serial.print("tick ");
  Serial.println(count++);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
"""

# ----------------------------------------------------------------- shared pin texts
FEATHER_SPEC = {
    "DB": ("uart", "Hardware UART debug pin. Connect a USB console cable here to see boot messages. Leave it alone otherwise.", {}),
    "TX": ("uart", "UART transmit (the board's TX). Connect to the RX pin of a sensor or breakout.", {}),
    "RX": ("uart", "UART receive (the board's RX). Connect to the TX pin of a sensor or breakout.", {}),
    "MI": ("sig_out", "SPI MISO, labelled MI on the silkscreen: data coming from the device into the board.", dict(drives_v=3.3)),
    "MO": ("sig_in", "SPI MOSI, labelled MO on the silkscreen: data from the board to the device.", {}),
    "SCK": ("sig_in", "SPI clock: the board drives the clock line for SPI devices.", {}),
    "GND": ("gnd", "Ground, shared with your sensor or circuit.", {}),
    "3V": ("power", "3.3 V output from the onboard regulator (one of two identical 3V pads).", dict(volts=3.3)),
    "3V_2": ("power", "3.3 V output from the onboard regulator (the second 3V pad).", dict(volts=3.3)),
    "RST": ("sig_in", "Reset: tie to ground to reset the board. Leave it unconnected for normal use.", {}),
    "EN": ("ctl", "Enable for the 3.3 V regulator. It is pulled up on the board; connect it to ground and the 3.3 V output switches off.", {}),
    "USB": ("power", "5 V from the USB-C port, present while USB is plugged in. It powers the board when USB is used.", dict(volts=5.0)),
    "SCL": ("sig_in", "I2C clock, with a 5 kOhm pull-up on the board.", {}),
    "SDA": ("io", "I2C data, with a 5 kOhm pull-up on the board.", dict(drives_v=0)),
}
for _n in ("13", "12", "11", "10", "9", "6", "5"):
    FEATHER_SPEC[_n] = ("gpio", f"GPIO {_n}: digital input or output. It runs at 3.3 V logic.", {})
FEATHER_SPEC["A0"] = ("analog", "Analog input, and one of the two DAC outputs (A0 and A1 are the only DAC pins).", {})
FEATHER_SPEC["A1"] = ("analog", "Analog input, and one of the two DAC outputs (A0 and A1 are the only DAC pins).", {})
FEATHER_SPEC["A2"] = ("analog", "Analog input (ADC2 on this chip).", {})
FEATHER_SPEC["A3"] = ("analog", "Analog input (ADC2 on this chip).", {})
FEATHER_SPEC["A4"] = ("analog", "Analog input (ADC2 on this chip).", {})
FEATHER_SPEC["A5"] = ("analog", "Analog input (ADC1 on this chip).", {})

S3_OVERRIDE = {
    "A0": ("analog", "Analog input (ADC2 on this chip).", {}),
    "A5": ("analog", "Analog input (ADC1 on this chip).", {}),
}

FEATHER_ROWS = ["JP1", "JP3"]   # 16-pin row and 12-pin row, both labelled in Adafruit's Eagle files
FEATHER_PARTS = [
    part("chip", "ESP32 module", "The ESP32 module: the Wi-Fi computer on the board. It is the only chip on the board that does the work."),
    part("usb", "USB-C connector", "The USB-C socket: power and programming. It is also the serial console when the board's USB mode is set to serial."),
]

HDR_BOARD_PINS = ("BAT",)   # drawn but not listed: the sources give no voltage range for the battery pad


def feather_board(cid, folder, fname, name, summary, fqbn, specs, gotchas, sources, sketch_name, sketch, spec_map):
    g, usb = read_board(folder, fname, FEATHER_ROWS, main_key="ESP32", usb_key="USB_C")
    pins_by_id = {}
    for row in g["headers"]:
        for h in row["pins"]:
            pins_by_id[h["id"]] = h
    missing = [k for k in spec_map if k not in pins_by_id]
    assert not missing, f"{cid}: spec ids not on the board: {missing}"
    pins = []
    for pid, (kind, text, extra) in spec_map.items():
        pins.append(pin(pid, pins_by_id[pid]["label"], kind, text, [], **extra))
    parts_at = {"chip": g["main"], "usb": usb}
    anchored = set(spec_map)
    build = build_text(f"{name}. Units: mm. Outline, holes, header pads with their silkscreen labels, and the USB-C "
                       f"connector and chip positions come from Adafruit's Eagle file {fname} in {folder}. "
                       f"Chips and connectors are simplified boxes. Header pins are drawn fitted.",
                       g, (0.02, 0.02, 0.025), parts_at, anchored)
    data = dict(name=name, category="board", summary=summary, interfaces=["Wi-Fi", "USB", "I2C", "SPI", "UART"],
                logic_v=3.3, max_input_v=3.3, camera=[45, 100, 80], specs=specs, pins=pins, parts=FEATHER_PARTS,
                gotchas=gotchas,
                model_notes=(f"Board outline ({g['width']} x {g['height']} mm), mounting holes, header pads and their "
                             f"silkscreen labels are exact, from {GH}{folder.split('/')[0]} ({fname}). The ESP32 module "
                             "and the USB-C connector are simplified boxes sized to their pads. The BAT pad is drawn "
                             "but not listed as a pin, because the sources do not give its voltage range."),
                sources=sources,
                code=dict(title="Blink and print over USB serial", fqbn=fqbn, libraries=[]))
    emit(cid, build, data, sketch_name, sketch)


# ----------------------------------------------------------------- dev boards
feather_board(
    "adafruit-feather-esp32-s2", "Adafruit-Feather-ESP32-S2-PCB", "Adafruit Feather ESP32-S2.brd",
    "Feather ESP32-S2 (Adafruit)",
    "A Feather-format board with an ESP32-S2 (Wi-Fi, no Bluetooth), USB-C and a LiPo charger, for projects that need Wi-Fi in a small footprint.",
    "esp32:esp32:adafruit_feather_esp32s2",
    [["Board", "50.8 x 22.86 mm (Feather format)"],
     ["Logic", "3.3 V"],
     ["Power in", "USB-C, or a LiPo cell on the 2-pin JST connector"],
     ["Regulator", "onboard 3.3 V, switched by EN"]],
    ["The pins are 3.3 V logic. A 5 V sensor needs a level shifter or it can damage the chip.",
     "Pulling RST to ground resets the board. Pulling EN to ground turns the 3.3 V regulator off, so the board loses its 3.3 V rail.",
     "Only A0 and A1 are DAC (analog output) pins on this board."],
    [S("Adafruit product 4769: FeatherS2 ESP32-S2 Feather", "https://www.adafruit.com/product/4769",
       "product name, USB-C and battery connector, dimensions"),
     S("Adafruit ESP32-S2 Feather pinouts", LEARN + "adafruit-esp32-s2-feather/pinouts",
       "meaning of every header label: DB, TX, RX, MI, MO, SCK, A0-A5, 3V, RST, BAT, EN, USB, SDA, SCL"),
     S("Adafruit Feather ESP32-S2 Eagle file (Adafruit Feather ESP32-S2.brd)", GH + "Adafruit-Feather-ESP32-S2-PCB",
       "board outline, holes, header pads and silkscreen labels")],
    "blink_serial", BLINK_SERIAL, FEATHER_SPEC)

S3_SPEC = dict(FEATHER_SPEC)
S3_SPEC.update(S3_OVERRIDE)
# The ESP32-S3 has no DAC (the S2 does), so A0/A1 are plain analog inputs here.
S3_SPEC["A0"] = ("analog", "Analog input. Unlike the Feather ESP32-S2, the ESP32-S3 has no DAC, so this pin cannot output an analog voltage.", {})
S3_SPEC["A1"] = ("analog", "Analog input. The ESP32-S3 has no DAC, so there is no true analog output on this board.", {})
feather_board(
    "adafruit-feather-esp32-s3", "Adafruit-Feather-ESP32-S3-PCB", "Adafruit ESP32-S3 8MB No PSRAM.brd",
    "Feather ESP32-S3 (Adafruit, 8 MB flash, no PSRAM)",
    "A Feather-format board with an ESP32-S3 (Wi-Fi), 8 MB of flash and USB-C, the no-PSRAM version of the S3 Feather.",
    "esp32:esp32:adafruit_feather_esp32s3_nopsram",
    [["Board", "50.8 x 22.86 mm (Feather format)"],
     ["Flash", "8 MB, no PSRAM (per the product name)"],
     ["Logic", "3.3 V"],
     ["Power in", "USB-C, or a LiPo cell on the 2-pin JST connector"]],
    ["This is the no-PSRAM version: pick the matching board option (esp32s3_nopsram), not the PSRAM one.",
     "The pins are 3.3 V logic. A 5 V sensor needs a level shifter or it can damage the chip.",
     "Pulling RST to ground resets the board. Pulling EN to ground turns the 3.3 V regulator off."],
    [S("Adafruit product 5323: ESP32-S3 Feather with STEMMA QT / Qwiic (8MB flash, no PSRAM)",
       "https://www.adafruit.com/product/5323", "product name (8 MB flash, no PSRAM), board features"),
     S("Adafruit ESP32-S3 Feather pinouts", LEARN + "adafruit-esp32-s3-feather/pinouts",
       "meaning of every header label and the ADC banks"),
     S("Adafruit ESP32-S3 Feather Eagle file (ESP32-S3 8MB No PSRAM.brd)", GH + "Adafruit-Feather-ESP32-S3-PCB",
       "board outline, holes, header pads and silkscreen labels")],
    "blink_serial", BLINK_SERIAL, S3_SPEC)


# ----------------------------------------------------------------- PAM8302 amp
def simple_board(cid, folder, fname, header_names, main_key, name, category, summary, specs, gotchas, sources,
                 spec_map, parts, parts_at_names, interfaces, wiring, code, sketch_name, sketch, model_extra="",
                 colour=(0.02, 0.02, 0.025), camera=(18, 36, 34), extra=None):
    g, _ = read_board(folder, fname, header_names, main_key=main_key)
    pins_by_id = {h["id"]: h for row in g["headers"] for h in row["pins"]}
    missing = [k for k in spec_map if k not in pins_by_id]
    assert not missing, f"{cid}: spec ids not on the board: {missing}"
    pins = [pin(pid, pins_by_id[pid]["label"], kind, text, [], **ex) for pid, (kind, text, ex) in spec_map.items()]
    parts_at = {pid: (g["main"] if which == "main" else which) for pid, which in parts_at_names.items()}
    for pid, ename in parts_at.items():
        assert any(e["name"] == ename for e in g["smd"]), f"{cid}: part {pid} element {ename} not found"
    build = build_text(f"{name}. Units: mm. Outline, holes, header pads with their silkscreen labels and the component "
                       f"positions come from Adafruit's Eagle file {fname} in {folder}. Components are simplified boxes. "
                       f"Header pins are drawn fitted." + model_extra,
                       g, colour, parts_at, set(spec_map))
    d = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), specs=specs, pins=pins,
             parts=parts, gotchas=gotchas,
             model_notes=(f"Outline, holes, header pads with silkscreen labels and component positions are exact, from "
                          f"{GH}{folder} ({fname}). Component bodies are simplified boxes sized to their pads. "
                          "Pins are only those the product guide describes." + model_extra),
             sources=sources, code=dict(title=code["title"], fqbn=code["fqbn"], libraries=list(code.get("libraries", []))),
             camera=list(camera))
    if category == "board":
        d["max_input_v"] = 3.3
    if wiring:
        d["wiring"] = wiring
    if extra:
        d.update(extra)
    emit(cid, build, d, sketch_name, sketch)


simple_board(
    "adafruit-pam8302-amp", "Adafruit-PAM8302-Mono-Amplifier-PCB", "Adafruit PAM8302.brd", ["JP1"], "PAM8302",
    "PAM8302 mono audio amplifier (Adafruit)", "output",
    "A 2.5 W mono class-D amplifier board that drives a small speaker straight from a microcontroller's audio pin.",
    [["Supply", "2.0 to 5.5 V"], ["Output", "2.5 W mono class D, bridge-tied speaker outputs"],
     ["Inputs", "differential audio (A+ and A-), 1 uF input capacitors"], ["Board", "24.1 x 15.2 mm"]],
    ["The output is bridge-tied: neither speaker wire goes to ground, so do not short either one to GND.",
     "Tie A- to ground for a single-ended input, as the guide describes.",
     "It is a speaker amplifier, not a pre-amp: it needs an audio signal already on A+ and A-."],
    [S("Adafruit product 2130: Mono 2.5W Class D Audio Amplifier - PAM8302", "https://www.adafruit.com/product/2130",
       "product name and dimensions"),
     S("Adafruit PAM8302 guide pinouts", LEARN + "adafruit-pam8302-mono-2-5w-class-d-audio-amplifier/pinouts",
       "VIN 2.0-5.5 V, A+ and A- inputs, SD shutdown pin, bridge-tied outputs"),
     S("Adafruit PAM8302 Eagle file (Adafruit PAM8302.brd)", GH + "Adafruit-PAM8302-Mono-Amplifier-PCB",
       "board outline, holes, header pads and silkscreen labels")],
    {"Gnd": ("gnd", "Ground, shared with the microcontroller.", {}),
     "Vin": ("power", "Power in, 2.0 to 5.5 V. Power it from the same supply as the microcontroller.", dict(accepts=[2.0, 5.5])),
     "SD": ("ctl", "Shutdown: tie to ground to power the amplifier down.", {}),
     "AM": ("sig_in", "Audio input, A- (negative). Tie it to ground for a single-ended input.", {}),
     "AP": ("sig_in", "Audio input, A+ (positive). The signal goes through 1 uF capacitors, so the inputs are differential.", {})},
    [part("amp", "PAM8302 class-D amplifier", "The PAM8302 chip: it turns the audio input into a high-current PWM output that drives the speaker directly.")],
    {"amp": "main"}, ["Analog audio"],
    [dict(pin="Vin", to=f"{UNO}:5V"), dict(pin="Gnd", to=f"{UNO}:GND_1"),
     dict(pin="AP", to=f"{UNO}:D9"), dict(pin="AM", to=f"{UNO}:GND_2", tie=True)],
    dict(title="Play a 440 Hz tone", fqbn="arduino:avr:uno", libraries=[]), "tone_440",
    """
// Play a 440 Hz square-wave tone through the PAM8302 on pin D9.
// Wiring: Vin -> 5V, Gnd -> GND, A+ -> D9, A- -> GND (tied to ground for a single-ended input).
// The speaker goes to the amplifier's + and - terminals, not to ground.

void setup() {
  tone(9, 440);
}

void loop() {
  // the tone keeps playing in the background
}
""")


# ----------------------------------------------------------------- Ultimate GPS
simple_board(
    "adafruit-ultimate-gps", "Adafruit-Ultimate-GPS", "Adafruit Ultimate GPS.brd", ["JP1"], "PA1616",
    "Ultimate GPS breakout (Adafruit)", "module",
    "A 66-channel GPS receiver with a patch antenna: it reports position, time and speed as NMEA text over a 9600 baud serial line.",
    [["Chip", "MTK3339 / PA1616S, 66 channel"], ["Update rate", "1 to 10 Hz"], ["Supply", "3.0 to 5.5 V"],
     ["Output", "NMEA 0183 at 9600 baud by default, 3.3 V logic"], ["Current", "25 mA acquiring, 20 mA tracking"]],
    ["It needs a clear view of the sky to get a fix.",
     "Its TX is 3.3 V logic. The RX input accepts 3.3 V or 5 V logic through the onboard level shifter.",
     "The FIX pin pulses while there is no fix. Use it as a status light, not as a data line."],
    [S("Adafruit product 746: Ultimate GPS Breakout - 66 channel w/10 Hz updates [PA1616S]", "https://www.adafruit.com/product/746",
       "chip, update rate, supply range (3.0 to 5.5 V), NMEA output and 9600 baud default, current draw"),
     S("Adafruit Ultimate GPS guide pinouts", LEARN + "adafruit-ultimate-gps/pinouts",
       "meaning of VIN, GND, RX, TX, FIX, EN, PPS and the 3.3 V pin"),
     S("Adafruit Ultimate GPS Eagle file (Adafruit Ultimate GPS.brd)", GH + "Adafruit-Ultimate-GPS",
       "board outline, holes, header pads and silkscreen labels")],
    {"PPS": ("sig_out", "Pulse-per-second output on V3 modules: a short pulse once a second when the time is locked.", dict(drives_v=3.3)),
     "VIN": ("power", "Power in, 3.0 to 5.5 V. Use a clean supply: GPS receivers are sensitive to noise.", dict(accepts=[3.0, 5.5])),
     "GND": ("gnd", "Ground, shared with the microcontroller.", {}),
     "RX": ("sig_in", "Data into the GPS. It accepts 3.3 V or 5 V logic through an onboard level shifter.", {}),
     "TX": ("sig_out", "Data out of the GPS: NMEA sentences at 9600 baud, 3.3 V logic.", dict(drives_v=3.3)),
     "FIX": ("sig_out", "Fix indicator: it is the same pin that drives the red LED, and it pulses while there is no fix.", dict(drives_v=3.3)),
     "EN": ("ctl", "Enable, pulled high on the board. Pull it to ground to turn the GPS module off.", {}),
     "3_3V": ("power", "3.3 V from the GPS module's own regulator. The guide says it can be tied to VBAT.", dict(volts=3.3))},
    [part("gps", "PA1616S GPS module", "The PA1616S GPS chip: it listens to satellites and does the position maths on its own.")],
    {"gps": "main"}, ["Serial (UART)"],  # VBAT is drawn but not listed (no voltage range in the sources)
    [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="TX", to=f"{UNO}:D2"), dict(pin="RX", to=f"{UNO}:D3")],
    dict(title="Pass GPS sentences to the serial monitor", fqbn="arduino:avr:uno", libraries=[]), "gps_passthrough",
    """
// Print the GPS's NMEA sentences on the serial monitor (9600 baud).
// Wiring: VIN -> 5V, GND -> GND, TX -> D2 (GPS sends to the Uno), RX -> D3 (Uno sends to the GPS).
#include <SoftwareSerial.h>

SoftwareSerial gps(2, 3);   // RX pin (from GPS TX), TX pin (to GPS RX)

void setup() {
  Serial.begin(9600);
  gps.begin(9600);
}

void loop() {
  while (gps.available()) {
    Serial.write(gps.read());
  }
}
""")


# ----------------------------------------------------------------- 1.14 inch TFT
simple_board(
    "adafruit-tft-1-14-st7789", "Adafruit-1.14-inch-240x135-TFT-PCB", "Adafruit 1.14-inch 240x135 Color TFT.brd", ["JP1"],
    "ST7789", "1.14 inch 240x135 colour TFT with microSD (Adafruit)", "display",
    "A 1.14 inch colour LCD (ST7789 controller) with a microSD socket, run over SPI from any 3.3 V or 5 V board.",
    [["Display", "1.14 in, 240x135, colour, ST7789 controller"], ["Interface", "SPI"], ["Supply", "3 to 5 V into Vin"],
     ["Extra", "microSD card holder on the same SPI bus"]],
    ["The display and the SD card share the SPI bus: set each chip-select high when you are not using it.",
     "RST is active low. Tie it to ground to reset the screen, or let the library drive it.",
     "LIT is the backlight: it is pulled high (backlight on). Drive it with PWM to dim."],
    [S("Adafruit product 4383: 1.14 240x135 Color TFT Display + MicroSD Card Breakout [ST7789]", "https://www.adafruit.com/product/4383",
       "display size, controller, microSD on the breakout, redesign note"),
     S("Adafruit 1.14 240x135 Color TFT breakout pinouts", LEARN + "adafruit-1-14-240x135-color-tft-breakout/pinouts",
       "meaning of each pin: Vin, 3V, GND, SCK, MISO, MOSI, TFTCS, RST, DC, SDCS, LIT"),
     S("Adafruit 1.14 240x135 TFT Eagle file (Adafruit 1.14-inch 240x135 Color TFT.brd)",
       GH + "Adafruit-1.14-inch-240x135-TFT-PCB", "board outline, holes, header pads and silkscreen labels")],
    {"Vin": ("power", "Power in, 3 to 5 V. Reverse polarity is protected, but wire it right.", dict(accepts=[3.0, 5.0])),
     "3V": ("power", "3.3 V output from the onboard regulator, for other 3.3 V parts.", dict(volts=3.3)),
     "GND": ("gnd", "Ground, shared with the microcontroller.", {}),
     "SCK": ("sig_in", "SPI clock, shared by the display and the SD card.", {}),
     "MISO": ("sig_out", "SPI data from the SD card only. The display is write-only, so it does not use MISO.", dict(drives_v=3.3)),
     "MOSI": ("sig_in", "SPI data from the microcontroller to the display and the SD card.", {}),
     "TFTCS": ("sig_in", "Chip select for the display. Pull it high when the display is idle.", {}),
     "RST": ("sig_in", "Display reset, active low. Connect to ground to reset the screen.", {}),
     "DC": ("sig_in", "Data/command select: low for a command byte, high for pixel data.", {}),
     "SDCS": ("sig_in", "Chip select for the microSD card.", {}),
     "LIT": ("sig_in", "Backlight PWM input. It is pulled high, so the backlight is on by default.", {})},
    [part("tft", "ST7789 display", "The 1.14 inch colour panel with its ST7789 controller, which holds the picture in its own memory."),
     part("sd", "microSD holder", "A push-pull microSD socket on the same SPI bus as the display.")],
    {"tft": "main", "sd": "CN1"}, ["SPI"],
    [dict(pin="Vin", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="SCK", to=f"{UNO}:D13"), dict(pin="MOSI", to=f"{UNO}:D11"),
     dict(pin="TFTCS", to=f"{UNO}:D10"), dict(pin="DC", to=f"{UNO}:D9"), dict(pin="RST", to=f"{UNO}:D8")],
    dict(title="Show text on the TFT", fqbn="arduino:avr:uno", libraries=["Adafruit ST7735 and ST7789 Library", "Adafruit GFX Library"]),
    "tft_hello",
    """
// Show a counter on the 1.14 inch 240x135 ST7789 display.
// Wiring: Vin -> 5V, GND -> GND, SCK -> D13, MOSI -> D11, TFTCS -> D10, DC -> D9, RST -> D8.
#include <Adafruit_GFX.h>
#include <Adafruit_ST7789.h>
#include <SPI.h>

#define TFT_CS  10
#define TFT_DC   9
#define TFT_RST  8

Adafruit_ST7789 tft = Adafruit_ST7789(TFT_CS, TFT_DC, TFT_RST);

void setup() {
  tft.init(135, 240);            // 135 rows, 240 columns
  tft.setRotation(3);
  tft.fillScreen(ST77XX_BLACK);
  tft.setTextColor(ST77XX_WHITE);
  tft.setTextSize(3);
}

void loop() {
  static unsigned long count = 0;
  tft.setCursor(10, 40);
  tft.print("count ");
  tft.print(count++);
  delay(500);
}
""")


# ----------------------------------------------------------------- LED backpacks
simple_board(
    "adafruit-mini-8x8-backpack", "Adafruit-LED-Backpacks", "Adafruit min8x8 backpack.brd", ["CN1"], "HT16K33",
    "Mini 8x8 LED matrix backpack (Adafruit)", "display",
    "An I2C backpack for a 0.8 inch 8x8 LED matrix: one I2C connection drives all 64 LEDs through an HT16K33 driver.",
    [["I2C address", "0x70 to 0x73, set with the A0-A2 jumpers"], ["Supply", "3 to 5 V (the VCC pin)"],
     ["Matrix", "0.8 in 8x8 LED matrix, red"], ["Board", "20 x 28 x 4 mm, mounting holes 12 x 22 mm"]],
    ["Each backpack on one bus needs its own address: cut or solder the A0-A2 jumpers before you chain two.",
     "The VCC pin sets the logic level and the power: give it the same voltage as your microcontroller's logic.",
     "The matrix is multiplexed by the driver chip, so you do not need 16 pins; do not wire the matrix pins to the Uno."],
    [S("Adafruit product 870: Mini 8x8 LED Matrix w/I2C Backpack - Red", "https://www.adafruit.com/product/870",
       "I2C address range 0x70-0x73, dimensions, mounting holes"),
     S("Adafruit LED Backpacks guide pinouts", LEARN + "adafruit-led-backpack/pinouts",
       "SCL, SDA, GND and VCC meanings, default address 0x70, address jumpers"),
     S("Adafruit LED backpack Eagle file (Adafruit min8x8 backpack.brd)", GH + "Adafruit-LED-Backpacks",
       "board outline, holes, header pads and silkscreen labels")],
    {"SCL": ("sig_in", "I2C clock. The backpack is level-shifted, so 3 to 5 V logic works.", {}),
     "SDA": ("io", "I2C data, level-shifted on the backpack.", dict(drives_v=0)),
     "GND": ("gnd", "Ground, shared with the microcontroller.", {}),
     "VCC": ("power", "Power for the backpack, 3 to 5 V. Give it the same voltage as your microcontroller logic.", dict(accepts=[3.0, 5.0]))},
    [part("driver", "HT16K33 driver", "The HT16K33 chip: it scans the matrix for you and listens on I2C.")],
    {"driver": "main"}, ["I2C"],
    [dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA")],
    dict(title="Find the backpack on the I2C bus", fqbn="arduino:avr:uno", libraries=[]), "find_it",
    SCAN.format(name="mini 8x8 backpack", wiring_text="VCC -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA",
                expect="Expect 0x70 with the A0-A2 jumpers open."),
    camera=(18, 36, 34), colour=(0.02, 0.02, 0.025))


simple_board(
    "adafruit-quad-alpha-qt", "Adafruit-LED-Backpacks", "Adafruit 0.54 Alphanumeric STEMMA QT.brd", ["JP1"], "HT16K33",
    "Quad alphanumeric display with STEMMA QT backpack (Adafruit)", "display",
    "A four-digit 14-segment red alphanumeric display on an I2C backpack with STEMMA QT connectors, so it plugs into a Qwiic/STEMMA cable.",
    [["Display", "4 digits, 0.54 in, 14-segment, red"], ["I2C address", "0x70 default (learn guide)"],
     ["Connectors", "STEMMA QT / Qwiic"], ["Board", "backpack 28 x 51 x 4 mm"]],
    ["Do not connect VHi to a 3.3 V supply: the guide says the display then stays off.",
     "VHi is the 5 V supply for the 14-segment displays only; VIO powers the backpack logic.",
     "Set the address jumpers before you chain a second backpack on the same bus."],
    [S("Adafruit product 1911: Quad Alphanumeric Display - Red 0.54 Digits w/ I2C Backpack [STEMMA QT / Qwiic]",
       "https://www.adafruit.com/product/1911", "display type, dimensions, STEMMA QT format"),
     S("Adafruit LED Backpacks guide pinouts", LEARN + "adafruit-led-backpack/pinouts",
       "SCL, SDA, GND, VIO and VHi meanings, default address 0x70"),
     S("Adafruit alphanumeric backpack Eagle file (Adafruit 0.54 Alphanumeric STEMMA QT.brd)", GH + "Adafruit-LED-Backpacks",
       "board outline, holes, header pads and silkscreen labels")],
    {"SCL": ("sig_in", "I2C clock. The backpack is level-shifted, so 3 to 5 V logic works.", {}),
     "SDA": ("io", "I2C data, level-shifted on the backpack.", dict(drives_v=0)),
     "GND": ("gnd", "Ground, shared with the microcontroller.", {}),
     "VIO": ("power", "Power for the backpack logic, 3 to 5 V. Give it the same voltage as your microcontroller logic.", dict(accepts=[3.0, 5.0])),
     "VHi": ("power", "5 V input for the 14-segment displays only. Do not connect it to 3.3 V: the display then stays off.", dict(accepts=[4.5, 5.5]))},
    [part("driver", "HT16K33 driver", "The HT16K33 chip: it drives the four 14-segment digits and listens on I2C.")],
    {"driver": "main"}, ["I2C"],
    [dict(pin="VIO", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
     dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA")],
    dict(title="Find the backpack on the I2C bus", fqbn="arduino:avr:uno", libraries=[]), "find_it",
    SCAN.format(name="quad alphanumeric backpack", wiring_text="VIO -> 5V, GND -> GND, SCL -> SCL, SDA -> SDA",
                expect="Expect 0x70."),
    camera=(18, 36, 34))

print("adaboards batch 1 written")
