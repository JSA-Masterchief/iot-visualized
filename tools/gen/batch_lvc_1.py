"""Batch lvc_1: 74LVC single/dual gates and bus buffers in SOT-23 and VSSOP packages, plus the SN74LVC1T45 / 2T45
level translators. Shared helpers for batch_lvc_2.py and batch_lvc_3.py live here.

Pin numbers and names: the "Pin Functions" table of each TI datasheet (https://www.ti.com/lit/ds/symlink/<part>.pdf),
read from the downloaded PDF text. Supply ranges: each datasheet's Recommended Operating Conditions table.
Pad centres and sizes: KiCad footprints (gitlab kicad-footprints). Body outlines are nominal package sizes.
"""
from common import S, pin, part, kicad, emit, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
ZL = 0.1  # lead thickness, mm

FP = {
    "SOT-23-5": "Package_TO_SOT_SMD.pretty/SOT-23-5.kicad_mod",
    "SOT-23-6": "Package_TO_SOT_SMD.pretty/SOT-23-6.kicad_mod",
    "VSSOP-8": "Package_SO.pretty/VSSOP-8_2.3x2mm_P0.5mm.kicad_mod",
    "SOIC-14": "Package_SO.pretty/SOIC-14_3.9x8.7mm_P1.27mm.kicad_mod",
    "SOIC-16": "Package_SO.pretty/SOIC-16_3.9x9.9mm_P1.27mm.kicad_mod",
    "SOIC-20W": "Package_SO.pretty/SOIC-20W_7.5x12.8mm_P1.27mm.kicad_mod",
}
# nominal body (across the pin rows, along the pin rows, height) in mm
BODY = {
    "SOT-23-5": (1.6, 2.9, 1.1), "SOT-23-6": (1.6, 2.9, 1.1), "VSSOP-8": (2.0, 2.1, 0.9),
    "SOIC-14": (3.9, 8.65, 1.6), "SOIC-16": (3.9, 9.9, 1.6), "SOIC-20W": (7.5, 12.8, 2.3),
}
PAD_BIG = {"SOT-23-5": (1.325, 0.6), "SOT-23-6": (1.325, 0.6), "VSSOP-8": (1.25, 0.35),
           "SOIC-14": (1.95, 0.6), "SOIC-16": (1.95, 0.6), "SOIC-20W": (2.05, 0.6)}


def sot_pads(n):
    """KiCad SOT-23-5 / SOT-23-6 pad centres, y flipped so pin 1 is at the top left (model Y is up)."""
    if n == 5:
        pts = {1: (-1.1375, 0.95), 2: (-1.1375, 0.0), 3: (-1.1375, -0.95), 4: (1.1375, -0.95), 5: (1.1375, 0.95)}
    else:
        pts = {1: (-1.1375, 0.95), 2: (-1.1375, 0.0), 3: (-1.1375, -0.95), 4: (1.1375, -0.95), 5: (1.1375, 0.0), 6: (1.1375, 0.95)}
    sx, sy = PAD_BIG["SOT-23-%d" % n]
    return [(k, x, y, sx, sy) for k, (x, y) in sorted(pts.items())]


def dual_pads(n, xpad, pitch, pkg):
    """Two rows, pins 1..n/2 down the left side from the top, then up the right side (KiCad SO / VSSOP order)."""
    h = n // 2
    sx, sy = PAD_BIG[pkg]
    out = []
    for i in range(h):
        out.append((i + 1, -xpad, (h - 1) * pitch / 2 - i * pitch, sx, sy))
    for j in range(h):
        out.append((h + j + 1, xpad, -(h - 1) * pitch / 2 + j * pitch, sx, sy))
    return out


def pads_for(pkg):
    if pkg == "SOT-23-5":
        return sot_pads(5)
    if pkg == "SOT-23-6":
        return sot_pads(6)
    if pkg == "VSSOP-8":
        return dual_pads(8, 1.4, 0.5, pkg)
    if pkg == "SOIC-14":
        return dual_pads(14, 2.475, 1.27, pkg)
    if pkg == "SOIC-16":
        return dual_pads(16, 2.475, 1.27, pkg)
    if pkg == "SOIC-20W":
        return dual_pads(20, 4.65, 1.27, pkg)
    raise ValueError(pkg)


def build_src(cid, pkg, label, label_size, doc):
    """build.py text: pads as boxes, body box, pin-1 dot, pin anchors at pad centres, die and notch part anchors."""
    pads = pads_for(pkg)
    w, l, h = BODY[pkg]
    pads_r = [(n, round(x, 4), round(y, 4), sx, sy) for (n, x, y, sx, sy) in pads]
    return f'''
    """{doc}
    Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes are from the KiCad footprint
    {FP[pkg]} (exact). The body box is the nominal {pkg} size (approximate); the marking is illustrative."""
    import kit, fam
    kit.start()
    P = kit.palette()
    PADS = {pads_r!r}
    W, L, H = {w}, {l}, {h}
    for n, x, y, sx, sy in PADS:
        kit.box("lead", sx, sy, {ZL}, x, y, 0.0, P["tin"])
    kit.box("body", W, L, H, 0, 0, {ZL}, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
    kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, {ZL} + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
    fam.chip_text({label!r}, {label_size}, 0, 0, {ZL} + H + 0.01)
    for n, x, y, sx, sy in PADS:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
    kit.part_anchor("die", 0, 0, {ZL} + H + 1.0)
    kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, {ZL} + H + 0.2)
    kit.export()
    '''


