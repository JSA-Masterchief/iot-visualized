"""Batch: Adafruit dev boards whose Eagle files have no silkscreen labels (adafruit-dev group, part 1).

Geometry: Adafruit's own Eagle .brd files, read with tools/eagle.py. These files carry no header labels, so each
header pad is named by its position. Every name comes from Adafruit's pin diagram or pin photo for that board
(quoted in each part's sources), matched pad by pad in the order the pads sit along each header row.
Pads whose function the sources do not state are drawn but are not listed as pins.

    python batch_adadev_1.py
"""
import sys
from pathlib import Path

from common import S, pin, part, emit

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import eagle  # noqa: E402

BRD = Path("C:/Users/Admin/AppData/Local/Temp/claude/f71a20a9200e4bbb/2beec7d4-d20b-437a-a291-7b8834ec33c7/"
           "scratchpad/agents/adafruit-boards/brd")
GH = "https://github.com/adafruit/"
LEARN = "https://learn.adafruit.com/"
DS = "https://datasheets.raspberrypi.com/"
ESP_DS = "https://www.espressif.com/sites/default/files/documentation/"


# ----------------------------------------------------------------- geometry
def load_board(folder, fname, rows, main_key, usb_key=None, main_name=None, chip_label=None):
    """rows: {element name: (order, [pin ids])}. order 'x' = pads left to right, 'y' = top to bottom.
    Only the numbered pads are used; castellated edge pads (named 1C, 2C ...) are not headers."""
    d = eagle.read(str(BRD / folder / fname))
    els = {e["name"]: e for e in d["elements"]}
    header_rows, seen = [], set()
    for nm, (order, ids) in rows.items():
        e = els[nm]
        th = [q for q in e["pads"] if q["drill"] > 0 and q["name"].isdigit()]
        assert len(th) == len(ids), f"{fname} {nm}: {len(th)} pads, {len(ids)} names"
        th.sort(key=(lambda q: q["x"]) if order == "x" else (lambda q: -q["y"]))
        xs, ys = [q["x"] for q in th], [q["y"] for q in th]
        horiz = (max(xs) - min(xs)) >= (max(ys) - min(ys))
        edge = sum(ys if horiz else xs) / len(th)
        pins = []
        for q, i in zip(th, ids):
            assert i not in seen, i
            seen.add(i)
            pins.append(dict(x=q["x"], y=q["y"], id=i, label=i))
        header_rows.append(dict(horiz=horiz, out=-1 if edge < 0 else 1, pins=pins))
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    other = []
    for e in d["elements"]:
        if e["name"] in rows:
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
    main = main_name or next((e["name"] for e in smd if main_key.upper() in e["value"].upper()), None)
    if main is None:
        main = max(smd, key=lambda e: len(e["pads"]))["name"]
    if chip_label:
        for e in smd:
            if e["name"] == main:
                e["value"] = chip_label
    usb = None
    if usb_key:
        usb = next((e["name"] for e in smd if usb_key in e["package"].upper()), None)
        assert usb, f"{fname}: no {usb_key} element"
    g = dict(width=d["width"], height=d["height"], holes=d["holes"], headers=header_rows, other_th=other, smd=smd,
             main=main)
    return g, usb


