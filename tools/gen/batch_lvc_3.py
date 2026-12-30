"""Batch lvc_3: 74AHC, 74AHCT and 74LV logic. 14-pin gates and buffers in SOIC-14 (D); 74AHC245 / 74AHCT245 in
SOIC-20 wide (DW); 74AHC595 / 74AHCT595 in SOIC-16 (D); 74LV00..125 in SOIC-14 (D).
Pin numbers: the Pin Functions table of each TI datasheet (https://www.ti.com/lit/ds/symlink/<part>.pdf).
Note: the SN74AHC00 Pin Functions table disagrees with its own pin drawing; the drawing (standard 7400 order) is used.
Supply: Recommended Operating Conditions (AHC and LV 2 V to 5.5 V; AHCT 4.5 V to 5.5 V).
"""
import sys
from batch_lvc_1 import PARTS, make_part, pins_from_names, sk_gates, sk_gates1, pid_of  # noqa: F401
from batch_lvc_2 import PARTS2 as _L2  # the LVC '245-style' and '595' sketches are reused below
import batch_lvc_2 as L2  # noqa: E402

PARTS3 = []
V55 = (2.0, 5.5)
V5T = (4.5, 5.5)
OUT_RE = __import__("re").compile(r"^(QH'|Q\d?|QA|QB|QC|QD|QE|QF|QG|QH|[1-6]?Y\d?)$")

NAMES_00_TI = ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"]
# The SN74AHC00 Pin Functions table (SCLS227M, Table 4-1) lists 3A on pin 8, but the same datasheet's pin drawing
# (Figure 4-1, D/N/PW packages) shows the standard order: 8 = 3Y, 9 = 3A, 10 = 3B, 11 = 4Y, 12 = 4A, 13 = 4B. The drawing is used.
NAMES_00_AHC = ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"]
NAMES_04 = ["1A", "1Y", "2A", "2Y", "3A", "3Y", "GND", "4Y", "4A", "5Y", "5A", "6Y", "6A", "VCC"]
NAMES_125 = ["1OE", "1A", "1Y", "2OE", "2A", "2Y", "GND", "3Y", "3A", "3OE", "4Y", "4A", "4OE", "VCC"]
NAMES_245 = ["DIR", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "GND", "B8", "B7", "B6", "B5", "B4", "B3", "B2", "B1", "OE", "VCC"]
NAMES_595 = ["QB", "QC", "QD", "QE", "QF", "QG", "QH", "GND", "QH'", "SRCLR", "SRCLK", "RCLK", "OE", "SER", "QA", "VCC"]


def add(cid, name, pdf, label, pkg, names, wires, sketch, summary, gotchas, title, vcc, spec_rows, family,
        inside="CMOS logic.", kinds=None, extra=None, texts=None, label_size=0.3, used=""):
    kinds = dict(kinds or {})
    for n in names:
        if n not in kinds and OUT_RE.match(n):
            kinds[n] = "out"
    pins = pins_from_names(names, kinds=kinds, texts=texts or {}, extra=extra or {})
    PARTS3.append(dict(
        cid=cid, name=name, pkg=pkg, pdf=pdf, label=label, label_size=label_size, vcc=vcc, logic_v=5.0,
        pins=pins, wires=wires, summary=summary, specs=[["Logic family", family]] + spec_rows,
        gotchas=gotchas, inside=inside, sketch_name="test_" + cid, sketch=sketch, title=title,
        used_for="pin table (Pin Functions, " + pkg + " column), Recommended Operating Conditions (supply range)" + used, notes=""))


def ties(pins, level):
    return [(p, "GND_2" if level == "GND" else "3V3", True) for p in pins]


def gate_wires(a, b, y, unused, en_pins=()):
    w = [("VCC", "5V"), ("GND", "GND_1")]
    w += [(a, "D2"), (y, "D3")] if b is None else [(a, "D2"), (b, "D3"), (y, "D4")]
    return w + ties(unused, "GND") + list(en_pins)