def _with_ids(src, ids):
    return src.replace("    kit.start()\n", f"    kit.start()\n    PIN_IDS = {ids!r}\n", 1)


# ------------------------------------------------------------------ pins
def infer_kind(name):
    if name == "GND":
        return "gnd"
    if name == "VCC" or name.startswith("VCC"):
        return "vcc"
    if name == "NC":
        return "nc"
    if "OE" in name or name.endswith(("A", "B", "DIR")) or name in ("G", "S"):
        return "in"
    if name.endswith("Y") or name.endswith("Q"):
        return "out"
    return "in"


def pid_of(nm):
    """Pin id: letters, digits and underscore only (the pin's printed name is kept in 'name')."""
    return nm.replace("/", "_").replace("'", "p")


def pins_from_names(names, kinds=None, texts=None, extra=None):
    """names: pin names in pin-number order. Returns the pin spec list used by make_part."""
    out = []
    for i, nm in enumerate(names, start=1):
        k = (kinds or {}).get(nm, infer_kind(nm))
        out.append(dict(num=i, pid=pid_of(nm), name=nm, kind=k, text=(texts or {}).get(nm, ""), extra=(extra or {}).get(nm, {})))
    return out


GEN_TEXT = {
    "in": "Logic input. Any voltage from GND up to the supply is read as a 0 or 1 by the device's input thresholds.",
    "out": "Logic output. It swings between GND and the VCC pin's voltage (push-pull).",
    "od": "Open-drain output. It can only pull LOW; a pull-up resistor to a supply holds it HIGH.",
    "nc": "No internal connection. Leave it open.",
}


def mkpins(c):
    lo, hi = c["vcc"]
    out = []
    for p in c["pins"]:
        tags = [f"pin {p['num']}"]
        kind, nm = p["kind"], p["name"]
        if kind == "vcc":
            d = pin(p["pid"], nm, "power", f"Supply, {lo:g} V to {hi:g} V (datasheet recommended range). Put a 100 nF capacitor between this pin and GND, close to the chip.", tags, accepts=[lo, hi])
        elif kind == "gnd":
            d = pin(p["pid"], nm, "gnd", "Ground.", tags)
        elif kind == "in":
            d = pin(p["pid"], nm, "sig_in", p["text"] or GEN_TEXT["in"], tags, **p["extra"])
        elif kind == "out":
            d = pin(p["pid"], nm, "sig_out", p["text"] or GEN_TEXT["out"], tags, drives_v="vcc")
        elif kind == "od":
            d = pin(p["pid"], nm, "sig_out", p["text"] or GEN_TEXT["od"], tags)
        elif kind == "io":
            d = pin(p["pid"], nm, "io", p["text"], tags, drives_v=p["extra"]["drives"])
        elif kind == "nc":
            d = pin(p["pid"], nm, "nc", p["text"] or GEN_TEXT["nc"], tags)
        else:
            raise ValueError(kind)
        out.append(d)
    return out


def W(pid, board_pin, tie=False):
    d = dict(pin=pid, to=f"{UNO}:{board_pin}")
    if tie:
        d["tie"] = True
    return d


def make_part(c):
    """c keys: cid, name, pkg, pdf, label, label_size, vcc (lo, hi), vcc_wire ('3V3' or '5V'), logic_v,
    pins (from pins_from_names), wires [(pin id, board pin[, True to tie])], summary, specs (extra rows),
    gotchas, inside, sketch_name, sketch, title, used_for, notes."""
    pkg = c["pkg"]
    lo, hi = c["vcc"]
    ids = [p["pid"] for p in c["pins"]]
    specs = [["Supply", f"{lo:g} V to {hi:g} V (datasheet recommended range)"]] + c["specs"] + [["Package", f"{pkg}"]]
    wires = []
    for w in c["wires"]:
        if len(w) == 3:
            wires.append(W(pid_of(w[0]), w[1], tie=True))
        else:
            wires.append(W(pid_of(w[0]), w[1]))
    data = dict(
        name=c["name"], category="ic", summary=c["summary"], interfaces=["Logic"], camera=[14, 26, 30],
        specs=specs, pins=mkpins(c),
        parts=[part("die", "Silicon die", c["inside"]),
               part("notch", "Pin 1 marker", "The dot on the top left of the package marks pin 1. Pin numbers count from it.")],
        gotchas=c["gotchas"],
        model_notes=(f"Pad centres and sizes follow KiCad's {FP[pkg].split('/')[-1][:-10]} footprint (exact pad geometry). "
                     f"The body is the nominal {pkg} outline; the marking and the exact lead shape are approximate. "
                     f"Pin numbers and names follow the TI datasheet's Pin Functions table. {c.get('notes', '')}").strip(),
        sources=[S(f"TI {c['label']} datasheet (PDF)", TI + c["pdf"], c["used_for"]),
                 kicad(FP[pkg], "pad centres and sizes")],
        code=dict(title=c["title"], fqbn="arduino:avr:uno", libraries=[]),
        logic_v=c["logic_v"],
        wiring=wires,
    )
    doc = f"{c['name']}, {pkg}."
    build = _with_ids(build_src(c["cid"], pkg, c["label"], c["label_size"], doc), ids)
    emit(c["cid"], build, data, c["sketch_name"], c["sketch"])


