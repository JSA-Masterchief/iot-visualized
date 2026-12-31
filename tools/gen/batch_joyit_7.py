"""Batch: Joy-IT modules, part 7 (round 15, group joyit).

Pin orders come from Joy-IT's own PDFs (the Equipment/Device Overview picture, the board photo or the pin table);
numbers are quoted from Joy-IT's datasheet/manual text. Outlines are placed by eye where the PDF has no board size.

    python tools/gen/batch_joyit_3.py      (from tools/gen; writes components/<id>/)
"""
from common import S, pin, part, emit as _emit


def emit(cid, build, data, *a, **k):
    """Keep the model and the data in step: a listed part with no anchor gets one at the board centre."""
    for p in data.get("parts", []):
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, 4.0)\nkit.export()', 1)
    return _emit(cid, build, data, *a, **k)


JOY = "https://joy-it.net/files/files/Produkte/"
UNO = "arduino-uno-r3"
CAM = [16, 22, 34]
BT = 1.6
BLACK = "(0.02, 0.02, 0.025)"
CAVEAT = " This is Joy-IT's version of the module; clones from other sellers may use a different pin order."


def P_(pid, name, kind, text, **kw):
    return pin(pid, name, kind, text, [], **kw)


def W_(pid, to, via=None, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{to}")
    if via:
        d["via"] = via
    if tie:
        d["tie"] = True
    return d


def src(path, label, used):
    return S(label, JOY + path, used)


def module(doc, W, H, rows, body, anchors, holes=()):
    """PCB W x H centred on the origin. rows = [(pin ids, x0, y, direction, label_side, label_text)]."""
    L = ['"""' + doc + '"""', "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f"fam.board({W}, {H}, BT, {BLACK}, holes={list(holes)!r}, hole_r=1.6)"]
    for pins, x0, y, d, side, lab in rows:
        L.append(f"fam.header_row({list(pins)!r}, {x0:.2f}, {y:.2f}, BT, direction={d!r}, label_side={side}, label_text={lab!r})")
    L += body
    for pid, x, yy, z in anchors:
        L.append(f'kit.part_anchor("{pid}", {x}, {yy}, {z})')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def bottom_row(pins, H, labels):
    """One header row along the -Y edge, pins in the order given."""
    return [(pins, -(len(pins) - 1) * 1.27, -H / 2 + 2.6, "x", 1, labels)]


def box(name, w, h, d, x, y, mat, bevel=0.1):
    return f'kit.box("{name}", {w}, {h}, {d}, {x}, {y}, BT, P["{mat}"], {bevel})'


PARTS = []


def add(cid, sketch, sk, doc, W, H, rows, body, anchors, data, holes=()):
    PARTS.append(dict(cid=cid, sketch=sketch, sk=sk, build=module(doc, W, H, rows, body, anchors, holes), data=data))


def labels_of(pins):
    return {p["id"]: p["name"] for p in pins}


# ---------------------------------------------------------------- 1. SBC-SoundModule (ISD1820)
SND_SKETCH = r"""
// Record and play back with the SBC-SoundModule (ISD1820). The module runs at 3.3 V, so use a 3.3 V board
// (for example an ESP32) and its 3.3 V logic. Pin numbers below are an example for an ESP32 dev board.
// REC is active HIGH and wins over the play pins (Joy-IT manual); P-E plays once, P-L plays while HIGH.
const int REC = 25;
const int PLAYE = 26;

void setup() {
  pinMode(REC, OUTPUT);
  pinMode(PLAYE, OUTPUT);
  digitalWrite(REC, HIGH);       // record for 5 seconds (the set recording time is 10 s)
  delay(5000);
  digitalWrite(REC, LOW);
  delay(500);
  digitalWrite(PLAYE, HIGH);     // play the recording once
  delay(100);
  digitalWrite(PLAYE, LOW);
}

void loop() {
}
"""
_pins = ["VCC", "GND", "FT", "P_L", "P_E", "REC"]
_p = [P_("VCC", "VCC", "power", "Supply, 3.3 V (manual: VCC 3.3V Power supply; datasheet supply voltage 3,3 V).", accepts=[3.3, 3.3]),
      P_("GND", "GND", "gnd", "Ground connection (manual)."),
      P_("FT", "FT", "sig_in", "Feed Through: lets the microphone be output directly to the speaker (manual)."),
      P_("P_L", "P-L", "sig_in", "PLAYL: as long as the pin is HIGH the recording is played (manual)."),
      P_("P_E", "P-E", "sig_in", "PLAYE: plays the recording once (manual)."),
      P_("REC", "REC", "sig_in", "Active HIGH, priority over P-E and P-L. Recording runs while HIGH, but not longer than the set recording time (manual)."),
      P_("SP_POS", "SP+", "lead", "Speaker + solder pad: the enclosed 8 Ohm 0.5 W speaker is soldered here (manual)."),
      P_("SP_NEG", "SP-", "lead", "Speaker - solder pad (manual).")]
add("joyit-soundmodule", "isd1820_record", SND_SKETCH,
    "Joy-IT SBC-SoundModule (ISD1820 recorder). Units: mm. Z up, board bottom at z=0.\n"
    "Board 43 x 39 mm and height 12 mm are from the datasheet. The six-pin header VCC, GND, FT, P-L, P-E, REC and the two speaker pads SP+, SP- are read\n"
    "from the manual's picture (page 3). The microphone and three buttons are simple shapes placed by eye.",
    43.0, 39.0,
    [(_pins, -17.0, 39 / 2 - 4.0, "y", 1, {"VCC": "VCC", "GND": "GND", "FT": "FT", "P_L": "P-L", "P_E": "P-E", "REC": "REC"}),
     (["SP_POS", "SP_NEG"], 17.0, -39 / 2 + 5.0, "y", -1, {"SP_POS": "SP+", "SP_NEG": "SP-"})],
    ['kit.cyl("mic", 5.0, 5.5, 5.0, 8.0, BT, P["steel"], 32)', box("button_rec", 6.0, 6.0, 3.5, -8.0, -13.0, "red", 0.3), box("button_playe", 6.0, 6.0, 3.5, 0.0, -13.0, "ic", 0.3)],
    [("isd1820_chip", 0.0, 2.0, BT + 1.5), ("microphone", 5.0, 8.0, BT + 5.5), ("buttons", -4.0, -13.0, BT + 3.5)],
    dict(name="Joy-IT SBC-SoundModule (ISD1820 sound recorder and playback)", category="module",
         summary="An ISD1820 voice record and playback board with a microphone, three buttons and an 8 ohm speaker. Control pins let a microcontroller record and play.",
         interfaces=["Digital"], camera=CAM,
         specs=[["Model", "ISD1820 Soundmodul (datasheet)"], ["Supply voltage", "3,3 V (datasheet)"], ["Recording time", "10 seconds (changeable by changing a resistor) (datasheet)"],
                ["Sampling rate", "6,4 KHz (datasheet)"], ["Bandwidth", "2,6 KHz (datasheet)"], ["Speaker", "8 Ohm / 0,5W (datasheet)"], ["Speaker cable length", "Approx. 20 cm (datasheet)"],
                ["Dimensions", "43 x 39 x 12 mm (datasheet)"], ["Weight", "22 g (datasheet)"]],
         pins=_p,
         parts=[part("isd1820_chip", "ISD1820", "The voice recorder chip (datasheet: ISD1820)."),
                part("microphone", "Microphone", "The on-board microphone (manual)."),
                part("buttons", "REC, PLAYE, PLAYL buttons", "The three buttons: record, play once, play while held (manual).")],
         gotchas=["The module is a 3.3 V part (datasheet and manual). Do not drive its control pins from a 5 V board; no Uno wiring is given here.",
                  "The recording time depends on the resistor R4: 80k = 8 s, 100k = 10 s (as delivered), 120k = 12 s, 160k = 16 s, 200k = 20 s; a longer time lowers the sampling rate (datasheet table).",
                  "The speaker must be soldered on by you, and the + and - pads must not be swapped (manual).",
                  "REC has priority over P-E and P-L (manual)."],
         model_notes="Pin order (VCC, GND, FT, P-L, P-E, REC) is read from the manual's module pictures (page 2-3); SP+ and SP- from the speaker picture. Specs and the 43 x 39 x 12 mm size are from the datasheet. The chip, microphone and buttons are placed by eye." + CAVEAT,
         sources=[src("SBC-Soundmodule/SBC-SoundModule_Manual_2024-04-17.pdf", "Joy-IT SBC-SoundModule manual", "pin functions (VCC, GND, FT, P-L, P-E, REC), speaker pads, resistor table"),
                  src("SBC-Soundmodule/SBC-SoundModule_Datasheet_2023-09-22.pdf", "Joy-IT SBC-SoundModule datasheet", "specs (ISD1820, 3,3 V, 10 s, 6,4 KHz, speaker, dimensions)")],
         code=dict(title="Record and play once", fqbn="esp32:esp32:esp32", libraries=[])))

for p in PARTS:
    emit(p["cid"], p["build"], p["data"], p["sketch"], p["sk"])
print("wrote", len(PARTS), "parts")