AHC_SPEC = [["Output drive", "8 mA at 5 V (datasheet IOH and IOL table; 4 mA at 3.3 V)"], ["Input high", "3.85 V minimum at 5.5 V supply (datasheet VIH)"]]
AHCT_SPEC = [["Output drive", "8 mA (datasheet IOH and IOL table)"], ["Input high", "2 V minimum (TTL threshold, datasheet VIH)"]]
LV_SPEC = [["Output drive", "6 mA at 3.3 V, 12 mA at 5 V (datasheet IOH and IOL table)"]]
AHC_G = "CMOS-threshold inputs: at 5 V the high level needs about 3.85 V (datasheet). A 3.3 V logic output is not reliably read as HIGH by an AHC input at 5 V."
AHCT_G = "TTL-threshold inputs (2 V high, 0.8 V low): they accept 3.3 V logic. The outputs still swing to 5 V."
UN_2 = ["2A", "2B", "3A", "3B", "4A", "4B"]

# ---- 74AHC gates (SOIC-14)
for cid, func, expr, names, un, pdf, label in [
    ("74ahc00", "NAND", "!(a && b)", NAMES_00_AHC, UN_2, "sn74ahc00.pdf", "SN74AHC00"),
    ("74ahc08", "AND", "a && b", NAMES_00_TI, UN_2, "sn74ahc08.pdf", "SN74AHC08"),
]:
    sk = sk_gates(f"{label} gate 1", "Gate 1 only: A on D2, B on D3, Y on D4.", expr, [(2, 3, 4)], notes="Other gates' inputs are tied to GND.")
    add(cid, f"{label} quad 2-input {func} gate (SOIC-14, D)", pdf, label, "SOIC-14", names, gate_wires("1A", "1B", "1Y", un), sk,
        f"Four 2-input {func} gates in a 14-pin SOIC, for 2 V to 5.5 V logic.",
        [AHC_G, "TI's Pin Functions table in this datasheet (Table 4-1) puts 3A on pin 8, but its pin drawing shows 3Y on pin 8, 3A on 9 and 3B on 10, the same as every 7400. Trust the drawing: pin 8 is an output."],
        f"{label} {func} test", V55, AHC_SPEC, "AHC (advanced high-speed CMOS)", "Four 2-input CMOS gates.", extra={n: {"min_high_v": 3.85} for n in names})

for cid, func, pdf, label, summ, expr, names in [
    ("74ahc04", "inverter", "sn74ahc04.pdf", "SN74AHC04", "Six inverters in a 14-pin SOIC for 2 V to 5.5 V logic.", "!a", NAMES_04),
    ("74ahc14", "Schmitt-trigger inverter", "sn74ahc14.pdf", "SN74AHC14", "Six Schmitt-trigger inverters in a 14-pin SOIC. The hysteresis cleans up slow edges.", "!a", NAMES_04),
]:
    sk = sk_gates1(f"{label} {func}", "Gate 1 only: A on D2, Y on D3.", expr, [(2, 3)], notes="Unused inputs are tied to GND.")
    add(cid, f"{label} hex {func} (SOIC-14, D)", pdf, label, "SOIC-14", names,
        [("VCC", "5V"), ("GND", "GND_1"), ("1A", "D2"), ("1Y", "D3")] + ties(["2A", "3A", "4A", "5A", "6A"], "GND"), sk, summ,
        [AHC_G, "Pin 2 is 1Y and pin 3 is 2A: the order alternates input and output in each pair."],
        f"Test a {func}", V55, AHC_SPEC, "AHC (advanced high-speed CMOS)", "Six CMOS inverters.", extra={n: {"min_high_v": 3.85} for n in names})

sk = sk_gates1("SN74AHC125 buffer 1", "Buffer 1 only: A on D2, Y on D3, OE1 tied LOW (enabled).", "a", [(2, 3)],
               notes="Buffers 2 to 4 are disabled: their OE pins are HIGH.")