# ------------------------------------------------------------------ sketches
def sk_gates(title, desc, expr, gates, od=False, notes=""):
    """2-input gates. gates: list of (A pin, B pin, Y pin) as Uno pin names; the Uno side is wired in order."""
    n = len(gates)
    a = ", ".join(str(g[0]) for g in gates)
    b = ", ".join(str(g[1]) for g in gates)
    y = ", ".join(str(g[2]) for g in gates)
    pm = "INPUT_PULLUP" if od else "INPUT"
    return f'''// {title}
// {desc}
// {notes}
// The sketch drives every A and B combination and checks Y against the truth table.
const int N = {n};
const int A_PIN[N] = {{{a}}};
const int B_PIN[N] = {{{b}}};
const int Y_PIN[N] = {{{y}}};

void setup() {{
  Serial.begin(9600);
  for (int g = 0; g < N; g++) {{
    pinMode(A_PIN[g], OUTPUT);
    pinMode(B_PIN[g], OUTPUT);
    pinMode(Y_PIN[g], {pm});
  }}
}}

void loop() {{
  for (int g = 0; g < N; g++) {{
    Serial.print("gate "); Serial.println(g + 1);
    for (int a = 0; a <= 1; a++) {{
      for (int b = 0; b <= 1; b++) {{
        digitalWrite(A_PIN[g], a);
        digitalWrite(B_PIN[g], b);
        delay(5);
        int y = digitalRead(Y_PIN[g]);
        int expected = {expr};
        Serial.print(a); Serial.print(" "); Serial.print(b);
        Serial.print(" -> "); Serial.print(y);
        Serial.println(y == expected ? "  ok" : "  MISMATCH");
      }}
    }}
  }}
  delay(3000);
}}
'''


def sk_gates1(title, desc, expr, gates, notes="", od=False):
    """1-input gates (buffers, inverters). gates: list of (A pin, Y pin)."""
    n = len(gates)
    a = ", ".join(str(g[0]) for g in gates)
    y = ", ".join(str(g[1]) for g in gates)
    pm = "INPUT_PULLUP" if od else "INPUT"
    return f'''// {title}
// {desc}
// {notes}
// The sketch drives A HIGH and LOW and checks Y against the truth table.
const int N = {n};
const int A_PIN[N] = {{{a}}};
const int Y_PIN[N] = {{{y}}};

void setup() {{
  Serial.begin(9600);
  for (int g = 0; g < N; g++) {{
    pinMode(A_PIN[g], OUTPUT);
    pinMode(Y_PIN[g], {pm});
  }}
}}

void loop() {{
  for (int g = 0; g < N; g++) {{
    Serial.print("gate "); Serial.println(g + 1);
    for (int a = 0; a <= 1; a++) {{
      digitalWrite(A_PIN[g], a);
      delay(5);
      int y = digitalRead(Y_PIN[g]);
      int expected = {expr};
      Serial.print(a); Serial.print(" -> "); Serial.print(y);
      Serial.println(y == expected ? "  ok" : "  MISMATCH");
    }}
  }}
  delay(3000);
}}
'''


def sk_translator(title, desc, chans, notes=""):
    """Level translator, DIR tied HIGH (A to B). chans: list of (A pin on Uno, B pin on Uno)."""
    n = len(chans)
    a = ", ".join(str(c[0]) for c in chans)
    b = ", ".join(str(c[1]) for c in chans)
    return f'''// {title}
// {desc}
// {notes}
// DIR is tied HIGH, so data goes from the A side (5 V) to the B side (3.3 V).
const int N = {n};
const int A_PIN[N] = {{{a}}};
const int B_PIN[N] = {{{b}}};

void setup() {{
  Serial.begin(9600);
  for (int c = 0; c < N; c++) {{
    pinMode(A_PIN[c], OUTPUT);
    pinMode(B_PIN[c], INPUT);
  }}
}}

void loop() {{
  for (int v = 0; v <= 1; v++) {{
    for (int c = 0; c < N; c++) digitalWrite(A_PIN[c], v);
    delay(5);
    Serial.print("A="); Serial.print(v); Serial.print(" -> B=");
    for (int c = 0; c < N; c++) Serial.print(digitalRead(B_PIN[c]));
    Serial.println();
  }}
  delay(2000);
}}
'''


