"""Batch: Adafruit sensor and module breakouts that the first Adafruit pass skipped (adafruit-retry group, part 1).

Why they were skipped: tools/eagle.py could not match every header pad to a silkscreen label (label_match False).
Here each label was read from the board file by position (the text sitting beside one pad, within 0.7 mm along
the header and 0.8 to 2.6 mm off it; a chip-name title or a single-letter axis mark does not count) and then
checked against the learn.adafruit.com pinout page. The labels are written out below, pad by pad, so the
generator does not depend on the automatic matcher.

Pads whose label the guide does not name (or that the board marks as mechanical) are drawn but are not listed
as pins. A board is not listed here when its labels disagree with its guide.

    python batch_adaretry_1.py <folder that holds the adafruit brd/ and brd2/ trees>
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
PRODUCT = "https://www.adafruit.com/product/"


def pid_of(label):
    """Pin id from a silkscreen label. Electrode numbers become E0..E11."""
    s = label.strip()
    if s.isdigit():
        return "E" + s
    s = s.replace("+", "P").replace("-", "M")
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")
    return s


# ----------------------------------------------------------------- geometry
def read_rows(rel, fname, rows_spec, main_el):
    """rows_spec: [(element name, {pad name: silkscreen label})]. Pads not in the dict are drawn only."""
    d = eagle.read(str(BRD / rel / fname))
    els = {e["name"]: e for e in d["elements"]}
    main = els[main_el]
    assert any(q["drill"] == 0 for q in main["pads"]), f"{fname}: {main_el} is not a surface-mount part"
    rows, seen, labelled = [], set(), set()
    for el_name, labels in rows_spec:
        e = els[el_name]
        th = [q for q in e["pads"] if q["drill"] > 0]
        names = {q["name"] for q in th}
        assert set(labels) <= names, f"{fname} {el_name}: labels for missing pads {set(labels) - names}"
        xs, ys = [q["x"] for q in th], [q["y"] for q in th]
        horiz = (max(xs) - min(xs)) >= (max(ys) - min(ys))
        edge = sum(ys if horiz else xs) / len(th)
        pins = []
        for q in sorted(th, key=lambda q: int(q["name"]) if q["name"].isdigit() else 0):
            if q["name"] not in labels:
                continue
            i = pid_of(labels[q["name"]])
            while i in seen:
                i += "_2"
            seen.add(i)
            labelled.add((round(q["x"], 2), round(q["y"], 2)))
            pins.append(dict(x=q["x"], y=q["y"], id=i, label=labels[q["name"]]))
        rows.append(dict(horiz=horiz, out=-1 if edge < 0 else 1, pins=pins))
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    other = []
    for e in d["elements"]:
        for q in e["pads"]:
            key = (round(q["x"], 2), round(q["y"], 2))
            if q["drill"] > 0 and key not in labelled and (round(q["x"], 1), round(q["y"], 1)) not in hole_xy \
                    and q["drill"] < 2.0:
                other.append((q["x"], q["y"]))
    smd = []
    for e in d["elements"]:
        if e.get("bottom") or not e["pads"] or any(q["drill"] for q in e["pads"]):
            continue
        smd.append(dict(name=e["name"], value=e["value"] or "", package=e["package"] or "",
                        pads=[dict(x=q["x"], y=q["y"], dx=q.get("dx", 0.6), dy=q.get("dy", 0.6)) for q in e["pads"]]))
    names = {e["name"] for e in smd}
    g = dict(width=d["width"], height=d["height"], holes=d["holes"], headers=rows, other_th=other, smd=smd, main=main_el)
    return g, names


# ----------------------------------------------------------------- build.py helper (copied from batch_adaboards_1.py)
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

def wiring_for(spec):
    """Uno wiring for an I2C part: its supply pin (the one that accepts a range), GND, SCL and SDA."""
    supply = next(pid for pid, v in spec.items() if v[0] == "power" and "accepts" in v[2])
    assert "GND" in spec, "every I2C part here names its ground pin GND"
    w = [dict(pin=supply, to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
         dict(pin="SCL", to=f"{UNO}:SCL"), dict(pin="SDA", to=f"{UNO}:SDA")]
    return w


def sensor(cid, *, repo, brd, rel, name, category, summary, interfaces, main, rows, spec, parts, parts_at,
           specs, gotchas, sources, expect, product=None, learn=None, wiring=True, note="", title="Find it on the I2C bus",
           colour=(0.02, 0.02, 0.025), camera=(18, 36, 34)):
    g, _ = read_rows(rel.split("/")[-1], f"{cid}.brd", rows, main)   # local copies are named by part id
    pins_all = [h for r in g["headers"] for h in r["pins"]]
    ids = {h["id"] for h in pins_all}
    assert ids == set(spec), f"{cid}: pin ids {sorted(ids)} do not match the written pin list {sorted(spec)}"
    for pid, ename in parts_at.items():
        assert ename in {e["name"] for e in g["smd"]}, f"{cid}: part element {ename} not found"
    anchored = set(spec)
    build = build_text(f"{name}. Units: mm. Outline, holes, header pads with their silkscreen labels and the chip and "
                       f"connector positions come from Adafruit's Eagle file {brd} in {repo}. Chips are simplified "
                       f"boxes. Header pins are drawn fitted." + note,
                       g, colour, parts_at, anchored)
    pins = [pin(h["id"], h["label"], spec[h["id"]][0], spec[h["id"]][1], [], **spec[h["id"]][2]) for h in pins_all]
    # keep the order of the header, then the rest
    pins.sort(key=lambda p: [h["id"] for h in pins_all].index(p["id"]))
    srcs = list(sources)
    if product:
        srcs.insert(0, S(f"Adafruit product {product}", PRODUCT + str(product), "specifications and the I2C address range on the product page"))
    if learn and learn not in {s["url"] for s in srcs}:
        slug = [s for s in learn.split("/") if s][-1]
        slug = [s for s in learn.split("/") if s][-2] if slug == "pinouts" else slug
        srcs.insert(0, S(f"Adafruit learn guide: {slug}", learn, "pin names and their descriptions (the pinout page)"))
    srcs.append(S(f"Adafruit PCB files: {repo}", GH + repo, f"board outline, holes, header pads and their labels from {brd}"))
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), specs=specs, pins=pins,
                parts=parts, gotchas=gotchas, sources=srcs, camera=list(camera),
                model_notes=(f"Board outline, mounting holes, header pads and their silkscreen labels are exact, from "
                             f"{brd} in {GH}{repo}. The labels were read pad by pad from that file and match the pin names "
                             f"in the Adafruit guide. Chips and connectors are simplified boxes sized to their pads. "
                             f"Pads without a listed pin are drawn only." + note),
                code=dict(title=title, fqbn="arduino:avr:uno", libraries=[]))
    w = wiring_for(spec) if wiring else []
    if w:
        data["wiring"] = w
    wt = ", ".join(f"{x['pin']} -> {x['to'].split(':')[1]}" for x in w)
    sketch = SCAN.format(name=name.split(" (")[0], wiring_text=wt, expect=expect)
    emit(cid, build, data, "find_it", sketch)


# ----------------------------------------------------------------- shared texts
def VIN(lo, hi):
    return ("power", "Power in. Give it the same voltage as your microcontroller's logic, e.g. 5 V for an Uno.", dict(accepts=[lo, hi]))


GND = ("gnd", "Ground, shared with your microcontroller.", {})
SCL = ("sig_in", "I2C clock. The breakout has its own pull-up on this line.", {})
SDA = ("io", "I2C data. The breakout has its own pull-up on this line.", dict(drives_v=0))
THREE_V = ("power", "3.3 V output from the onboard regulator, up to about 100 mA, for other 3.3 V parts.", dict(volts=3.3))


# ----------------------------------------------------------------- ADS1015 / ADS1115
ADS_ROWS = [("JP2", {"1": "VIN", "2": "GND", "3": "SCL", "4": "SDA", "5": "ADDR", "6": "ALRT"}),
            ("JP1", {"2": "A3", "3": "A2", "4": "A1", "5": "A0"})]
ADS_SPEC = {
    "VIN": ("power", "Power in, 2 V to 5 V. Give it the same voltage as your microcontroller's logic.", dict(accepts=[2.0, 5.0])),
    "GND": GND,
    "SCL": ("sig_in", "I2C clock. The guide says it has a 10K pull-up to VIN.", {}),
    "SDA": ("io", "I2C data. The guide says it has a 10K pull-up to VIN.", dict(drives_v=0)),
    "ADDR": ("ctl", "Address select pin. Tie it to GND, VIN, SDA or SCL to pick one of four I2C addresses (0x48 to 0x4B).", {}),
    "ALRT": ("sig_out", "Comparator output or conversion-ready signal. It can be used as an interrupt line instead of polling.", dict(drives_v="vcc")),
    "A0": ("analog", "ADC input, channel 0. The board has four single-ended inputs (or two differential pairs).", {}),
    "A1": ("analog", "ADC input, channel 1.", {}),
    "A2": ("analog", "ADC input, channel 2.", {}),
    "A3": ("analog", "ADC input, channel 3.", {}),
}
ADS_GOTCHAS = [
    "A+ and A- are outputs, not inputs: the guide says they carry the ADC's own supply and ground through ferrites. Do not drive them.",
    "The board has four single-ended inputs or two differential pairs: choose the pair you want in your code.",
    "ADDR and the A0 solder jumper both set the address: check the guide's table before you chain two boards.",
]
ADS_SPECS = [["Supply", "2.0 V to 5.5 V (chip), 2 V to 5 V on VIN per the guide"], ["Inputs", "four single-ended or two differential"],
             ["I2C address", "0x48 to 0x4B, set by ADDR and the A0 jumper"], ["Board", "25.4 x 17.8 mm"]]
ADS_SRC = [S("Adafruit guide: 4-channel ADC breakouts pinouts", LEARN + "adafruit-4-channel-adc-breakouts/pinouts",
             "pin names (VIN, GND, SCL, SDA, ADDR, ALRT, A0-A3, A+, A-), VIN range 2 V to 5 V, address jumper")]

sensor("ads1015", repo="ADS1X15-Breakout-Board-PCBs", brd="Adafruit ADS1015 ADC STEMMA QT.brd", rel="adafruit/brd",
       name="ADS1015 12-bit ADC (Adafruit)", category="module",
       summary="A four-channel 12-bit analog-to-digital converter on I2C, with a programmable gain amplifier, for reading "
               "sensors that give a voltage into a microcontroller that has no good ADC of its own.",
       interfaces=["I2C"], main="U1", rows=ADS_ROWS, spec=ADS_SPEC,
       parts=[part("adc", "ADS1015 ADC", "The ADS1015 chip: four analog inputs, a 12-bit converter and a programmable gain amplifier, talking over I2C."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"adc": "U1", "qt": "CONN3"}, specs=ADS_SPECS + [["Resolution", "12-bit"]],
       gotchas=ADS_GOTCHAS, sources=ADS_SRC, expect="Expect 0x48 with ADDR and the A0 jumper at their defaults.",
       product=1083, learn=LEARN + "adafruit-4-channel-adc-breakouts/pinouts")

sensor("ads1115", repo="ADS1X15-Breakout-Board-PCBs", brd="Adafruit ADS1115 ADC STEMMA QT.brd", rel="adafruit/brd",
       name="ADS1115 16-bit ADC (Adafruit)", category="module",
       summary="A four-channel 16-bit analog-to-digital converter on I2C with a programmable gain amplifier: the finer version of the ADS1015.",
       interfaces=["I2C"], main="U1", rows=ADS_ROWS, spec=ADS_SPEC,
       parts=[part("adc", "ADS1115 ADC", "The ADS1115 chip: four analog inputs, a 16-bit converter and a programmable gain amplifier, talking over I2C."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"adc": "U1", "qt": "CONN3"}, specs=ADS_SPECS[:2] + [["Resolution", "16-bit"], ["Sample rate", "8 to 860 samples per second (product page)"]] + ADS_SPECS[2:],
       gotchas=ADS_GOTCHAS, sources=ADS_SRC, expect="Expect 0x48 with ADDR and the A0 jumper at their defaults.",
       product=1085, learn=LEARN + "adafruit-4-channel-adc-breakouts/pinouts")


# ----------------------------------------------------------------- MCP4728
sensor("mcp4728", repo="Adafruit-MCP4728-PCB", brd="Adafruit MCP4728.brd", rel="adafruit/brd2", name="MCP4728 quad DAC (Adafruit)",
       category="output",
       summary="A four-channel 12-bit digital-to-analog converter on I2C with EEPROM: it holds four output voltages, set from the microcontroller.",
       interfaces=["I2C"], main="IC1",
       rows=[("JP1", {"1": "VCC", "2": "GND", "3": "SCL", "4": "SDA", "5": "LDAC", "6": "RDY"}),
             ("JP2", {"1": "GND", "2": "VA", "3": "VB", "4": "VC", "5": "VD", "6": "VCC"})],
       spec={
           "VCC": ("power", "Power in. The guide says it handles both 3.3 V logic boards and 5 V boards.", dict(accepts=[3.3, 5.0])),
           "VCC_2": ("power", "Second Vcc pad on the other header: the same supply as Vcc.", dict(accepts=[3.3, 5.0])),
           "GND": GND, "GND_2": ("gnd", "Ground, the same net as the other GND pad.", {}),
           "SCL": ("sig_in", "I2C clock. It works with 3 to 5 V logic and has a 10K pull-up on the board.", {}),
           "SDA": ("io", "I2C data. It works with 3 to 5 V logic and has a 10K pull-up on the board.", dict(drives_v=0)),
           "LDAC": ("sig_in", "Output latch. It latches the new channel values into the outputs when used.", {}),
           "RDY": ("sig_out", "Ready pin. The DAC drives it low while it writes its EEPROM and high when the write is done.", dict(drives_v="vcc")),
           "VA": ("analog", "DAC output, channel A.", {}), "VB": ("analog", "DAC output, channel B.", {}),
           "VC": ("analog", "DAC output, channel C.", {}), "VD": ("analog", "DAC output, channel D.", {}),
       },
       parts=[part("dac", "MCP4728 DAC", "The MCP4728 chip: four 12-bit DAC channels with an EEPROM that remembers their settings."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"dac": "IC1", "qt": "CONN3"},
       specs=[["Channels", "4 x 12-bit DAC outputs (VA to VD)"], ["Interface", "I2C"], ["Supply", "3.3 V or 5 V logic boards (per the guide)"],
              ["Default address", "0x60 (MCP4728); 0x64 on the MCP4728A4 version (per the guide)"]],
       gotchas=["Check which chip you have: the guide says some boards carry the MCP4728A4, whose default address is 0x64, not 0x60.",
                "RDY goes low while the EEPROM is being written. Do not send new values during that time.",
                "The two Vcc pads and the two GND pads are the same nets: either header works."],
       sources=[S("Adafruit guide: MCP4728 quad DAC pinouts", LEARN + "adafruit-mcp4728-i2c-quad-dac/pinouts",
                  "pin names (Vcc, GND, SCL, SDA, LDAC, RDY, VA-VD), the 3.3 V and 5 V statement, default addresses")],
       product=4470, expect="Expect 0x60 (MCP4728) or 0x64 (MCP4728A4), as the guide describes.",
       learn=LEARN + "adafruit-mcp4728-i2c-quad-dac/pinouts")


# ----------------------------------------------------------------- MPR121
sensor("mpr121", repo="Adafruit-MPR121-PCB", brd="Adafruit MPR121Q QT.brd", rel="adafruit/brd", name="MPR121 12-key touch sensor (Adafruit)",
       category="sensor",
       summary="A 12-key capacitive touch sensor on I2C: each electrode is a pad, wire or foil that reacts when touched, with no moving parts.",
       interfaces=["I2C"], main="U1",
       rows=[("JP2", {"1": "VIN", "2": "3Vo", "3": "GND", "4": "SCL", "5": "SDA", "6": "INT", "7": "ADDR"}),
             ("JP1", {"1": "11", "2": "10", "3": "9", "4": "8", "5": "7", "6": "6", "7": "5", "8": "4", "9": "3",
                      "10": "2", "11": "1", "12": "0", "13": "GND"})],
       spec={
           "VIN": VIN(3.0, 5.0), "3Vo": THREE_V, "GND": GND,
           "GND_2": ("gnd", "Ground on the electrode header. It is ground, not a touch input.", {}),
           "SCL": SCL, "SDA": SDA,
           "INT": ("sig_out", "Interrupt request. Pulled up to 3.3 V on the breakout; it goes low when a touch changes, until the data is read.", dict(drives_v=3.3)),
           "ADDR": ("ctl", "Address select. Tied to GND (the default) it gives 0x5A. Tie it to 3Vo, SDA or SCL for 0x5B, 0x5C or 0x5D.", {}),
           **{f"E{n}": ("analog", f"Touch electrode {n}. Connect a pad, wire or foil here; the chip senses the change in capacitance when it is touched.", {})
              for n in range(12)},
       },
       parts=[part("chip", "MPR121 touch chip", "The MPR121 chip: it does the capacitive sensing and filtering for all 12 electrodes."),
              part("reg", "3.3 V regulator", "Lets the board run from 3 to 5 V; the chip itself needs 3.3 V."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"chip": "U1", "reg": "U2", "qt": "CONN3"},
       specs=[["Keys", "12 electrodes (0 to 11)"], ["Interface", "I2C, with INT and an ADDR pin"], ["Supply", "3 to 5 V into VIN"],
              ["I2C address", "0x5A to 0x5D, set by ADDR"]],
       gotchas=["The pin order on the original board is different from the STEMMA QT version: check the board you have.",
                "INT is called IRQ on the original version. It is pulled high, so it idles high.",
                "Electrode GND is ground. Do not wire a touch pad to it."],
       sources=[S("Adafruit guide: MPR121 12-key capacitive touch sensor pinouts", LEARN + "adafruit-mpr121-12-key-capacitive-touch-sensor-breakout-tutorial/pinouts",
                  "power pins, I2C, ADDR address table, INT/IRQ names, the original-board pin-order note")],
       product=1982, expect="Expect 0x5A with ADDR tied to GND (the default).",
       note=" The guide's text does not name the electrode pins: the electrode numbers 0 to 11 come from the board file.",
       learn=LEARN + "adafruit-mpr121-12-key-capacitive-touch-sensor-breakout-tutorial/pinouts")


# ----------------------------------------------------------------- ICM-20948
sensor("icm20948", repo="Adafruit-ICM20948-PCB", brd="Adafruit ICM20948.brd", rel="adafruit/brd", name="ICM-20948 9-DoF IMU (Adafruit)",
       category="sensor",
       summary="A nine-axis motion sensor (accelerometer, gyroscope and compass) on I2C or SPI, for measuring tilt, turns and heading.",
       interfaces=["I2C", "SPI"], main="U$21",
       rows=[("JP1", {"1": "VIN", "2": "1V8", "3": "GND", "4": "SCL", "5": "SDA", "6": "INT"}),
             ("JP3", {"1": "CS", "2": "SDO", "4": "AC", "5": "AD", "6": "FS"})],
       spec={
           "VIN": VIN(3.0, 5.0),
           "1V8": ("power", "1.8 V output from the onboard regulator, up to about 100 mA.", dict(volts=1.8)),
           "GND": GND,
           "SCL": ("sig_in", "I2C clock. Level shifted, so 3 to 5 V logic works. In SPI mode this pin is the clock (SCK).", {}),
           "SDA": ("io", "I2C data. Level shifted, with a 10K pull-up. In SPI mode this pin is data into the chip (MOSI).", dict(drives_v=0)),
           "INT": ("sig_out", "Primary interrupt. You can set it to pull low or high when a condition is met, such as new data.", dict(drives_v="vcc")),
           "CS": ("sig_in", "SPI chip select: drop it low to start an SPI transaction.", {}),
           "SDO": ("sig_out", "SPI data out, from the sensor to your microcontroller (MISO). Not used for I2C.", dict(drives_v="vcc")),
           "AC": ("io", "Auxiliary I2C clock, for advanced use. 1.8 V logic only.", dict(drives_v=1.8)),
           "AD": ("io", "Auxiliary I2C data, for advanced use. 1.8 V logic only.", dict(drives_v=1.8)),
           "FS": ("sig_in", "External frame sync input, for advanced use. 1.8 V logic only.", {}),
       },
       parts=[part("imu", "ICM-20948 chip", "The ICM-20948 chip: accelerometer, gyroscope and compass in one package, with its own digital motion processor."),
              part("reg", "1.8 V regulator", "Makes the 1.8 V the sensor core needs from VIN."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"imu": "U$21", "reg": "U1", "qt": "CONN3"},
       specs=[["Sensors", "accelerometer, gyroscope and 3-axis compass"], ["Ranges", "gyro +/-250 to 2000 dps; accel +/-2 to 16 g; compass to +/-4900 uT (product page)"],
              ["Interface", "I2C (400 kHz fast mode) or SPI (7 MHz)"], ["Supply", "3 to 5 V into VIN"]],
       gotchas=["AC, AD and FS are 1.8 V logic only. Do not connect 3.3 V or 5 V signals to them.",
                "The SDO/ADR jumper on the back changes the I2C address from 0x69 to 0x68 when it is closed.",
                "SCL and SDA change their job in SPI mode: check which interface you chose before you wire it."],
       sources=[S("Adafruit guide: ICM-20948 9-DoF IMU pinouts", LEARN + "adafruit-tdk-invensense-icm-20948-9-dof-imu/pinouts",
                  "power pins (VIN 3-5 V, 1V8 output), I2C and SPI pin roles, SDO/ADR jumper, AC/AD/FS 1.8 V note, INT")],
       product=4554, expect="Expect 0x69 (0x68 with the SDO/ADR jumper closed).",
       learn=LEARN + "adafruit-tdk-invensense-icm-20948-9-dof-imu/pinouts",
       note=" Pad 3 of the second header is marked G on the silkscreen; the guide does not name it, so it is drawn and not listed.")


# ----------------------------------------------------------------- LIS2MDL
sensor("lis2mdl", repo="Adafruit-LIS2MDL-PCB", brd="Adafruit LIS2MDL.brd", rel="adafruit/brd2", name="LIS2MDL magnetometer (Adafruit)",
       category="sensor",
       summary="A three-axis magnetometer (compass chip) on I2C or SPI, for finding the direction of a magnetic field.",
       interfaces=["I2C", "SPI"], main="IC1",
       rows=[("JP1", {"1": "VIN", "2": "3vo", "3": "GND", "4": "SCL", "5": "SDA", "6": "SDO", "7": "CS"})],
       spec={
           "VIN": VIN(3.0, 5.0), "3vo": THREE_V, "GND": GND, "SCL": SCL, "SDA": SDA,
           "SDO": ("sig_out", "SPI data out from the sensor (MISO). Not used for I2C.", dict(drives_v="vcc")),
           "CS": ("sig_in", "SPI chip select: drop it low to start an SPI transaction.", {}),
       },
       parts=[part("mag", "LIS2MDL chip", "The LIS2MDL chip: a three-axis magnetic sensor with a 16-bit output."),
              part("reg", "3.3 V regulator", "Lets the board run from 3 to 5 V; the chip itself needs 3.3 V."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"mag": "IC1", "reg": "U2", "qt": "CONN3"},
       specs=[["Range", "+/-50 gauss full scale (product page)"], ["Resolution", "16-bit"], ["Update rate", "up to 150 Hz"],
              ["I2C address", "0x1E, fixed"]],
       gotchas=["The I2C address is fixed at 0x1E: two of these on one bus need a multiplexer or a different sensor.",
                "The SCL, SDA and SDO pins take on the SPI roles (clock, data in, data out) when you use SPI.",
                "SDO and CS are only used for SPI: leave them unconnected when you use I2C."],
       sources=[S("Adafruit guide: LIS2MDL triple-axis magnetometer", LEARN + "adafruit-lis2mdl-triple-axis-magnetometer/pinouts",
                  "pin names (VIN, 3vo, GND, SCL, SDA, SDO, CS), I2C and SPI roles of each pin")],
       product=4488, expect="Expect 0x1E: the chip has a fixed address.",
       learn=LEARN + "adafruit-lis2mdl-triple-axis-magnetometer/pinouts")


# ----------------------------------------------------------------- LC709203F
sensor("lc709203f", repo="Adafruit-LC709203F-PCB", brd="Adafruit LC709203F LiPoly LiIon Fuel Gauge and Battery Monitor.brd",
       rel="adafruit/brd", name="LC709203F battery fuel gauge (Adafruit)", category="module",
       summary="A LiPo and Li-ion fuel gauge on I2C: it reads the battery's charge level and temperature, and it runs from the battery itself.",
       interfaces=["I2C"], main="IC1",
       rows=[("JP1", {"1": "VIN", "2": "GND", "3": "SCL", "4": "SDA", "5": "INT", "6": "Therm"})],
       spec={
           "VIN": VIN(3.0, 5.0), "GND": GND, "SCL": SCL, "SDA": SDA,
           "INT": ("sig_out", "Interrupt out. It pulls low when the voltage or percentage drops below a threshold. Pulled up to VIN with a 10K resistor.", dict(drives_v="vcc")),
           "Therm": ("analog", "Battery thermistor input. Connect a 10K thermistor from here to GND if your battery pack has one.", {}),
       },
       parts=[part("gauge", "LC709203F fuel gauge", "The LC709203F chip: it estimates how full the battery is and reads its temperature."),
              part("batt", "JST PH battery ports", "Two identical 2-pin JST PH ports for a LiPo cell. Connect the battery to one and the load or charger to the other."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"gauge": "IC1", "batt": "X1", "qt": "CONN3"},
       specs=[["Chip", "LC709203F, fuel gauge"], ["Power", "from the battery (the guide says VIN does not power it)"],
              ["Battery ports", "two JST PH 2-pin, equivalent"], ["Interface", "I2C with INT and Therm pins"]],
       gotchas=["The chip is powered by the battery, not by VIN. With no battery, or a flat one, it does not answer I2C at all.",
                "The two JST PH ports are electrically the same. Watch battery polarity unless the battery is an Adafruit one.",
                "The LED on the board draws battery power; cut the LED trace on the back to save power."],
       sources=[S("Adafruit guide: LC709203F LiPoly/LiIon fuel gauge pinouts", "https://learn.adafruit.com/adafruit-lc709203f-lipo-lipoly-battery-monitor/pinouts",
                  "pin names and roles (VIN, GND, SCL, SDA, INT, Therm), battery-powered note, JST ports, LED trace")],
       expect="The chip answers only when a battery is connected; with no battery, the scan finds nothing.",
       learn="https://learn.adafruit.com/adafruit-lc709203f-lipo-lipoly-battery-monitor/pinouts", product=4712)


# ----------------------------------------------------------------- MAX17048
sensor("max17048", repo="Adafruit-MAX17048-PCB", brd="Adafruit-MAX17048-STEMMA.brd", rel="adafruit/brd", name="MAX17048 battery fuel gauge (Adafruit)",
       category="module",
       summary="A LiPo and Li-ion fuel gauge on I2C that reports the battery's charge percentage and voltage, and runs from the battery.",
       interfaces=["I2C"], main="X3",
       rows=[("JP1", {"1": "VIN", "2": "GND", "3": "SCL", "4": "SDA", "5": "INT", "6": "QStart"})],
       spec={
           "VIN": VIN(3.0, 5.0), "GND": GND, "SCL": SCL, "SDA": SDA,
           "INT": ("sig_out", "Interrupt out. It pulls low when the voltage or percentage drops below a threshold. Pulled up to VIN with a 10K resistor.", dict(drives_v="vcc")),
           "QStart": ("sig_in", "Quick-start input. It resets the MAX17048 through hardware.", {}),
       },
       parts=[part("gauge", "MAX17048 fuel gauge", "The MAX17048 chip: it estimates the charge left in a single-cell battery from its voltage."),
              part("batt", "JST PH battery ports", "Two identical 2-pin JST PH ports for a LiPo cell. Connect the battery to one and the load or charger to the other."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"gauge": "X3", "batt": "X1", "qt": "CONN3"},
       specs=[["Chip", "MAX17048, fuel gauge"], ["Default address", "0x36"], ["Battery ports", "two JST PH 2-pin, equivalent"],
              ["Interface", "I2C with INT and QStart pins"]],
       gotchas=["The chip is powered by the battery, not by VIN: with no battery, or a flat one, it does not answer I2C.",
                "The default I2C address is 0x36 (guide).",
                "Watch battery polarity on the JST ports unless the battery is an Adafruit one."],
       sources=[S("Adafruit guide: MAX17048 LiPoly/LiIon fuel gauge pinouts", LEARN + "adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor",
                  "pin names and roles (VIN, GND, SCL, SDA, INT, QStart), battery-powered note, default address 0x36")],
       expect="Expect 0x36 (the default). With no battery connected the scan finds nothing.",
       learn=LEARN + "adafruit-max17048-lipoly-liion-fuel-gauge-and-battery-monitor", product=5580,
       note=" The two-pad header beside the chip is not listed: the guide does not say which pad is Bat.")


# ----------------------------------------------------------------- MMC5603
sensor("mmc5603", repo="Adafruit-MMC5603-PCB", brd="MMC56x3 rev A.brd", rel="adafruit/brd", name="MMC5603 magnetometer (Adafruit)",
       category="sensor",
       summary="A three-axis magnetometer (compass chip) on I2C, with a STEMMA QT connector.",
       interfaces=["I2C"], main="X1",
       rows=[("JP2", {"1": "VIN", "2": "3vo", "3": "GND", "4": "SCL", "5": "SDA"})],
       spec={"VIN": VIN(3.0, 5.0), "3vo": THREE_V, "GND": GND, "SCL": SCL, "SDA": SDA},
       parts=[part("mag", "MMC5603 chip", "The MMC5603 chip: a three-axis magnetic sensor in a tiny wafer-level package."),
              part("reg", "3.3 V regulator", "Lets the board run from 3 to 5 V; the chip needs 3.3 V."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"mag": "X1", "reg": "U2", "qt": "CONN3"},
       specs=[["Interface", "I2C"], ["Supply", "3 to 5 V into VIN"], ["I2C address", "0x30 (default, per the guide)"]],
       gotchas=["The default I2C address is 0x30 (guide).",
                "The STEMMA QT cable carries power and I2C, so the board needs no soldering to connect."],
       sources=[S("Adafruit guide: MMC5603 triple-axis magnetometer pinouts", LEARN + "adafruit-mmc5603-triple-axis-magnetometer/pinouts",
                  "pin names and power range (VIN 3-5 V, 3vo, GND, SCL, SDA), default address 0x30")],
       product=5579, expect="Expect 0x30 (the default).",
       learn=LEARN + "adafruit-mmc5603-triple-axis-magnetometer/pinouts")


# ----------------------------------------------------------------- TLV493D
sensor("tlv493d", repo="Adafruit-TLV493D-PCB", brd="Adafruit_TLV493D.brd", rel="adafruit/brd", name="TLV493D magnetometer (Adafruit)",
       category="sensor",
       summary="A three-axis magnetic field sensor on I2C, in a small surface-mount chip, with a STEMMA QT connector.",
       interfaces=["I2C"], main="IC1",
       rows=[("JP2", {"1": "VIN", "2": "3Vo", "3": "GND", "4": "SCL", "5": "SDA"})],
       spec={"VIN": VIN(3.0, 5.0), "3Vo": THREE_V, "GND": GND, "SCL": SCL, "SDA": SDA},
       parts=[part("mag", "TLV493D chip", "The TLV493D chip: a three-axis Hall-effect magnetic sensor."),
              part("reg", "3.3 V regulator", "Lets the board run from 3 to 5 V; the chip itself uses 3.3 V."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"mag": "IC1", "reg": "U2", "qt": "CONN3"},
       specs=[["Interface", "I2C"], ["Supply", "3 to 5 V into VIN; the sensor chip uses 3.3 V"], ["Sensing", "three axes (X, Y, Z)"]],
       gotchas=["The chip uses 3.3 V, and the regulator makes it from VIN, so a 5 V board is fine.",
                "The guide does not list the I2C address, so the scan is the only check on it.",
                "The STEMMA QT cable carries power and I2C, so the board needs no soldering to connect."],
       sources=[S("Adafruit guide: TLV493D triple-axis magnetometer pinouts", LEARN + "adafruit-tlv493-triple-axis-magnetometer/pinouts",
                  "pin names (Vin, 3Vo, GND, SCL, SDA), the 3.3 V chip and 3-5 V input statement")],
       product=4366, expect="Prints whatever address the sensor answers on.",
       learn=LEARN + "adafruit-tlv493-triple-axis-magnetometer/pinouts")


# ----------------------------------------------------------------- VEML7700
sensor("veml7700", repo="Adafruit-VEML7700-PCB", brd="Adafruit VEML7700 STEMMA QT.brd", rel="adafruit/brd", name="VEML7700 lux sensor (Adafruit)",
       category="sensor",
       summary="An ambient light sensor on I2C that reports brightness in lux: useful for dimming a display or telling day from night.",
       interfaces=["I2C"], main="IC1",
       rows=[("JP2", {"1": "VIN", "2": "3Vo", "3": "GND", "4": "SCL", "5": "SDA"})],
       spec={"VIN": VIN(3.0, 5.0), "3Vo": THREE_V, "GND": GND, "SCL": SCL, "SDA": SDA},
       parts=[part("lux", "VEML7700 chip", "The VEML7700 chip: a 16-bit ambient light sensor with a lux output over I2C."),
              part("reg", "3.3 V regulator", "Lets the board run from 3 to 5 V; the chip itself uses 3.3 V."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"lux": "IC1", "reg": "U2", "qt": "CONN3"},
       specs=[["Measures", "ambient light in lux"], ["Interface", "I2C"], ["Supply", "3 to 5 V into VIN"]],
       gotchas=["The power LED draws a little current; cut the LED jumper on the back to turn it off.",
                "It is a lux (brightness) sensor: it does not report colour.",
                "The STEMMA QT cable carries power and I2C, so the board needs no soldering to connect."],
       sources=[S("Adafruit guide: VEML7700 pinouts", LEARN + "adafruit-veml7700",
                  "pin names (Vin, 3Vo, GND, SCL, SDA), power range, power LED and LED jumper")],
       product=4162, expect="Prints whatever address the sensor answers on.",
       learn=LEARN + "adafruit-veml7700")


# ----------------------------------------------------------------- DS3502
sensor("ds3502", repo="Adafruit-DS3502-PCB", brd="Adafruit DS3502.brd", rel="adafruit/brd2", name="DS3502 digital potentiometer (Adafruit)",
       category="ic",
       summary="A 10K digital potentiometer on I2C: the I2C master sets the wiper position, so a microcontroller can turn a 'knob' with code.",
       interfaces=["I2C"], main="U$1",
       rows=[("JP2", {"1": "Vcc", "2": "GND", "3": "SCL", "4": "SDA", "5": "A0", "6": "A1"}),
             ("JP1", {"1": "RL", "2": "RW", "3": "RH", "4": "V+"})],
       spec={
           "Vcc": ("power", "Power in, 2.7 V to 5.5 V. Give it the same voltage as your microcontroller's logic.", dict(accepts=[2.7, 5.5])),
           "GND": GND,
           "SCL": ("sig_in", "I2C clock. The logic level is the same as Vcc, and the board has a 10K pull-up.", {}),
           "SDA": ("io", "I2C data. The logic level is the same as Vcc, and the board has a 10K pull-up.", dict(drives_v=0)),
           "A0": ("ctl", "Address select, lowest bit: a 1 when tied to Vcc. It has a pull-down resistor on the board.", {}),
           "A1": ("ctl", "Address select, middle bit: a 2 when tied to Vcc. It has a pull-down resistor on the board.", {}),
           "RL": ("analog", "Low end of the potentiometer. Often connected to ground.", {}),
           "RW": ("analog", "Wiper: the tap whose position you set over I2C. Its resistance to RL and RH changes as you write to it.", {}),
           "RH": ("analog", "High end of the potentiometer. Often connected to your high-voltage source.", {}),
           "VP": ("analog", "Wiper bias pin, for the MOSFET gates. If RH is above Vcc, V+ must be at the same voltage or higher than RH.", {}),
       },
       parts=[part("pot", "DS3502 digital potentiometer", "The DS3502 chip: a 10K potentiometer whose wiper an I2C command moves.")],
       parts_at={"pot": "U$1"},
       specs=[["Resistance", "10K potentiometer (product name)"], ["Supply", "2.7 V to 5.5 V"], ["Interface", "I2C"],
              ["Default address", "0x28"]],
       gotchas=["Do not raise RH above Vcc unless V+ is raised to match: the guide says the chip's gates need that bias.",
                "The default address is 0x28. Two DS3502 boards on one bus need A0 or A1 tied high to change it."],
       sources=[S("Adafruit guide: DS3502 I2C digital potentiometer pinouts", LEARN + "ds3502-i2c-potentiometer/pinouts",
                  "pin names and roles (Vcc, GND, SCL, SDA, A0, A1, RL, RW, RH, V+), 2.7-5.5 V range, default address 0x28")],
       product=4286, expect="Expect 0x28 with A0 and A1 not tied high (the default).",
       learn=LEARN + "ds3502-i2c-potentiometer/pinouts")


# ----------------------------------------------------------------- AMG8833
sensor("amg8833", repo="Adafruit-AMG8833-Breakout-PCB", brd="Adafruit AMG8833.brd", rel="adafruit/brd", name="AMG8833 8x8 thermal camera (Adafruit)",
       category="sensor",
       summary="An 8x8 grid of infrared temperature sensors on I2C: a very low-resolution thermal camera for seeing warm bodies.",
       interfaces=["I2C"], main="U1",
       rows=[("JP3", {"1": "VIN", "2": "3Vo", "3": "GND", "4": "SCL", "5": "SDA", "6": "INT"})],
       spec={"VIN": VIN(3.0, 5.0), "3Vo": THREE_V, "GND": GND, "SCL": SCL, "SDA": SDA,
             "INT": ("sig_out", "Interrupt output. It is 3 V logic and can signal when something moves or changes in the sensor's view.", dict(drives_v=3.3))},
       parts=[part("grid", "AMG8833 sensor", "The AMG8833 chip: an 8x8 grid of infrared sensing elements with its own I2C interface."),
              part("reg", "3.3 V regulator", "Makes the 3.3 V the sensor needs from VIN."),
              part("qt", "STEMMA QT connector", "A 4-pin JST SH socket carrying power and I2C, for plug-in cables with no soldering.")],
       parts_at={"grid": "U1", "reg": "U3", "qt": "CONN3"},
       specs=[["Grid", "8 x 8 infrared sensing elements"], ["Supply", "3 to 5 V into VIN"], ["Interface", "I2C with an INT pin"], ["Logic", "3.3 V on INT, I2C level shifted"]],
       gotchas=["Only the bottom header strip is connected to the sensor. The top strip is there for mechanical stability only.",
                "INT is 3 V logic, so connect it to a 3.3 V input or through a level shifter.",
                "The STEMMA QT cable carries power and I2C, so the board needs no soldering to connect."],
       sources=[S("Adafruit guide: AMG8833 8x8 thermal camera pinouts", LEARN + "adafruit-amg8833-8x8-thermal-camera-sensor/pinouts",
                  "pin names and roles (VIN, 3Vo, GND, SCL, SDA, INT), the bottom-strip-only note, 3-5 V statement")],
       product=3538, expect="Prints whatever address the sensor answers on.",
       learn=LEARN + "adafruit-amg8833-8x8-thermal-camera-sensor/pinouts",
       note=" The top header strip (JP2) is drawn and not listed: the guide says it is mechanical only.")


# ----------------------------------------------------------------- PCT2075
sensor("pct2075", repo="Adafruit-PCT2075-PCB", brd="Adafruit_PCT2075.brd", rel="adafruit/brd2", name="PCT2075 temperature sensor (Adafruit)",
       category="sensor",
       summary="A digital temperature sensor on I2C with an interrupt output and three address pins: it can replace the LM75 in a design.",
       interfaces=["I2C"], main="U$2",
       rows=[("JP3", {"1": "VCC", "2": "GND", "3": "SCL", "4": "SDA", "5": "INT"}),
             ("JP2", {"1": "A0", "2": "A1", "3": "A2"})],
       spec={
           "VCC": ("power", "Power in, 2.7 V to 5.5 V. Give it the same voltage as your microcontroller's logic.", dict(accepts=[2.7, 5.5])),
           "GND": GND, "SCL": SCL, "SDA": SDA,
           "INT": ("sig_out", "Interrupt pin. It becomes active when a temperature threshold is reached or exceeded.", dict(drives_v="vcc")),
           "A0": ("ctl", "I2C address select, bit 0. The three address pins float by default, which gives 0x37.", {}),
           "A1": ("ctl", "I2C address select, bit 1. Solder jumpers on the back can tie it to VCC or GND.", {}),
           "A2": ("ctl", "I2C address select, bit 2. Solder jumpers on the back can tie it to VCC or GND.", {}),
       },
       parts=[part("temp", "PCT2075 temperature sensor", "The PCT2075 chip: a digital temperature sensor with a threshold interrupt output.")],
       parts_at={"temp": "U$2"},
       specs=[["Supply", "2.7 V to 5.5 V"], ["Interface", "I2C with an INT pin"], ["Default address", "0x37 (address pins floating)"]],
       gotchas=["The three address pins float on this board by default, which gives 0x37. Solder jumpers change them.",
                "The sensor is a plain temperature sensor: it does not measure humidity or pressure.",
                "INT is only an alarm line. The sketch here reads nothing from it."],
       sources=[S("Adafruit guide: PCT2075 temperature sensor pinouts", LEARN + "adafruit-pct2075-temperature-sensor/pinouts",
                  "pin names (Vcc, GND, SCL, SDA, INT, A0-A2), the 2.7-5.5 V range, default address 0x37, address jumpers")],
       expect="Expect 0x37 with A0, A1 and A2 floating (the default).",
       learn=LEARN + "adafruit-pct2075-temperature-sensor/pinouts",
       note=" The A1 label sits beside its pad, with the chip name printed above the header; the chip name is not a pin label.")

print("adaretry batch 1 written")