add("74ahc125", "SN74AHC125 quad bus buffer, 3-state (SOIC-14, D)", "sn74ahc125.pdf", "SN74AHC125", "SOIC-14", NAMES_125,
    [("VCC", "5V"), ("GND", "GND_1"), ("1A", "D2"), ("1Y", "D3"), ("1OE", "GND_2", True), ("2OE", "5V", True), ("3OE", "5V", True), ("4OE", "5V", True),
     ("2A", "GND_2", True), ("3A", "GND_2", True), ("4A", "GND_2", True)], sk,
    "Four buffers with 3-state outputs in a 14-pin SOIC. Each output enable is active LOW.",
    [AHC_G, "OE is active LOW: a HIGH disables that buffer's output. Tie each unused OE HIGH so its output stays off."],
    "Test one buffer of four", V55, AHC_SPEC, "AHC (advanced high-speed CMOS)", "Four 3-state buffers.",
    extra={n: {"min_high_v": 3.85} for n in NAMES_125}, texts={"1OE": "Output enable 1, active LOW. Tie LOW to enable buffer 1."})

# ---- 74AHC245 (DW20) and 74AHC595 (D16): reuse the wiring and sketches of the LVC files
_245_sk = sk_gates1("SN74AHC245 transceiver, B to A", "DIR LOW sends B to A. B1..B4 are driven from D2..D5; A1..A4 are read on D6..D9. OE is tied LOW (enabled).",
                    "a", [(2, 6), (3, 7), (4, 8), (5, 9)], notes="Channels 5 to 8 are not wired.")
_245_wires = [("VCC", "5V"), ("GND", "GND_1"), ("DIR", "GND_2", True), ("OE", "GND_2", True),
              ("B1", "D2"), ("B2", "D3"), ("B3", "D4"), ("B4", "D5"), ("A1", "D6"), ("A2", "D7"), ("A3", "D8"), ("A4", "D9")]
_io = {n: {"drives": "vcc"} for n in NAMES_245 if n[0] in "AB" and n[1:].isdigit()}
for cid, label, pdf, fam, spec, gen, vcc, sum_ in [
    ("74ahc245", "SN74AHC245", "sn74ahc245.pdf", "AHC (advanced high-speed CMOS)", AHC_SPEC, AHC_G, V55, "Octal bus transceiver for 2 V to 5.5 V logic, in a 20-pin SOIC. DIR picks the direction for all eight bits."),
    ("74ahct245", "SN74AHCT245", "sn74ahct245.pdf", "AHCT (advanced high-speed CMOS, TTL inputs)", AHCT_SPEC, AHCT_G, V5T, "Octal bus transceiver with TTL-level inputs, for 5 V logic, in a 20-pin SOIC. DIR picks the direction."),
]:
    add(cid, f"{label} octal bus transceiver, 3-state (SOIC-20 wide, DW)", pdf, label, "SOIC-20W", NAMES_245, _245_wires,
        _245_sk.replace("SN74AHC245", label), sum_,
        [gen, "DIR LOW: B drives A. DIR HIGH: A drives B. Channels 5 to 8 are not wired in this example."],
        f"{label} byte from B to A", vcc, spec, fam, "Eight bidirectional buffers with a shared direction input.",
        extra={**{n: {"min_high_v": 3.85 if cid == "74ahc245" else 2.0} for n in NAMES_245 if n not in _io}}, kinds={}, label_size=0.34,
        texts={"DIR": "Direction. LOW: B to A. HIGH: A to B.", "OE": "Output enable, active LOW. Tie LOW to enable."})

_595_sk = [p for p in _L2 if p["cid"] == "74lvc595"][0]["sketch"].replace("SN74LVC595A", "SN74AHC595")
_595_wires = [("VCC", "5V"), ("GND", "GND_1"), ("SER", "D2"), ("SRCLK", "D3"), ("RCLK", "D4"), ("SRCLR", "5V", True), ("OE", "GND_2", True),
              ("QA", "D5"), ("QB", "D6"), ("QC", "D7"), ("QD", "D8"), ("QE", "D9"), ("QF", "D10"), ("QG", "D11"), ("QH", "D12")]