def sk_ff(title, desc, notes=""):
    return f'''// {title}
// {desc}
// {notes}
// CLK on D2, D on D3, Q on D4. The sketch loads a value on D and pulses CLK, so Q follows D on each rising edge.
const int CLK_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

void pulse() {{
  digitalWrite(CLK_PIN, LOW);
  delay(2);
  digitalWrite(CLK_PIN, HIGH);   // rising edge captures D
  delay(2);
  digitalWrite(CLK_PIN, LOW);
}}

void setup() {{
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}}

void loop() {{
  int pattern[4] = {{1, 0, 1, 1}};
  for (int i = 0; i < 4; i++) {{
    digitalWrite(D_PIN, pattern[i]);
    delay(2);
    pulse();
    delay(2);
    Serial.print("D="); Serial.print(pattern[i]);
    Serial.print(" -> Q="); Serial.println(digitalRead(Q_PIN));
  }}
  delay(2000);
}}
'''


# ------------------------------------------------------------------ parts (this file)
# ------------------------------------------------------------------ parts
LVC_V = (1.65, 5.5)


PARTS = []


def add1g(cid, title, pdf, label, names, kinds, texts, sketch_text, wires_fn, summary, gotchas, drive=False, pkg="SOT-23-5", func_name="gate"):
    pins = pins_from_names(names, kinds=kinds, texts=texts)
    wires = [("VCC", "3V3"), ("GND", "GND_1")] + wires_fn
    PARTS.append(dict(
        cid=cid, name=title, pkg=pkg, pdf=pdf, label=label, label_size=0.36,
        vcc=LVC_V, logic_v=3.3, pins=pins, wires=wires, summary=summary,
        specs=[["Logic family", "LVC (low-voltage CMOS)"]] + ([["Output drive", "24 mA at 3 V (datasheet Recommended Operating Conditions, IOH and IOL)"]] if drive else []),
        gotchas=gotchas, inside="A CMOS gate made of a few transistors. The output stage drives the pin high or low.",
        sketch_name="test_" + cid, sketch=sketch_text, title=sketch_text[1:].split("\n")[0].strip(), used_for="pin table (Pin Functions, DBV column), Recommended Operating Conditions (supply range)" + (", IOH and IOL" if drive else ""),
        notes="", ))



# ---- SN74LVC1G two-input gates (SOT-23-5, DBV)
for cid, func, expr, pdf, label, summ, gots, od in [
    ("74lvc1g00", "NAND", "!(a && b)", "sn74lvc1g00.pdf", "SN74LVC1G00", "Single 2-input NAND gate in a 5-pin package. Y is LOW only when both inputs are HIGH.", ["Pin order is A, B, GND, Y, VCC: pin 3 is ground and pin 5 is the supply, which is not the order of a 74-series DIP.", "An unused input must not float. Tie it to GND or VCC."], False),
    ("74lvc1g02", "NOR", "!(a || b)", "sn74lvc1g02.pdf", "SN74LVC1G02", "Single 2-input NOR gate in a 5-pin package. Y is HIGH only when both inputs are LOW.", ["Pin order is A, B, GND, Y, VCC (pin 3 ground, pin 5 supply). Check the pin number before you wire it.", "An unused input must not float. Tie it to GND or VCC."], False),
    ("74lvc1g08", "AND", "a && b", "sn74lvc1g08.pdf", "SN74LVC1G08", "Single 2-input AND gate in a 5-pin package. Y is HIGH only when both inputs are HIGH.", ["Pin order is A, B, GND, Y, VCC. Pin 4 is the output, not pin 3.", "An unused input must not float. Tie it to GND or VCC."], False),
    ("74lvc1g32", "OR", "a || b", "sn74lvc1g32.pdf", "SN74LVC1G32", "Single 2-input OR gate in a 5-pin package. Y is HIGH when either input is HIGH.", ["Pin order is A, B, GND, Y, VCC. Pin 4 is the output.", "The datasheet says 5 V supply operation is supported, but this sketch runs at 3.3 V."], False),
    ("74lvc1g86", "XOR", "a ^ b", "sn74lvc1g86.pdf", "SN74LVC1G86", "Single 2-input exclusive-OR gate in a 5-pin package. Y is HIGH when the inputs differ.", ["Pin order is A, B, GND, Y, VCC. Pin 4 is the output.", "An unused input must not float. Tie it to GND or VCC."], False),
    ("74lvc1g38", "NAND, open-drain output", "!(a && b)", "sn74lvc1g38.pdf", "SN74LVC1G38", "Single 2-input NAND gate with an open-drain output. It can pull Y LOW but cannot drive it HIGH; a pull-up resistor makes the HIGH.", ["Open drain: Y needs a pull-up to a supply (the sketch uses the Uno internal pull-up). Without it Y floats.", "Pin order is A, B, GND, Y, VCC. Pin 4 is Y."], True),
]:
    names = ["A", "B", "GND", "Y", "VCC"]
    kinds = {"Y": "od"} if od else {}
    texts = {"Y": "Open-drain output. It pulls LOW only; a pull-up resistor to a supply holds it HIGH."} if od else {}
    sk = sk_gates(f"SN74LVC1G{cid[-2:]} {func} gate", f"{func} of A (D2) and B (D3), read on Y (D4).", expr, [(2, 3, 4)], od=od,
                  notes="VCC on 3V3, GND on GND.")
    add1g(cid, f"{label} single {func} gate (SOT-23-5, DBV)", pdf, label, names, kinds, texts, sk,
          [("A", "D2"), ("B", "D3"), ("Y", "D4")], summ, gots, func_name=func)