# ----------------------------------------------------------------- build.py helper (copied into each build.py)
HELPER = '''
import math
import kit, fam


def eagle_multi(g, colour, parts_at, anchored, t=1.6):
    """Breakout from Eagle geometry with one or more header rows.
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
        x, y = cx.get(ename, (0.0, 0.0))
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


# ----------------------------------------------------------------- sketches
BLINK_SERIAL = """
// Blink the board's red LED and print a counter over USB serial.
// No wiring needed. LED_BUILTIN is the board's onboard LED in the Arduino core.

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

COUNT_SERIAL = """
// Print a counter over USB serial once a second. No wiring needed.
// The QT Py's only light is a NeoPixel, so this sketch does not blink anything.

void setup() {
  Serial.begin(115200);
  delay(1000);
}

void loop() {
  static unsigned long count = 0;
  Serial.print("tick ");
  Serial.println(count++);
  delay(1000);
}
"""

FEATHER_PARTS = [
    part("chip", "Microcontroller module", "The microcontroller: the chip that runs your code. Everything on the header pins is driven by it."),
    part("usb", "USB-C connector", "The USB-C socket: power and programming. It is also the serial console over USB."),
]
QT_PARTS = [
    part("chip", "Microcontroller module", "The microcontroller: the chip that runs your code. The header pins are wired straight to it."),
    part("usb", "USB-C connector", "The USB-C socket: power and programming. It is also the serial console over USB."),
]

def dev_board(cid, folder, fname, name, summary, fqbn, specs, gotchas, sources, rows, main_key,
              spec_map, parts, sketch_name, sketch, sketch_title, model_notes, camera, usb_key="USB_C",
              pads_of_note="", main_name=None, chip_label=None):
    g, usb = load_board(folder, fname, rows, main_key, usb_key, main_name, chip_label)
    by_id = {h["id"]: h for row in g["headers"] for h in row["pins"]}
    missing = [k for k in spec_map if k not in by_id]
    assert not missing, f"{cid}: spec ids not on the board: {missing}"
    pins = [pin(pid, nm, kind, text, [], **extra) for pid, (nm, kind, text, extra) in spec_map.items()]
    parts_at = {"chip": g["main"], "usb": usb}
    build = build_text(
        f"{name}. Units: mm. Outline, holes and header pads come from Adafruit's Eagle file {fname} in {folder}. "
        f"Header pad names come from Adafruit's pin diagram or photo (see sources). {pads_of_note} "
        f"Chip and connectors are simplified boxes sized to their pads.",
        g, (0.02, 0.02, 0.025), parts_at, set(spec_map))
    data = dict(name=name, category="board", summary=summary, interfaces=["USB", "UART", "I2C", "SPI"],
                logic_v=3.3, max_input_v=3.3, camera=camera, specs=specs, pins=pins, parts=parts,
                gotchas=gotchas, model_notes=model_notes, sources=sources,
                code=dict(title=sketch_title, fqbn=fqbn, libraries=[]))
    emit(cid, build, data, sketch_name, sketch)


PIN_IMG_RP2040 = S("Adafruit Feather RP2040 pin photo (Logic pins image)",
                   "https://cdn-learn.adafruit.com/assets/assets/000/100/358/large1024/adafruit_products_FeatherRP_pinouts_Logic_pins.jpg",
                   "silkscreen names of every header pad, read left to right on each row")

# ----------------------------------------------------------------- Feather RP2040
dev_board(
    "adafruit-feather-rp2040", "Adafruit-Feather-RP2040-PCB", "Adafruit Feather RP2040.brd",
    "Feather RP2040 (Adafruit)",
    "A Feather-format board with the RP2040 chip, USB-C and a LiPo charger, the first Feather built around the Raspberry Pi RP2040.",
    "rp2040:rp2040:adafruit_feather",
    [["Board", "50.8 x 22.86 mm (Feather format)"],
     ["Chip", "RP2040 microcontroller"],
     ["Logic", "3.3 V"],
     ["Regulator", "onboard 3.3 V, up to 500 mA (Adafruit pinout text)"],
     ["Power in", "USB-C, or a LiPo cell on the 2-pin JST PH connector"]],
    ["The GPIO pins are 3.3 V logic. Do not connect a 5 V signal to them directly; use a level shifter.",
     "Pulling EN to ground switches off the 3.3 V regulator, so the board loses its 3.3 V supply.",
     "The silkscreen names are not the RP2040 GP numbers: A0 is GP26, SDA is GP02, and 13 is GP13. Use the names printed on the board."],
    [S("Adafruit product 4884: Feather RP2040", "https://www.adafruit.com/product/4884",
       "product name and the board's identity"),
     S("Adafruit Feather RP2040 pinouts guide", LEARN + "adafruit-feather-rp2040-pico/pinouts",
       "meaning of the power pins (BAT, USB, EN, 3.3V, 500 mA), the GP number of each named pin, the red LED on pin 13"),
     PIN_IMG_RP2040,
     S("Adafruit Feather RP2040 Eagle file (Adafruit Feather RP2040.brd)", GH + "Adafruit-Feather-RP2040-PCB",
       "board outline, mounting holes and header pad positions"),
     S("Raspberry Pi RP2040 datasheet", DS + "rp2040/rp2040-datasheet.pdf",
       "IOVDD (digital IO supply) nominal 1.8 V to 3.3 V: basis for the 3.3 V logic level")],
    {"JP3": ("x", ["BAT", "EN", "USB", "D13", "D12", "D11", "D10", "D9", "D6", "D5", "SCL", "SDA"]),
     "JP1": ("x", ["RST", "3V", "3V_2", "GND", "A0", "A1", "A2", "A3", "D24", "D25", "SCK", "MO", "MI", "RX", "TX", "D4"])},
    "RP2040",
    {
        "BAT": ("Bat", "lead", "LiPo battery pad, the positive side of the 2-pin JST PH connector. The pinout guide gives no voltage range for it, so check the board documentation before you connect a cell.", {}),
        "EN": ("En", "ctl", "Enable for the 3.3 V regulator. It is pulled up on the board. Connect it to ground and the 3.3 V output switches off.", {}),
        "USB": ("USB", "lead", "Positive voltage to and from the USB-C jack, present while USB is connected. The pinout guide gives no voltage range for it here.", {}),
        "D13": ("13", "gpio", "GP13, labelled 13. Also SPI1 CS, UART0 RX, I2C0 SCL and PWM6 B.", {}),
        "D12": ("12", "gpio", "GP12, labelled 12. Also SPI1 MISO, UART0 TX and I2C0 SDA on the RP2040.", {}),
        "D11": ("11", "gpio", "GP11, labelled 11. Also SPI1 MOSI and I2C1 SCL.", {}),
        "D10": ("10", "gpio", "GP10, labelled 10. Also SPI1 SCK and I2C1 SDA.", {}),
        "D9": ("9", "gpio", "GP09, labelled 9. Also SPI1 CS and UART1 RX.", {}),
        "D6": ("6", "gpio", "GP08, labelled 6. Also SPI1 MISO and UART1 TX.", {}),
        "D5": ("5", "gpio", "GP07, labelled 5. Also SPI0 MOSI and I2C1 SCL.", {}),
        "SCL": ("SCL", "sig_in", "GP03, the I2C1 clock (the STEMMA QT / Qwiic bus on this board).", {}),
        "SDA": ("SDA", "io", "GP02, the I2C1 data line (the STEMMA QT / Qwiic bus on this board).", dict(drives_v=3.3)),
        "RST": ("Rst", "sig_in", "Reset. The guide says this pin can be used to reset the board. Leave it alone for normal use.", {}),
        "3V": ("3.3V", "power", "3.3 V output from the onboard regulator, up to 500 mA (pinout guide).", dict(volts=3.3)),
        "3V_2": ("3.3V", "power", "3.3 V output, the second 3.3 V pad, joined to the first.", dict(volts=3.3)),
        "GND": ("GND", "gnd", "Ground, shared with your circuit.", {}),
        "A0": ("A0", "analog", "GP26, ADC0. Analog input. It is also SPI1 SCK and I2C1 SDA.", {}),
        "A1": ("A1", "analog", "GP27, ADC1. Analog input. It is also SPI1 MOSI and I2C1 SCL.", {}),
        "A2": ("A2", "analog", "GP28, ADC2. Analog input. It is also SPI1 MISO and I2C1 SDA.", {}),
        "A3": ("A3", "analog", "GP29, ADC3. Analog input. It is also SPI1 CS and I2C0 SCL.", {}),
        "D24": ("24", "gpio", "GP24, labelled 24. Also UART1 TX, I2C0 SDA and PWM4 A.", {}),
        "D25": ("25", "gpio", "GP25, labelled 25. Also UART1 RX, I2C0 SCL and PWM4 B.", {}),
        "SCK": ("SCK", "sig_out", "GP18, the main SPI0 clock. The board drives this line for SPI devices. Also I2C1 SDA.", dict(drives_v=3.3)),
        "MO": ("MO", "sig_out", "GP19, the main SPI0 MOSI (data from the board to the device). Also I2C1 SCL.", dict(drives_v=3.3)),
        "MI": ("MI", "sig_in", "GP20, the main SPI0 MISO (data from the device into the board). Also UART1 TX.", {}),
        "RX": ("RX", "gpio", "GP01, the main UART0 RX. Connect to the TX of a sensor or module.", {}),
        "TX": ("TX", "gpio", "GP00, the main UART0 TX. Connect to the RX of a sensor or module.", dict(drives_v=3.3)),
        "D4": ("D4", "gpio", "GP06, labelled D4. Also SPI0 SCK, I2C1 SDA and PWM3 A.", {}),
    },
    FEATHER_PARTS, "blink_serial", BLINK_SERIAL, "Blink the red LED and print over USB serial",
    "Board outline, mounting holes and header pads are exact, from Adafruit's Eagle file. The header pads have no "
    "labels in that file, so each pad is named by its position, matched to Adafruit's pin photo (sources). "
    "The BAT and USB pads are drawn and listed, with no voltage, because the guide gives none. The RP2040 chip, "
    "USB-C connector and charger are simplified boxes.",
    [30, 60, 50])

# ----------------------------------------------------------------- Feather RP2350 with HSTX
dev_board(
    "adafruit-feather-rp2350", "Adafruit-Feather-RP2350-PCB", "Adafruit Feather RP2350.brd",
    "Feather RP2350 with HSTX (Adafruit)",
    "A Feather-format board with the Raspberry Pi RP2350 chip, USB-C, a LiPo charger and an HSTX port for high-speed video output.",
    "rp2040:rp2040:adafruit_feather_rp2350_hstx",
    [["Board", "50.8 x 22.86 mm (Feather format)"],
     ["Chip", "RP2350, dual Arm M33 core at 150 MHz (pin diagram text)"],
     ["Logic", "3.3 V"],
     ["Power in", "USB-C, or a LiPo cell on the 2-pin JST PH connector"],
     ["Extra port", "HSTX connector (22-pin), not modelled"]],
    ["The GPIO pins are 3.3 V logic. Do not connect a 5 V signal to them directly; use a level shifter.",
     "Pulling EN to ground switches off the 3.3 V regulator, so the board loses its 3.3 V supply.",
     "PSRAM_CS is the chip select for the PSRAM option. Do not use that pin for other signals on a board that has PSRAM."],
    [S("Adafruit product 6000: Feather RP2350 with HSTX Port", "https://www.adafruit.com/product/6000",
       "product name, HSTX port and PSRAM options"),
     S("Adafruit Feather RP2350 pinouts guide", LEARN + "adafruit-feather-rp2350/pinouts",
       "power pin meanings (BAT, USB, EN, 3.3V) and the red LED"),
     S("Adafruit Feather RP2350 pin diagram (PrettyPins)",
       "https://cdn-learn.adafruit.com/assets/assets/000/139/936/large1024/adafruit_products_Adafruit_Feather_RP2350_prettypins_2.png",
       "every header pad name and its GPIO number, read top to bottom on each side of the board"),
     S("Adafruit Feather RP2350 Eagle file (Adafruit Feather RP2350.brd)", GH + "Adafruit-Feather-RP2350-PCB",
       "board outline, mounting holes and header pad positions"),
     S("Raspberry Pi RP2350 datasheet", DS + "rp2350/rp2350-datasheet.pdf",
       "IOVDD (digital IO supply) nominal 1.8 V to 3.3 V: basis for the 3.3 V logic level")],
    {"JP3": ("x", ["BAT", "EN", "VBUS", "D13", "D12", "D11", "D10", "D9", "D6", "D5", "SCL", "SDA"]),
     "JP1": ("x", ["RST", "3V", "3V_2", "GND", "A0", "A1", "A2", "A3", "D24", "D25", "SCK", "MOSI", "MISO", "RX", "TX", "PSRAM_CS"])},
    "RP2350",
    {
        "BAT": ("VBAT", "lead", "LiPo battery pad, the positive side of the 2-pin JST PH connector. The diagram gives no voltage range for it, so check the board documentation before you connect a cell.", {}),
        "EN": ("EN", "ctl", "Enable for the 3.3 V regulator. It is pulled up on the board. Connect it to ground and the 3.3 V output switches off.", {}),
        "VBUS": ("VBUS", "lead", "Positive voltage to and from the USB-C jack, present while USB is connected. The diagram gives no voltage range for it here.", {}),
        "D13": ("D13", "gpio", "GPIO7 on the RP2350, labelled D13.", {}),
        "D12": ("D12", "gpio", "GPIO4 on the RP2350, labelled D12.", {}),
        "D11": ("D11", "gpio", "GPIO11 on the RP2350, labelled D11.", {}),
        "D10": ("D10", "gpio", "GPIO10 on the RP2350, labelled D10.", {}),
        "D9": ("D9", "gpio", "GPIO9 on the RP2350, labelled D9.", {}),
        "D6": ("D6", "gpio", "GPIO6 on the RP2350, labelled D6.", {}),
        "D5": ("D5", "gpio", "GPIO5 on the RP2350, labelled D5.", {}),
        "SCL": ("SCL", "sig_in", "GPIO3, the I2C1 clock on the STEMMA QT / Qwiic bus of this board.", {}),
        "SDA": ("SDA", "io", "GPIO2, the I2C1 data line on the STEMMA QT / Qwiic bus of this board.", dict(drives_v=3.3)),
        "RST": ("RESET", "sig_in", "Reset. The guide says this pin can be used to reset the board. Leave it alone for normal use.", {}),
        "3V": ("3.3V", "power", "3.3 V output from the onboard regulator (pin diagram).", dict(volts=3.3)),
        "3V_2": ("3.3V", "power", "3.3 V output, the second 3.3 V pad, joined to the first.", dict(volts=3.3)),
        "GND": ("GND", "gnd", "Ground, shared with your circuit.", {}),
        "A0": ("A0", "analog", "GPIO26, ADC0 analog input.", {}),
        "A1": ("A1", "analog", "GPIO27, ADC1 analog input.", {}),
        "A2": ("A2", "analog", "GPIO28, ADC2 analog input.", {}),
        "A3": ("A3", "analog", "GPIO29, ADC3 analog input.", {}),
        "D24": ("D24", "gpio", "GPIO24, labelled D24.", {}),
        "D25": ("D25", "gpio", "GPIO25, labelled D25.", {}),
        "SCK": ("SCK", "sig_out", "GPIO22, the SPI0 clock. The board drives this line for SPI devices.", dict(drives_v=3.3)),
        "MOSI": ("MOSI", "sig_out", "GPIO23, the SPI0 MOSI (data from the board to the device).", dict(drives_v=3.3)),
        "MISO": ("MISO", "sig_in", "GPIO20, the SPI0 MISO (data from the device into the board).", {}),
        "RX": ("RX", "gpio", "GPIO1, the UART0 receive pin. Connect to the TX of a sensor or module.", {}),
        "TX": ("TX", "gpio", "GPIO0, the UART0 transmit pin. Connect to the RX of a sensor or module.", dict(drives_v=3.3)),
        "PSRAM_CS": ("PSRAM_CS", "io", "GPIO8, labelled PSRAM_CS on the pin diagram: the chip select for the optional PSRAM. Leave it alone unless you use that memory.", dict(drives_v=3.3)),
    },
    FEATHER_PARTS, "blink_serial", BLINK_SERIAL, "Blink the red LED and print over USB serial",
    "Board outline, mounting holes and header pads are exact, from Adafruit's Eagle file. The header pads carry no "
    "labels in that file, so each is named from Adafruit's RP2350 pin diagram, read by its position on the board "
    "(the diagram is drawn turned, so its left column is the 16-pad row). The HSTX connector, the QSPI flash and the "
    "charger are not modelled. Chip and USB-C are simplified boxes.",
    [30, 60, 50], main_name="X2", chip_label="RP2350")

# ----------------------------------------------------------------- Feather ESP32-C6
dev_board(
    "adafruit-feather-esp32-c6", "Adafruit-ESP32-C6-Feather-PCB", "Adafruit Feather ESP32-C6.brd",
    "Feather ESP32-C6 (Adafruit)",
    "A Feather-format board with the ESP32-C6 chip (Wi-Fi and Bluetooth LE), USB-C, a LiPo charger and a STEMMA QT connector.",
    "esp32:esp32:adafruit_feather_esp32c6",
    [["Board", "50.8 x 22.86 mm (Feather format)"],
     ["Chip", "ESP32-C6 module"],
     ["Logic", "3.3 V"],
     ["Power in", "USB-C, or a LiPo cell on the 2-pin JST PH connector"],
     ["Connector", "STEMMA QT / Qwiic (I2C), 3.3 V, GND"]],
    ["The GPIO pins are 3.3 V logic. Do not connect a 5 V signal to them directly; use a level shifter.",
     "Pulling EN to ground switches off the 3.3 V regulator, so the board loses its 3.3 V supply.",
     "Some pins appear on both header rows: IO6 is on A2/IO6 and on pad 6, and IO5 is on A3/IO5 and pad 5. Do not wire two different things to one GPIO."],
    [S("Adafruit product 5933: ESP32-C6 Feather - STEMMA QT", "https://www.adafruit.com/product/5933",
       "product name, STEMMA QT connector and battery connector"),
     S("Adafruit ESP32-C6 Feather pinouts guide", LEARN + "adafruit-esp32-c6-feather/pinouts",
       "EN pin (regulator enable, pulled up), the red LED labelled 15, the STEMMA QT connector pins"),
     S("Adafruit ESP32-C6 Feather pin diagram (PrettyPins)",
       "https://cdn-learn.adafruit.com/assets/assets/000/139/939/large1024/adafruit_products_Adafruit_Feather_ESP32-C6_PrettyPins_2.png",
       "every header pad name and its GPIO number on both header rows"),
     S("Adafruit ESP32-C6 Feather Eagle file (Adafruit Feather ESP32-C6.brd)", GH + "Adafruit-ESP32-C6-Feather-PCB",
       "board outline, mounting holes and header pad positions"),
     S("Espressif ESP32-C6 datasheet", ESP_DS + "esp32-c6_datasheet_en.pdf",
       "recommended supply 3.0 V to 3.6 V (typical 3.3 V), Table 5-2: basis for the 3.3 V logic level")],
    {"JP3": ("x", ["VBAT", "EN", "VBUS", "D15", "D14", "D0", "D8", "D7", "D6", "D5", "SCL", "SDA"]),
     "JP1": ("x", ["RST", "3V", "3V_2", "GND", "A0", "A1", "A2", "A3", "A4", "A5", "SCK", "MOSI", "MISO", "RX", "TX", "D9"])},
    "ESP32-C6",
    {
        "VBAT": ("VBAT", "lead", "LiPo battery pad, the positive side of the battery connector. The diagram gives no voltage range for it, so check the board documentation before you connect a cell.", {}),
        "EN": ("EN", "ctl", "Enable for the 3.3 V regulator. It is pulled up on the board. Connect it to ground and the 3.3 V output switches off.", {}),
        "VBUS": ("VBUS", "lead", "Positive voltage to and from the USB-C jack, present while USB is connected. The diagram gives no voltage range for it here.", {}),
        "D15": ("15", "strap", "GPIO15 (IO15), labelled 15. This is the red LED pin on the board. Strapping pin (ESP32-C6 datasheet): keep external loads off it during power-up.", {}),
        "D14": ("14", "gpio", "GPIO14 (IO14).", {}),
        "D0": ("0", "gpio", "GPIO0 (IO0).", {}),
        "D8": ("8", "strap", "GPIO8 (IO8). Strapping pin (ESP32-C6 datasheet): keep external loads off it during power-up.", {}),
        "D7": ("7", "gpio", "GPIO7 (IO7).", {}),
        "D6": ("A2/IO6", "analog", "GPIO6 (IO6), also on the bottom row as A2. Shared with A2: do not wire two things to it.", {}),
        "D5": ("A3/IO5", "analog", "GPIO5 (IO5), also on the bottom row as A3. Shared with A3: do not wire two things to it. Strapping pin (ESP32-C6 datasheet).", {}),
        "SCL": ("SCL", "sig_in", "GPIO18 (IO18), the I2C clock on the STEMMA QT / Qwiic connector of this board.", {}),
        "SDA": ("SDA", "io", "GPIO19 (IO19), the I2C data line on the STEMMA QT / Qwiic connector of this board.", dict(drives_v=3.3)),
        "RST": ("RESET", "sig_in", "Reset pin, labelled RESET on Adafruit's pin diagram. Leave it alone for normal use.", {}),
        "3V": ("3.3V", "power", "3.3 V output from the onboard regulator (pin diagram and guide).", dict(volts=3.3)),
        "3V_2": ("3.3V", "power", "3.3 V output, the second 3.3 V pad, joined to the first.", dict(volts=3.3)),
        "GND": ("GND", "gnd", "Ground, shared with your circuit.", {}),
        "A0": ("A0", "analog", "IO1, ADC1_CH1 on Adafruit's pin diagram.", {}),
        "A1": ("A1", "analog", "IO4, ADC1_CH4 on Adafruit's pin diagram. Strapping pin (ESP32-C6 datasheet).", {}),
        "A2": ("A2/IO6", "analog", "IO6, ADC1_CH6 on Adafruit's pin diagram. The same GPIO as the top-row pad labelled A2/IO6.", {}),
        "A3": ("A3/IO5", "analog", "IO5, ADC1_CH5 on Adafruit's pin diagram. The same GPIO as the top-row pad labelled A3/IO5.", {}),
        "A4": ("A4", "analog", "IO3, ADC1_CH3 on Adafruit's pin diagram.", {}),
        "A5": ("A5", "analog", "IO2, ADC1_CH2 on Adafruit's pin diagram.", {}),
        "SCK": ("SCK", "sig_out", "GPIO21 (IO21), the SPI clock. The board drives this line for SPI devices.", dict(drives_v=3.3)),
        "MOSI": ("MOSI", "sig_out", "GPIO22 (IO22), SPI MOSI (data from the board to the device).", dict(drives_v=3.3)),
        "MISO": ("MISO", "sig_in", "GPIO23 (IO23), SPI MISO (data from the device into the board).", {}),
        "RX": ("RX", "gpio", "GPIO17 (IO17), UART receive. Connect to the TX of a sensor or module.", {}),
        "TX": ("TX", "gpio", "GPIO16 (IO16), UART transmit. Connect to the RX of a sensor or module.", dict(drives_v=3.3)),
        "D9": ("9", "strap", "IO9, labelled 9 on the pin diagram. The board's button is also on this GPIO. Strapping pin (ESP32-C6 datasheet).", {}),
    },
    FEATHER_PARTS, "blink_serial", BLINK_SERIAL, "Blink the red LED and print over USB serial",
    "Board outline, mounting holes and header pads are exact, from Adafruit's Eagle file. The header pads carry no "
    "labels in that file, so each is named from Adafruit's ESP32-C6 pin diagram, matched to the pad positions. The "
    "LiPo charger, the NeoPixel, the QT connector cable and the ESP32-C6 module are simplified boxes.",
    [30, 60, 50])

# ----------------------------------------------------------------- QT Py RP2040
dev_board(
    "adafruit-qt-py-rp2040", "Adafruit-QT-Py-RP2040-PCB", "Adafruit QT Py RP2040.brd",
    "QT Py RP2040 (Adafruit)",
    "A small RP2040 board with USB-C, a NeoPixel and a STEMMA QT connector, with 7 header pins on each side.",
    "rp2040:rp2040:adafruit_qtpy",
    [["Board", "17.78 x 20.701 mm (QT Py format)"],
     ["Chip", "RP2040 microcontroller"],
     ["Logic", "3.3 V"],
     ["Regulator", "onboard 3V output, up to 500 mA (pinout guide)"],
     ["Connector", "STEMMA QT (I2C1), 4-pin"]],
    ["5V is an output from the USB port, not a supply for the board. The guide says you can feed 5 V in only through a diode.",
     "The header pins are 3.3 V logic. Do not connect a 5 V signal to them directly; use a level shifter.",
     "The NeoPixel is on its own pin (board.NEOPIXEL in CircuitPython), not on a header pin."],
    [S("Adafruit product 4900: QT Py RP2040", "https://www.adafruit.com/product/4900",
       "product name and the STEMMA QT connector"),
     S("Adafruit QT Py RP2040 pinouts guide", LEARN + "adafruit-qt-py-2040/pinouts",
       "pin list with GP numbers (A0/D0 to RX/D7, MO/D10), 5V (USB output) and 3V (500 mA) text, NeoPixel on its own pin"),
     S("Adafruit QT Py RP2040 pin photo", "https://cdn-learn.adafruit.com/assets/assets/000/101/670/large1024/adafruit_products_QTRP_pinouts_pins.jpg",
       "the two rows of header pads and their silkscreen names"),
     S("Adafruit QT Py RP2040 Eagle file (Adafruit QT Py RP2040.brd)", GH + "Adafruit-QT-Py-RP2040-PCB",
       "board outline, mounting holes and header pad positions"),
     S("Raspberry Pi RP2040 datasheet", DS + "rp2040/rp2040-datasheet.pdf",
       "IOVDD (digital IO supply) nominal 1.8 V to 3.3 V: basis for the 3.3 V logic level")],
    {"JP1": ("y", ["A0", "A1", "A2", "A3", "SDA", "SCL", "TX"]),
     "JP3": ("y", ["5V", "GND", "3V", "MO", "MI", "SCK", "RX"])},
    "RP2040",
    {
        "A0": ("A0/D0", "analog", "ADC3 input, also usable as digital pin 0. Also SPI1 CS, I2C0 SCL and PWM6 B.", {}),
        "A1": ("A1/D1", "analog", "ADC2 input, also digital pin 1. Also SPI1 MISO, I2C1 SDA and PWM6 A.", {}),
        "A2": ("A2/D2", "analog", "ADC1 input, also digital pin 2. Also SPI1 MOSI, I2C1 SCL and PWM5 B.", {}),
        "A3": ("A3/D3", "analog", "ADC0 input, also digital pin 3. Also SPI1 SCK, I2C1 SDA and PWM5 A.", {}),
        "SDA": ("SDA/D4", "io", "I2C0 data, and digital pin 4. Also UART1 TX and PWM4 A.", dict(drives_v=3.3)),
        "SCL": ("SCL/D5", "sig_in", "I2C0 clock, and digital pin 5. Also UART1 RX and PWM4 B.", {}),
        "TX": ("TX/D6", "gpio", "Main UART1 transmit, and digital pin 6. Also I2C0 SDA and PWM2 A.", dict(drives_v=3.3)),
        "5V": ("5V", "power", "5 V out from the USB port (pinout guide). A diode is needed if you feed 5 V in from elsewhere.", dict(volts=5.0)),
        "GND": ("GND", "gnd", "Ground, shared with your circuit.", {}),
        "3V": ("3V", "power", "Regulated output from the onboard regulator, up to 500 mA (pinout guide).", dict(volts=3.3)),
        "MO": ("MO/D10", "sig_out", "Main SPI0 MOSI (data from the board to the device), digital pin 10. Also I2C1 SCL and PWM1 B.", dict(drives_v=3.3)),
        "MI": ("MI/D9", "sig_in", "Main SPI0 MISO (data from the device into the board), digital pin 9. Also UART1 TX and I2C0 SDA.", {}),
        "SCK": ("SCK/D8", "sig_out", "Main SPI0 clock, digital pin 8. The board drives this line for SPI devices. Also I2C1 SDA.", dict(drives_v=3.3)),
        "RX": ("RX/D7", "gpio", "Main UART1 receive, digital pin 7. Connect to the TX of a sensor or module. Also SPI0 CS and I2C0 SCL.", {}),
    },
    QT_PARTS, "count_serial", COUNT_SERIAL, "Print a counter over USB serial",
    "Board outline, mounting holes and header pad positions are exact, from Adafruit's Eagle file. The header pads "
    "carry no labels in that file, so each side's seven pads are named top to bottom from Adafruit's pin photo and "
    "pinout list. The castellated edge pads are not modelled. The STEMMA QT connector is not modelled as a header. "
    "The RP2040 chip is on the back of the board, so it has no box on this top view; its part anchor sits at the "
    "board centre. The USB-C connector is a simplified box.",
    [18, 36, 34], main_name="IC2", chip_label="RP2040")

# ----------------------------------------------------------------- QT Py ESP32-S3
dev_board(
    "adafruit-qt-py-esp32-s3", "Adafruit-QT-Py-ESP32-S3-PCB", "Adafruit QT Py ESP32-S3.brd",
    "QT Py ESP32-S3 (Adafruit, 8 MB flash, no PSRAM)",
    "A small ESP32-S3 board with USB-C, a NeoPixel, a BOOT and RESET button and a STEMMA QT connector. Wi-Fi and Bluetooth LE.",
    "esp32:esp32:adafruit_qtpy_esp32s3_nopsram",
    [["Board", "17.78 x 20.701 mm (QT Py format)"],
     ["Chip", "ESP32-S3"],
     ["Flash", "8 MB, no PSRAM (product name)"],
     ["Logic", "3.3 V"],
     ["Regulator", "onboard 3.3 V output (pinout guide)"],
     ["Connector", "STEMMA QT (I2C1), 4-pin"]],
    ["5V is an output from the USB port. The guide says you can feed 5 V in only through a diode, and not into the USB side.",
     "The header pins are 3.3 V logic. Do not connect a 5 V signal to them directly; use a level shifter.",
     "This model is the 8 MB flash, no PSRAM version. The 4 MB flash with 2 MB PSRAM board is a different fqbn."],
    [S("Adafruit product 5426: QT Py ESP32-S3 WiFi Dev Board with STEMMA QT [8 MB Flash / No PSRAM]",
       "https://www.adafruit.com/product/5426", "product name, flash and PSRAM variant"),
     S("Adafruit QT Py ESP32-S3 pinouts guide", LEARN + "adafruit-qt-py-esp32-s3/pinouts",
       "5V (USB output) and 3.3V (regulator output) text, STEMMA QT on I2C1 (SCL1, SDA1)"),
     S("Adafruit QT Py ESP32S3 pin diagram", "https://cdn-learn.adafruit.com/assets/assets/000/117/412/large1024/adafruit_products_Adafruit_QT_Py_ESP32-S3_Pinout_updated.png",
       "every header pin name and its GPIO number, read top to bottom on each side"),
     S("Adafruit QT Py ESP32-S3 Eagle file (Adafruit QT Py ESP32-S3.brd)", GH + "Adafruit-QT-Py-ESP32-S3-PCB",
       "board outline, mounting holes and header pad positions"),
     S("Espressif ESP32-S3 datasheet", ESP_DS + "esp32-s3_datasheet_en.pdf",
       "absolute maximum input voltage on power pins -0.3 V to 3.6 V; 3.3 V supply typical")],
    {"JP1": ("y", ["A0", "A1", "A2", "A3", "SDA", "SCL", "TX"]),
     "JP3": ("y", ["5V", "GND", "3V3", "MOSI", "MISO", "SCK", "RX"])},
    "ESP32-S3",
    {
        "A0": ("A0", "analog", "GPIO18 (ADC2 channel 7). Analog input.", {}),
        "A1": ("A1", "analog", "GPIO17 (ADC2 channel 6). Analog input.", {}),
        "A2": ("A2", "analog", "GPIO9 (ADC1 channel 8). Analog input.", {}),
        "A3": ("A3", "analog", "GPIO8 (ADC1 channel 7). Analog input.", {}),
        "SDA": ("SDA", "io", "GPIO7 (ADC1 channel 6), labelled SDA on the pin diagram.", dict(drives_v=3.3)),
        "SCL": ("SCL", "sig_in", "GPIO6 (ADC1 channel 5), labelled SCL on the pin diagram.", {}),
        "TX": ("TX", "gpio", "GPIO5 (ADC1 channel 4), UART transmit. Connect to the RX of a sensor or module.", dict(drives_v=3.3)),
        "5V": ("5V", "power", "5 V out from the USB port (pinout guide). A diode is needed if you feed 5 V in from elsewhere.", dict(volts=5.0)),
        "GND": ("GND", "gnd", "Ground, shared with your circuit.", {}),
        "3V3": ("3.3V", "power", "3.3 V output from the onboard regulator (pinout guide).", dict(volts=3.3)),
        "MOSI": ("MOSI", "sig_out", "GPIO35, SPI MOSI (data from the board to the device).", dict(drives_v=3.3)),
        "MISO": ("MISO", "sig_in", "GPIO37, SPI MISO (data from the device into the board).", {}),
        "SCK": ("SCK", "sig_out", "GPIO36, the SPI clock. The board drives this line for SPI devices.", dict(drives_v=3.3)),
        "RX": ("RX", "gpio", "GPIO16, UART receive. Connect to the TX of a sensor or module.", {}),
    },
    QT_PARTS, "count_serial", COUNT_SERIAL, "Print a counter over USB serial",
    "Board outline, mounting holes and header pad positions are exact, from Adafruit's Eagle file. The header pads "
    "carry no labels in that file, so each side's seven pads are named top to bottom from Adafruit's pin diagram. "
    "The ESP32-S3 chip is on the back of the board, so it has no box on this top view; its part anchor sits at the "
    "board centre. The BOOT and RESET buttons, the NeoPixel and the STEMMA QT connector are simplified boxes.",
    [18, 36, 34], main_name="X2", chip_label="ESP32-S3")

print("adadev batch 1 written")