for cid, label, pdf, fam, spec, gen, vcc in [
    ("74ahc595", "SN74AHC595", "sn74ahc595.pdf", "AHC (advanced high-speed CMOS)", AHC_SPEC, AHC_G, V55),
    ("74ahct595", "SN74AHCT595", "sn74ahct595.pdf", "AHCT (advanced high-speed CMOS, TTL inputs)", AHCT_SPEC, AHCT_G, V5T),
]:
    add(cid, f"{label} 8-bit shift register with output latches (SOIC-16, D)", pdf, label, "SOIC-16", NAMES_595, _595_wires,
        _595_sk.replace("SN74AHC595", label), "Eight-bit serial-in, parallel-out shift register with a storage latch and 3-state outputs.",
        [gen, "QH' (pin 9) is the serial output for daisy chaining; it is not a parallel output. Leave it open here.",
         "SRCLR is active LOW: tie it HIGH so the register is not cleared."],
        f"{label} shift a byte", vcc, spec, fam, "Eight-bit shift register.",
        extra={n: {"min_high_v": 3.85 if cid == "74ahc595" else 2.0} for n in NAMES_595},
        texts={"SRCLR": "Shift register clear, active LOW. Tie HIGH to keep the register.", "OE": "Output enable, active LOW. Tie LOW to enable the outputs.", "QH'": "Serial output for daisy chaining. Not a parallel output."},
        label_size=0.3)

# ---- 74AHCT gates (SOIC-14, TTL inputs)
for cid, func, expr, names, pdf, label in [
    ("74ahct00", "NAND", "!(a && b)", NAMES_00_TI, "sn74ahct00.pdf", "SN74AHCT00"),
    ("74ahct08", "AND", "a && b", NAMES_00_TI, "sn74ahct08.pdf", "SN74AHCT08"),
]:
    sk = sk_gates(f"{label} gate 1", "Gate 1 only: A on D2, B on D3, Y on D4.", expr, [(2, 3, 4)], notes="Other gates' inputs are tied to GND.")
    add(cid, f"{label} quad 2-input {func} gate, TTL inputs (SOIC-14, D)", pdf, label, "SOIC-14", names, gate_wires("1A", "1B", "1Y", UN_2), sk,
        f"Four 2-input {func} gates for 5 V logic with TTL-level inputs.", [AHCT_G, "Unused gate inputs are tied to GND."],
        f"{label} {func} test", V5T, AHCT_SPEC, "AHCT (advanced high-speed CMOS, TTL inputs)", "Four 2-input gates.", extra={n: {"min_high_v": 2.0} for n in names})
sk = sk_gates1("SN74AHCT04 inverter", "Gate 1 only: A on D2, Y on D3.", "!a", [(2, 3)], notes="Unused inputs are tied to GND.")
add("74ahct04", "SN74AHCT04 hex inverter, TTL inputs (SOIC-14, D)", "sn74ahct04.pdf", "SN74AHCT04", "SOIC-14", NAMES_04,
    [("VCC", "5V"), ("GND", "GND_1"), ("1A", "D2"), ("1Y", "D3")] + ties(["2A", "3A", "4A", "5A", "6A"], "GND"), sk,
    "Six inverters for 5 V logic with TTL-level inputs, in a 14-pin SOIC.", [AHCT_G, "Pin 2 is 1Y and pin 3 is 2A."],
    "Test an inverter", V5T, AHCT_SPEC, "AHCT (advanced high-speed CMOS, TTL inputs)", "Six inverters.", extra={n: {"min_high_v": 2.0} for n in NAMES_04})
sk = sk_gates1("SN74AHCT14 Schmitt inverter", "Gate 1 only: A on D2, Y on D3.", "!a", [(2, 3)], notes="Unused inputs are tied to GND.")
add("74ahct14", "SN74AHCT14 hex Schmitt-trigger inverter, TTL inputs (SOIC-14, D)", "sn74ahct14.pdf", "SN74AHCT14", "SOIC-14", NAMES_04,
    [("VCC", "5V"), ("GND", "GND_1"), ("1A", "D2"), ("1Y", "D3")] + ties(["2A", "3A", "4A", "5A", "6A"], "GND"), sk,
    "Six Schmitt-trigger inverters for 5 V logic with TTL-level inputs.", [AHCT_G, "Hysteresis cleans slow edges; the output is still inverted."],
    "Test a Schmitt inverter", V5T, AHCT_SPEC, "AHCT (advanced high-speed CMOS, TTL inputs)", "Six Schmitt inverters.", extra={n: {"min_high_v": 2.0} for n in NAMES_04})