# ---- one-input gates
for cid, func, expr, pdf, label, summ, gots, od, oetie in [
    ("74lvc1g04", "inverter", "!a", "sn74lvc1g04.pdf", "SN74LVC1G04", "Single inverter gate in a 5-pin package (pin 1 is not connected). Y is the opposite of A.", ["Pin 1 is not connected. Pins 2 to 5 are A, GND, Y, VCC.", "Pin 3 is ground and pin 5 is the supply, so the order differs from a DIP."], False, None),
    ("74lvc1g14", "Schmitt-trigger inverter", "!a", "sn74lvc1g14.pdf", "SN74LVC1G14", "Single Schmitt-trigger inverter. Its input has hysteresis, so it cleans up slow or noisy edges.", ["Pin 1 is not connected. Pins 2 to 5 are A, GND, Y, VCC.", "The hysteresis makes it useful for slow edges; a plain inverter would chatter on them."], False, None),
    ("74lvc1g17", "Schmitt-trigger buffer", "a", "sn74lvc1g17.pdf", "SN74LVC1G17", "Single non-inverting Schmitt-trigger buffer. Y follows A with hysteresis.", ["Pin 1 is not connected. Pins 2 to 5 are A, GND, Y, VCC.", "Unlike the 1G14 inverter, Y is not inverted."], False, None),
    ("74lvc1g07", "buffer with open-drain output", "a", "sn74lvc1g07.pdf", "SN74LVC1G07", "Single buffer with an open-drain output. Y pulls LOW when A is LOW and is released when A is HIGH.", ["Open drain: Y needs a pull-up resistor to its load's supply. The sketch uses the Uno internal pull-up.", "Pin 1 is not connected. Pins 2 to 5 are A, GND, Y, VCC."], True, None),
    ("74lvc1g125", "bus buffer, 3-state output (OE active LOW)", "a", "sn74lvc1g125.pdf", "SN74LVC1G125", "Single buffer with a 3-state output. With OE LOW, Y follows A; with OE HIGH, Y is high impedance.", ["OE is active LOW: tie it to GND to enable the buffer. A HIGH on OE disconnects Y.", "Pin 1 is OE, pin 2 is A, pin 4 is Y. Pin 1 is the enable, not a data input."], False, ("GND_2",)),
    ("74lvc1g126", "bus buffer, 3-state output (OE active HIGH)", "a", "sn74lvc1g126.pdf", "SN74LVC1G126", "Single buffer with a 3-state output. With OE HIGH, Y follows A; with OE LOW, Y is high impedance.", ["OE is active HIGH: tie it to VCC to enable the buffer. Tying it LOW disconnects Y.", "Pin 1 is OE, pin 2 is A, pin 4 is Y. This is the opposite polarity of the 1G125."], False, ("3V3",)),
    ("74lvc1g240", "inverting buffer, 3-state output (OE active LOW)", "!a", "sn74lvc1g240.pdf", "SN74LVC1G240", "Single inverting buffer with a 3-state output. With OE LOW, Y is NOT A; with OE HIGH, Y is high impedance.", ["OE is active LOW: tie it to GND to enable. The output inverts A.", "Pin 1 is OE, pin 2 is A, pin 4 is Y."], False, ("GND_2",)),
]:
    names = ["OE", "A", "GND", "Y", "VCC"] if oetie else ["NC", "A", "GND", "Y", "VCC"] if od or func in ("inverter", "Schmitt-trigger inverter", "Schmitt-trigger buffer") else ["A", "GND", "Y", "VCC"]
    if cid in ("74lvc1g07",):
        names = ["NC", "A", "GND", "Y", "VCC"]
    if oetie:
        names = ["OE", "A", "GND", "Y", "VCC"]
    elif cid in ("74lvc1g04", "74lvc1g14", "74lvc1g17", "74lvc1g07"):
        names = ["NC", "A", "GND", "Y", "VCC"]
    kinds = {"Y": "od"} if od else {}
    texts = {"Y": "Open-drain output. It pulls LOW only; a pull-up resistor holds it HIGH."} if od else {}
    if oetie:
        kinds["OE"] = "in"
        texts["OE"] = "Output enable, " + ("active LOW: LOW enables Y, HIGH disconnects it." if "125" in cid or "240" in cid else "active HIGH: HIGH enables Y, LOW disconnects it.")
    sk = sk_gates1(f"{label} {func}", f"{func} of A (D2), read on Y (D3).", expr, [(2, 3)], od=od,
                   notes=("OE is tied to " + ("GND" if "125" in cid or "240" in cid else "3V3") + " so the buffer is enabled.") if oetie else "VCC on 3V3, GND on GND.")
    wires = [("A", "D2"), ("Y", "D3")] + ([("OE", oetie[0], True)] if oetie else [])
    add1g(cid, f"{label} single {func} (SOT-23-5, DBV)", pdf, label, names, kinds, texts, sk, wires, summ, gots, func_name=func)

# ---- 2G dual parts (VSSOP-8 DCU)
for cid, func, expr, pdf, label, summ, gots, drv in [
    ("74lvc2g00", "NAND", "!(a && b)", "sn74lvc2g00.pdf", "SN74LVC2G00", "Dual 2-input NAND gate in an 8-pin package: two gates, each with its own A, B and Y.", ["Pin order: 1A 1, 1B 2, 2Y 3, GND 4, 2A 5, 2B 6, 1Y 7, VCC 8. The outputs are on pins 3 and 7, not next to their inputs.", "Unused inputs must not float."], True),
    ("74lvc2g08", "AND", "a && b", "sn74lvc2g08.pdf", "SN74LVC2G08", "Dual 2-input AND gate in an 8-pin package.", ["Pin order: 1A 1, 1B 2, 1Y 7, 2A 5, 2B 6, 2Y 3, GND 4, VCC 8.", "Unused inputs must not float."], False),
    ("74lvc2g32", "OR", "a || b", "sn74lvc2g32.pdf", "SN74LVC2G32", "Dual 2-input OR gate in an 8-pin package.", ["Pin order: 1A 1, 1B 2, 1Y 7, 2A 5, 2B 6, 2Y 3, GND 4, VCC 8.", "Unused inputs must not float."], False),
]:
    names = ["1A", "1B", "2Y", "GND", "2A", "2B", "1Y", "VCC"]
    sk = sk_gates(f"SN74LVC2G{cid[-2:]} {func}", f"Two {func} gates: gate 1 uses D2, D3, D4; gate 2 uses D5, D6, D7.", expr,
                  [(2, 3, 4), (5, 6, 7)], notes="VCC on 3V3, GND on GND.")
    PARTS.append(dict(cid=cid, name=f"{label} dual {func} gate (VSSOP-8, DCU)", pkg="VSSOP-8", pdf=pdf, label=label, label_size=0.3,
                      vcc=LVC_V, logic_v=3.3, pins=pins_from_names(names), summary=summ,
                      wires=[("VCC", "3V3"), ("GND", "GND_1"), ("1A", "D2"), ("1B", "D3"), ("1Y", "D4"), ("2A", "D5"), ("2B", "D6"), ("2Y", "D7")],
                      specs=[["Logic family", "LVC (low-voltage CMOS)"]] + ([["Output drive", "24 mA at 3 V (datasheet Recommended Operating Conditions, IOH and IOL)"]] if drv else []),
                      gotchas=gots, inside="Two CMOS gates sharing the VCC and GND pins.", sketch_name="test_" + cid, sketch=sk,
                      title=f"Test a dual {func} gate", used_for="pin table (Pin Functions, DCU), Recommended Operating Conditions (supply range)" + (", IOH and IOL" if drv else ""), notes=""))

for cid, func, expr, pdf, label, summ, gots in [
    ("74lvc2g04", "inverter", "!a", "sn74lvc2g04.pdf", "SN74LVC2G04", "Dual inverter in a 6-pin SOT-23 package: two inverters, each with its own A and Y.", ["Pin order: 1A 1, GND 2, 2A 3, 2Y 4, VCC 5, 1Y 6. Ground is on pin 2, not pin 4.", "Pin 6 is the output of gate 1; pin 4 is the output of gate 2."]),
    ("74lvc2g14", "Schmitt-trigger inverter", "!a", "sn74lvc2g14.pdf", "SN74LVC2G14", "Dual Schmitt-trigger inverter in a 6-pin SOT-23 package. Each input has hysteresis.", ["Pin order: 1A 1, GND 2, 2A 3, 2Y 4, VCC 5, 1Y 6, the same as the 2G04.", "Hysteresis helps with slow edges, but the output still follows the input inverted."]),
]:
    names = ["1A", "GND", "2A", "2Y", "VCC", "1Y"]
    sk = sk_gates1(f"SN74LVC2G{cid[-2:]} {func}", "Gate 1 (D2 to D3) and gate 2 (D4 to D5).", expr, [(2, 3), (4, 5)], notes="VCC on 3V3, GND on GND.")
    PARTS.append(dict(cid=cid, name=f"{label} dual {func} (SOT-23-6, DBV)", pkg="SOT-23-6", pdf=pdf, label=label, label_size=0.3,
                      vcc=LVC_V, logic_v=3.3, pins=pins_from_names(names), summary=summ,
                      wires=[("VCC", "3V3"), ("GND", "GND_1"), ("1A", "D2"), ("1Y", "D3"), ("2A", "D4"), ("2Y", "D5")],
                      specs=[["Logic family", "LVC (low-voltage CMOS)"]], gotchas=gots, inside="Two CMOS inverters sharing the VCC and GND pins.",
                      sketch_name="test_" + cid, sketch=sk, title=f"Test a dual {func}", used_for="pin table (Pin Functions), Recommended Operating Conditions (supply range)", notes=""))