# ---- 74LV (SOIC-14, 2 V to 5.5 V)
LV_G = "Inputs are CMOS-level for the supply: check the VIH at your VCC in the datasheet before driving from 3.3 V logic."
for cid, func, expr, names, un, pdf, label in [
    ("74lv00", "NAND", "!(a && b)", NAMES_00_TI, UN_2, "sn74lv00a.pdf", "SN74LV00A"),
    ("74lv08", "AND", "a && b", NAMES_00_TI, UN_2, "sn74lv08a.pdf", "SN74LV08A"),
    ("74lv32", "OR", "a || b", NAMES_00_TI, UN_2, "sn74lv32a.pdf", "SN74LV32A"),
    ("74lv86", "XOR", "a ^ b", NAMES_00_TI, UN_2, "sn74lv86a.pdf", "SN74LV86A"),
]:
    sk = sk_gates(f"{label} gate 1", "Gate 1 only: A on D2, B on D3, Y on D4.", expr, [(2, 3, 4)], notes="Other gates' inputs are tied to GND.")
    add(cid, f"{label} quad 2-input {func} gate (SOIC-14, D)", pdf, label, "SOIC-14", names, gate_wires("1A", "1B", "1Y", un), sk,
        f"Four 2-input {func} gates for 2 V to 5.5 V logic, in a 14-pin SOIC.", [LV_G, "Pin 10 is 3B and pin 8 is 3Y: the gate pins are not in numerical order."],
        f"{label} {func} test", V55, LV_SPEC if cid == "74lv00" else [], "LV (low-voltage CMOS)", "Four 2-input CMOS gates.")
for cid, func, expr, pdf, label, names in [
    ("74lv04", "inverter", "!a", "sn74lv04a.pdf", "SN74LV04A", NAMES_04),
    ("74lv14", "Schmitt-trigger inverter", "!a", "sn74lv14a.pdf", "SN74LV14A", NAMES_04),
]:
    sk = sk_gates1(f"{label} {func}", "Gate 1 only: A on D2, Y on D3.", expr, [(2, 3)], notes="Unused inputs are tied to GND.")
    add(cid, f"{label} hex {func} (SOIC-14, D)", pdf, label, "SOIC-14", names,
        [("VCC", "5V"), ("GND", "GND_1"), ("1A", "D2"), ("1Y", "D3")] + ties(["2A", "3A", "4A", "5A", "6A"], "GND"), sk,
        f"Six {func}s for 2 V to 5.5 V logic, in a 14-pin SOIC.", [LV_G, "Pin 2 is 1Y and pin 3 is 2A."],
        f"Test a {func}", V55, [], "LV (low-voltage CMOS)", f"Six {func}s.")
sk = sk_gates1("SN74LV125A buffer 1", "Buffer 1 only: A on D2, Y on D3, OE 1 tied LOW (enabled).", "a", [(2, 3)],
               notes="Buffers 2 to 4 are disabled: their OE pins are HIGH.")
add("74lv125", "SN74LV125A quad bus buffer, 3-state (SOIC-14, D)", "sn74lv125a.pdf", "SN74LV125A", "SOIC-14", NAMES_125,
    [("VCC", "5V"), ("GND", "GND_1"), ("1A", "D2"), ("1Y", "D3"), ("1OE", "GND_2", True), ("2OE", "5V", True), ("3OE", "5V", True), ("4OE", "5V", True),
     ("2A", "GND_2", True), ("3A", "GND_2", True), ("4A", "GND_2", True)], sk,
    "Four 3-state buffers for 2 V to 5.5 V logic. Each output enable is active LOW.",
    ["OE is active LOW (datasheet): a HIGH disables that buffer.", "Pin order: 1OE 1, 1A 2, 1Y 3, 2OE 4 ... 4OE 13, VCC 14."],
    "Test one buffer of four", V55, [], "LV (low-voltage CMOS)", "Four 3-state buffers.", texts={"1OE": "Output enable 1, active LOW."})

# ---- emit
if __name__ == "__main__":
    for c in PARTS3:
        make_part(c)
    print("emitted", len(PARTS3))