PARTS.append(dict(cid="74lvc2g74", name="SN74LVC2G74 single D flip-flop with clear and preset (VSSOP-8, DCU)", pkg="VSSOP-8", pdf="sn74lvc2g74.pdf", label="SN74LVC2G74", label_size=0.3,
    vcc=LVC_V, logic_v=3.3, pins=pins_from_names(["CLK", "D", "QBAR", "GND", "Q", "CLR", "PRE", "VCC"], kinds={"QBAR": "out", "Q": "out"},
                                                 texts={"CLK": "Clock. Q takes the value of D on the rising edge of CLK.", "CLR": "Clear, active LOW. Pulling it LOW sets Q LOW.", "PRE": "Preset, active LOW. Pulling it LOW sets Q HIGH."}),
    wires=[("VCC", "3V3"), ("GND", "GND_1"), ("CLK", "D2"), ("D", "D3"), ("Q", "D4"), ("CLR", "3V3", True), ("PRE", "3V3", True)],
    summary="A single positive-edge D flip-flop with active-LOW clear and preset, in an 8-pin VSSOP. The datasheet title says single; the pin table has one flip-flop.",
    specs=[["Logic family", "LVC (low-voltage CMOS)"]],
    gotchas=["Clear and preset are active LOW and are tied HIGH here so the flip-flop runs normally.", "Pin 3 is the inverted output (QBAR) and pin 5 is Q. The sketch reads Q on pin 5 (D4 on the Uno)."],
    inside="A D flip-flop with clear and preset inputs.", sketch_name="test_74lvc2g74", sketch=sk_ff("SN74LVC2G74 D flip-flop", "Loads D and clocks it into Q."),
    title="Clock a D flip-flop", used_for="pin table (Pin Functions, DCU column), function table, Recommended Operating Conditions (supply range)", notes=""))

PARTS.append(dict(cid="74lvc2g125", name="SN74LVC2G125 dual buffer, 3-state (OE active LOW) (VSSOP-8, DCU)", pkg="VSSOP-8", pdf="sn74lvc2g125.pdf", label="SN74LVC2G125", label_size=0.3,
    vcc=LVC_V, logic_v=3.3, pins=pins_from_names(["1OE", "1A", "2Y", "GND", "2A", "1Y", "2OE", "VCC"], texts={"1OE": "Output enable 1, active LOW. Tie LOW to enable buffer 1.", "2OE": "Output enable 2, active LOW. Tie LOW to enable buffer 2."}),
    wires=[("VCC", "3V3"), ("GND", "GND_1"), ("1A", "D2"), ("1Y", "D3"), ("2A", "D4"), ("2Y", "D5"), ("1OE", "GND_2", True), ("2OE", "GND_2", True)],
    summary="Two buffers with 3-state outputs and active-LOW output enables, in an 8-pin VSSOP.",
    specs=[["Logic family", "LVC (low-voltage CMOS)"]],
    gotchas=["OE is active LOW: a HIGH on OE puts that output in high impedance.", "Pin 6 is output 1 and pin 3 is output 2. They are not next to their inputs."],
    inside="Two 3-state buffer stages.", sketch_name="test_74lvc2g125", sketch=sk_gates1("SN74LVC2G125 dual buffer", "Buffer 1 (D2 to D3) and buffer 2 (D4 to D5). Both OE pins are tied LOW (enabled).", "a", [(2, 3), (4, 5)], notes="OE pins 1 and 7 are tied to GND."),
    title="Test two buffers", used_for="pin table (Pin Functions, DCU), function table, Recommended Operating Conditions (supply range)", notes=""))

PARTS.append(dict(cid="74lvc2g126", name="SN74LVC2G126 dual buffer, 3-state (OE active HIGH) (VSSOP-8, DCU)", pkg="VSSOP-8", pdf="sn74lvc2g126.pdf", label="SN74LVC2G126", label_size=0.3,
    vcc=LVC_V, logic_v=3.3, pins=pins_from_names(["1OE", "1A", "2Y", "GND", "2A", "1Y", "2OE", "VCC"], texts={"1OE": "Output enable 1, active HIGH. Tie HIGH to enable buffer 1.", "2OE": "Output enable 2, active HIGH. Tie HIGH to enable buffer 2."}),
    wires=[("VCC", "3V3"), ("GND", "GND_1"), ("1A", "D2"), ("1Y", "D3"), ("2A", "D4"), ("2Y", "D5"), ("1OE", "3V3", True), ("2OE", "3V3", True)],
    summary="Two buffers with 3-state outputs and active-HIGH output enables, in an 8-pin VSSOP.",
    specs=[["Logic family", "LVC (low-voltage CMOS)"]],
    gotchas=["OE is active HIGH: tie it to VCC to enable. This is the reverse of the 2G125.", "Pin 6 is output 1 and pin 3 is output 2."],
    inside="Two 3-state buffer stages.", sketch_name="test_74lvc2g126", sketch=sk_gates1("SN74LVC2G126 dual buffer", "Buffer 1 (D2 to D3) and buffer 2 (D4 to D5). Both OE pins are tied HIGH (enabled).", "a", [(2, 3), (4, 5)], notes="OE pins 1 and 7 are tied to 3V3."),
    title="Test two buffers", used_for="pin table (Pin Functions, DCU), function table, Recommended Operating Conditions (supply range)", notes=""))

# ---- level translators (dual supply, DIR tied HIGH: A to B)
PARTS.append(dict(cid="74lvc1t45", name="SN74LVC1T45 1-bit level translator (SOT-23-6, DBV)", pkg="SOT-23-6", pdf="sn74lvc1t45.pdf",
    label="SN74LVC1T45", label_size=0.3, vcc=LVC_V, logic_v=3.3,
    pins=pins_from_names(["VCCA", "GND", "A", "B", "DIR", "VCCB"], kinds={"A": "io", "B": "io"},
                         texts={"VCCA": "A-side supply, 1.65 V to 5.5 V. A is referenced to this pin.", "VCCB": "B-side supply, 1.65 V to 5.5 V. B is referenced to this pin.",
                                "A": "A port, referenced to VCCA (5 V in this wiring).", "B": "B port, referenced to VCCB (3.3 V in this wiring).",
                                "DIR": "Direction. HIGH: A drives B. LOW: B drives A."},
                         extra={"A": {"drives": 5.0}, "B": {"drives": 3.3}}),
    wires=[("VCCA", "5V"), ("GND", "GND_1"), ("A", "D2"), ("B", "D4"), ("DIR", "5V", True), ("VCCB", "3V3")],
    summary="One-bit bus translator between two supplies from 1.65 V to 5.5 V. Here A runs at 5 V (the Uno side) and B at 3.3 V.",
    specs=[["Supplies", "VCCA and VCCB each 1.65 V to 5.5 V (datasheet Recommended Operating Conditions)"]],
    gotchas=["DIR HIGH sends A to B. DIR LOW sends B to A. Tie it to one rail; do not leave it floating.", "The translator follows the supply on each side: if VCCB is 3.3 V, B only swings to 3.3 V."],
    inside="A two-supply bus transceiver with direction control.", sketch_name="test_74lvc1t45",
    sketch=sk_translator("SN74LVC1T45 level translator", "A on D2 (5 V side), B read on D4 (3.3 V side).", [(2, 4)]),
    title="Shift a 5 V signal down to 3.3 V", used_for="pin table (Pin Functions, DBV column), Recommended Operating Conditions (VCCA and VCCB)", notes=""))

PARTS.append(dict(cid="74lvc2t45", name="SN74LVC2T45 2-bit level translator (VSSOP-8, DCU)", pkg="VSSOP-8", pdf="sn74lvc2t45.pdf",
    label="SN74LVC2T45", label_size=0.28, vcc=LVC_V, logic_v=3.3,
    pins=pins_from_names(["VCCA", "A1", "A2", "GND", "DIR", "B2", "B1", "VCCB"], kinds={"A1": "io", "A2": "io", "B1": "io", "B2": "io"},
                         texts={"VCCA": "A-side supply, 1.65 V to 5.5 V.", "VCCB": "B-side supply, 1.65 V to 5.5 V.", "DIR": "Direction. HIGH: A drives B. LOW: B drives A.",
                                "A1": "A channel 1, referenced to VCCA.", "A2": "A channel 2, referenced to VCCA.", "B1": "B channel 1, referenced to VCCB.", "B2": "B channel 2, referenced to VCCB."},
                         extra={"A1": {"drives": 5.0}, "A2": {"drives": 5.0}, "B1": {"drives": 3.3}, "B2": {"drives": 3.3}}),
    wires=[("VCCA", "5V"), ("GND", "GND_1"), ("A1", "D2"), ("A2", "D3"), ("DIR", "5V", True), ("B1", "D4"), ("B2", "D5"), ("VCCB", "3V3")],
    summary="Two-bit bus translator between two supplies from 1.65 V to 5.5 V. Here channel A is at 5 V and channel B at 3.3 V.",
    specs=[["Supplies", "VCCA and VCCB each 1.65 V to 5.5 V (datasheet Recommended Operating Conditions)"]],
    gotchas=["DIR HIGH sends A to B; DIR LOW sends B to A. The direction applies to both channels.", "Pin 1 is VCCA and pin 8 is VCCB. The pin order is not the same as a 2-bit gate."],
    inside="A two-supply, two-bit bus transceiver with a shared direction input.", sketch_name="test_74lvc2t45",
    sketch=sk_translator("SN74LVC2T45 level translator", "Two channels: A1 on D2 to B1 on D4, A2 on D3 to B2 on D5.", [(2, 4), (3, 5)]),
    title="Shift two 5 V signals down to 3.3 V", used_for="pin table (Pin Functions, DCT/DCU column), Recommended Operating Conditions (VCCA and VCCB)", notes=""))


# ------------------------------------------------------------------ emit
if __name__ == "__main__":
    for c in PARTS:
        make_part(c)
    print("emitted", len(PARTS))
