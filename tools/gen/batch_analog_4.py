"""Batch analog_4: TL071 (DIP-8), LM2901 (DIP-14, comparator), TDA2050 (5-lead Multiwatt, same figure as TDA2030),
LM4875 (SOIC-8 audio amp) and TLV3501 (SOIC-8 comparator).
Pin numbers come from each datasheet's pin table or pin drawing (text extracted with PyMuPDF; LM4875 and TDA2050
drawings rendered and read). Recommended supply ranges come from each datasheet's Recommended Operating Conditions
table (LM2901: Non-B, non-V devices, table 6.5). SMD pad centres and sizes are parsed from the KiCad footprint file
(Package_SO SOIC-8_3.9x4.9mm_P1.27mm), read at generation time from the scratchpad copy."""
import re
from pathlib import Path
from common import S, pin, part, kicad, emit, dip_build, dip_parts, UNO

TI = "https://www.ti.com/lit/ds/symlink/"
ST = "https://www.st.com/resource/en/datasheet/"
FQBN = "arduino:avr:uno"
KMOD = Path("C:/Users/Admin/AppData/Local/Temp/claude/f71a20a9200e4bbb/2beec7d4-d20b-437a-a291-7b8834ec33c7/scratchpad/agents/analog/kicad")
DIP = {8: "Package_DIP.pretty/DIP-8_W7.62mm.kicad_mod", 14: "Package_DIP.pretty/DIP-14_W7.62mm.kicad_mod"}
SO8 = "Package_SO.pretty/SOIC-8_3.9x4.9mm_P1.27mm.kicad_mod"
TO220_5 = kicad("Package_TO_SOT_THT.pretty/TO-220-5_Vertical.kicad_mod", "5-lead spacing (1.7 mm pitch), body outline")
BODY_SO8 = (3.9, 4.9, 1.6)   # nominal SOIC-8 body across pins, along pins, height (mm)
ZL = 0.1


def dip(cid, name, summary, pins, label, vendor, inside, specs, gotchas, sources, code_title, sketch_name, sketch,
        interfaces=(), sub="", note="", wiring=None, category="ic"):
    n = len(pins)
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces),
                camera=[14, 26, 30], specs=specs, pins=pins, parts=dip_parts(inside), gotchas=gotchas,
                model_notes=(f"Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-{n} footprint. "
                             "The body outline and marking text are derived from that footprint; the lead shape is approximate. "
                             f"Pin names and numbers follow the {vendor} datasheet. " + note).strip(),
                sources=sources + [kicad(DIP[n], "pin pitch, row spacing, package outline")],
                code=dict(title=code_title, fqbn=FQBN, libraries=[]))
    if wiring:
        data["wiring"] = wiring
    emit(cid, dip_build(f"{name}, DIP-{n}.", [p["id"] for p in pins], label, sub), data, sketch_name, sketch)


def so8_pads():
    """Pad centres and sizes from the KiCad SOIC-8 footprint (pin 1 top left, pins 1-4 down the left side)."""
    txt = (KMOD / "SOIC-8.kicad_mod").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r'\(pad "(\d+)" smd roundrect\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*\(size ([\d.]+) ([\d.]+)\)', txt):
        out.append((int(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5))))
    out.sort()
    assert len(out) == 8, out
    return out


def smd8(cid, name, summary, pins, label, vendor, specs, gotchas, sources, code_title, sketch_name, sketch,
         wiring=None, supply=None, inside="", note="", interfaces=("Analog",)):
    pads = so8_pads()
    lo, hi = supply
    data = dict(name=name, category="ic", summary=summary, interfaces=list(interfaces), camera=[14, 26, 30],
                specs=[["Supply", f"{lo:g} V to {hi:g} V (datasheet recommended operating conditions)"]] + specs + [["Package", "SOIC-8 (D)"]],
                pins=pins,
                parts=[part("die", "Silicon die", inside),
                       part("notch", "Pin 1 marker", "The dot on the top left of the package marks pin 1. Pin numbers count from it.")],
                gotchas=gotchas,
                model_notes=(f"Pad centres and sizes follow KiCad's SOIC-8_3.9x4.9mm_P1.27mm footprint (exact pad geometry). "
                             f"The body is the nominal SOIC-8 outline; the marking is illustrative. Pin numbers and names follow the {vendor} datasheet. " + note).strip(),
                sources=sources + [kicad(SO8, "pad centres and sizes")],
                code=dict(title=code_title, fqbn=FQBN, libraries=[]))
    if wiring:
        data["wiring"] = wiring
    ids = [p["id"] for p in pins]
    pads_r = [(n, round(x, 4), round(y, 4), sx, sy) for (n, x, y, sx, sy) in pads]
    w, l, h = BODY_SO8
    build = f'''
    """{name}, SOIC-8. Units: mm, Z up, top view with pin 1 at the top left. Pad centres and sizes from the KiCad
    footprint {SO8} (exact). The body box is the nominal SOIC-8 size (approximate); the marking is illustrative."""
    import kit, fam
    kit.start()
    P = kit.palette()
    PIN_IDS = {ids!r}
    PADS = {pads_r!r}
    W, L, H = {w}, {l}, {h}
    for n, x, y, sx, sy in PADS:
        kit.box("lead", sx, sy, {ZL}, x, y, 0.0, P["tin"])
    kit.box("body", W, L, H, 0, 0, {ZL}, kit.mat("ic_black", (0.05, 0.05, 0.055), 0, .45), 0.08)
    kit.cyl("pin1_dot", 0.2, 0.03, -W / 2 + 0.3, L / 2 - 0.3, {ZL} + H, kit.mat("dot_white", (0.8, 0.8, 0.78), 0, .5), 16)
    fam.chip_text({label!r}, 0.9, 0, 0, {ZL} + H + 0.01)
    for n, x, y, sx, sy in PADS:
        kit.pin_anchor(PIN_IDS[n - 1], x, y, 0.3)
    kit.part_anchor("die", 0, 0, {ZL} + H + 1.0)
    kit.part_anchor("notch", -W / 2 + 0.3, L / 2 - 0.3, {ZL} + H + 0.2)
    kit.export()
    '''
    emit(cid, build, data, sketch_name, sketch)


def to220_5(cid, name, summary, pins, label, vendor, specs, gotchas, sources, code_title, sketch_name, sketch,
            tab_text, die_text, note="", interfaces=("Analog",)):
    data = dict(name=name, category="power", summary=summary, interfaces=list(interfaces), camera=[30, 26, 44],
                specs=specs, pins=pins,
                parts=[part("tab", "Metal tab", tab_text), part("die", "Amplifier chip", die_text)],
                gotchas=gotchas,
                model_notes=("Lead spacing and body outline follow KiCad's TO-220-5 footprint (1.7 mm pitch); the 5-lead package "
                             f"is the one the {vendor} datasheet draws. The tab height and mounting hole are approximate. " + note).strip(),
                sources=sources + [TO220_5], code=dict(title=code_title, fqbn=FQBN, libraries=[]))
    text = f'''
    """{name}, TO-220-5. Units: mm. Lead spacing from KiCad TO-220-5_Vertical."""
    import kit, fam
    kit.start()
    fam.to220({[p["id"] for p in pins]!r}, {label!r}, pitch=1.7)
    kit.export()
    '''
    emit(cid, text, data, sketch_name, sketch)


# =====================================================================================
# TL071 single FET-input op amp (DIP-8)
# =====================================================================================
dip("tl071", "TL071 single FET-input op amp",
    "One low-noise FET-input op amp. The 071 is the single version of the TL07x family; the TL072 and TL074 are its dual and quad forms.",
    [pin("NC1", "NC", "nc", "No internal connection (datasheet table 4-1).", ["pin 1"]),
     pin("INN", "IN-", "analog", "Inverting input (datasheet table 4-1).", ["pin 2"]),
     pin("INP", "IN+", "analog", "Non-inverting input (datasheet table 4-1).", ["pin 3"]),
     pin("VNEG", "VCC-", "power", "Negative supply. For a single supply, connect this pin to 0 V. Total supply VCC+ minus VCC- is 4.5 V to 40 V (datasheet table 5.3).", ["pin 4"], volts=0.0),
     pin("NC2", "NC", "nc", "No internal connection (datasheet table 4-1).", ["pin 5"]),
     pin("OUT", "OUT", "sig_out", "Output. It swings close to the supply rails (datasheet section 4).", ["pin 6"], drives_v="vcc"),
     pin("VPOS", "VCC+", "power", "Positive supply. Total supply 4.5 V to 40 V (datasheet table 5.3).", ["pin 7", "4.5-40 V total"], accepts=[4.5, 40.0]),
     pin("NC3", "NC", "nc", "No internal connection (datasheet table 4-1).", ["pin 8"])],
    "TL071", "TI", "Single FET-input op amp with 20 V/us slew rate and low offset drift (datasheet features).",
    [["Supply", "4.5 V to 40 V total (table 5.3, all devices except the TL07xM and PS/NS packages)"],
     ["Slew rate", "20 V/us typical, TL07xH (datasheet features)"], ["Package", "PDIP-8 (P, table 4-1)"]],
    ["The NC pins (1, 5 and 8) are not connected inside the chip. Leave them open.",
     "The output swings close to the rails, but the inputs are limited to VCC- + 4 V to VCC+ + 0.1 V (table 5.3). Do not drive the inputs below VCC-.",
     "Single supply: VCC- at 0 V and VCC+ at 5 V is inside the 4.5 V to 40 V range. Add a 100 nF capacitor across the supply."],
    [S("TI TL071 datasheet SLOS080W (PDF)", TI + "tl071.pdf",
       "Table 4-1 pin functions and figure 4-3 (D and P packages: NC 1, IN- 2, IN+ 3, VCC- 4, NC 5, OUT 6, VCC+ 7, NC 8), recommended operating conditions table 5.3")],
    "Op amp, not wired", "tl071_note", """
// TL071 single op amp: this model is not wired to the Uno.
// It only prints a reminder of the supply rules.
void setup() {
  Serial.begin(9600);
  Serial.println("TL071: total supply 4.5 V to 40 V. Keep the inputs inside the common-mode range.");
}

void loop() {
  delay(1000);
}
""", interfaces=("Analog",), sub="Single FET-input op amp (TL071)")

# =====================================================================================
# LM2901 quad comparator (DIP-14)
# =====================================================================================
dip("lm2901", "LM2901 quad comparator (open collector)",
    "Four independent comparators with open-collector outputs. They run from a single supply of 2 V to 30 V and can drive a LED or a logic input through a pull-up resistor.",
    [pin("OUT1", "1OUT", "sig_out", "Output of comparator 1. Open collector: it can only pull LOW; a pull-up resistor to a supply holds it HIGH (datasheet table 5-1).", ["pin 1"]),
     pin("OUT2", "2OUT", "sig_out", "Output of comparator 2. Open collector: pull-up needed (datasheet table 5-1).", ["pin 2"]),
     pin("VCC", "VCC", "power", "Positive supply. 2 V to 30 V for the non-V device (datasheet table 6.5).", ["pin 3", "2-30 V"], accepts=[2.0, 30.0]),
     pin("IN2N", "2IN-", "sig_in", "Inverting input of comparator 2 (datasheet table 5-1).", ["pin 4"]),
     pin("IN2P", "2IN+", "sig_in", "Non-inverting input of comparator 2 (datasheet table 5-1).", ["pin 5"]),
     pin("IN1N", "1IN-", "sig_in", "Inverting input of comparator 1 (datasheet table 5-1).", ["pin 6"]),
     pin("IN1P", "1IN+", "sig_in", "Non-inverting input of comparator 1 (datasheet table 5-1).", ["pin 7"]),
     pin("IN3N", "3IN-", "sig_in", "Inverting input of comparator 3 (datasheet table 5-1).", ["pin 8"]),
     pin("IN3P", "3IN+", "sig_in", "Non-inverting input of comparator 3 (datasheet table 5-1).", ["pin 9"]),
     pin("IN4N", "4IN-", "sig_in", "Inverting input of comparator 4 (datasheet table 5-1).", ["pin 10"]),
     pin("IN4P", "4IN+", "sig_in", "Non-inverting input of comparator 4 (datasheet table 5-1).", ["pin 11"]),
     pin("GND", "GND", "gnd", "Negative supply, or ground for a single supply (datasheet table 5-1).", ["pin 12"]),
     pin("OUT4", "4OUT", "sig_out", "Output of comparator 4. Open collector: pull-up needed (datasheet table 5-1).", ["pin 13"]),
     pin("OUT3", "3OUT", "sig_out", "Output of comparator 3. Open collector: pull-up needed (datasheet table 5-1).", ["pin 14"])],
    "LM2901", "TI",
    "Quad open-collector comparator in a 14-pin DIP. Single-supply use from 2 V to 30 V (datasheet table 6.5).",
    [["Supply", "2 V to 30 V, non-V devices (datasheet table 6.5)"], ["Input range", "(V-) - 0.1 V to (V+) - 2 V (datasheet table 6.4, LM2901B)"],
     ["Package", "PDIP-14 (N, table 5-1)"]],
    ["The outputs are open collector. Without a pull-up resistor to a supply, the output never goes high.",
     "Comparators are not op amps: they switch between the rails and have no feedback. Add hysteresis with a resistor from the output to the + input if the output chatters.",
     "Pin order from table 5-1 (D/N package). Pins 13 and 14 are OUT4 and OUT3, not in numeric order with the inputs."],
    [S("TI LM2901 / LM339 datasheet (PDF)", TI + "lm2901.pdf",
       "Table 5-1 pin functions (N PDIP: 1 OUT1, 2 OUT2, 3 VCC, 4 IN2-, 5 IN2+, 6 IN1-, 7 IN1+, 8 IN3-, 9 IN3+, 10 IN4-, 11 IN4+, 12 GND, 13 OUT4, 14 OUT3), supply range table 6.5")],
    "Comparator, not wired", "lm2901_note", """
// LM2901 quad comparator: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LM2901: open-collector outputs. Add a pull-up resistor to the supply.");
}

void loop() {
  delay(1000);
}
""", interfaces=("Analog",), sub="Quad open-collector comparator (LM2901)")

# =====================================================================================
# TDA2050 audio power amplifier (5-lead Multiwatt drawing, modelled as TO-220-5)
# =====================================================================================
to220_5("tda2050", "TDA2050 audio power amplifier",
    "A 32 W hi-fi audio power amplifier in a Multiwatt package with short-circuit and thermal protection. ST marks it obsolete. Needs a split or single supply and a heatsink.",
    [pin("INP", "Non-inverting input", "analog", "Non-inverting input (pin 1 in the datasheet figure 2).", ["pin 1"]),
     pin("INN", "Inverting input", "analog", "Inverting input (pin 2).", ["pin 2"]),
     pin("VNEG", "-Vs", "power", "Negative supply (pin 3). Supply range +/-4.5 V to +/-25 V (datasheet electrical characteristics table 4). The tab is connected to this pin.", ["pin 3", "-25 to -4.5 V"], accepts=[-25.0, -4.5]),
     pin("OUT", "Output", "analog", "Amplifier output (pin 4). Drives the speaker through a coupling network.", ["pin 4"]),
     pin("VPOS", "+Vs", "power", "Positive supply (pin 5). Supply range +/-4.5 V to +/-25 V (datasheet table 4).", ["pin 5", "+4.5 to +25 V"], accepts=[4.5, 25.0])],
    "TDA2050", "STMicroelectronics",
    [["Supply", "+/-4.5 V to +/-25 V (datasheet table 4, Vs supply voltage range)"], ["Output", "32 W hi-fi (datasheet features)"],
     ["Package", "Multiwatt, five leads in the datasheet figure 2"]],
    ["Obsolete product: the datasheet carries an 'Obsolete Product(s)' watermark. Check ST's status before using it in a new design.",
     "The tab is connected to pin 3 (-Vs), not to ground. Insulate the heatsink from ground or use a mica washer.",
     "Single-supply use is possible, but the datasheet gives split-supply figures. Use the table 4 range only."],
    [S("ST TDA2050 datasheet, Doc ID 1461 Rev 3 (PDF)", ST + "tda2050.pdf",
       "Figure 2 pin connections (top view: 1 non-inverting input, 2 inverting input, 3 -Vs with tab, 4 output, 5 +Vs), table 4 supply voltage range, obsolete notice on page 2")],
    "Audio amp, not wired", "tda2050_note", """
// TDA2050 audio power amplifier: this model is not wired to the Uno (it needs a split supply and a heatsink).
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TDA2050: needs +/-4.5 V to +/-25 V and a heatsink. Read the datasheet first.");
}

void loop() {
  delay(1000);
}
""", tab_text="Connected to pin 3 (-Vs). Mounts on a heatsink, which must be insulated from ground.",
    die_text="32 W hi-fi audio power amplifier chip (ST datasheet).",
    note="Pin order and tab connection are from figure 2 of the ST datasheet (rendered and read). The package outline is the TO-220-5 stand-in; the real package is a Multiwatt.")

# =====================================================================================
# LM4875 750 mW audio amplifier (SOIC-8)
# =====================================================================================
smd8("lm4875", "LM4875 750 mW audio power amplifier (SOIC-8)",
     "A mono bridged audio amplifier with a DC voltage volume control and a headphone mode. It drives 750 mW into 8 ohm from a 5 V supply.",
     [pin("VDD", "VDD", "power", "Supply, 2.7 V to 5.5 V (datasheet electrical characteristics table, VDD). Put a 1 uF capacitor across VDD and GND (datasheet figure 1, Cs).", ["pin 1", "2.7-5.5 V"], accepts=[2.7, 5.5]),
      pin("VIN", "-VIN", "analog", "Inverting audio input (pin 2). It goes to the audio input through a 10 kohm resistor (datasheet figure 1).", ["pin 2"]),
      pin("HPS", "HP Sense", "analog", "Headphone sense (pin 3). Above 4 V, the amp runs in headphone mode; below 0.8 V it drives the bridged speaker (datasheet electrical table, VIH and VIL).", ["pin 3"]),
      pin("VOL", "DC Vol/SD", "analog", "DC volume control and shutdown (pin 4). Below 0.3 V the amp shuts down (datasheet text). Gain is 20 dB at 80% of VDD and -72 dB at 20% of VDD.", ["pin 4"]),
      pin("VO1", "Vo1", "analog", "Bridge output 1 (pin 5). It drives one side of the speaker.", ["pin 5"]),
      pin("GND", "GND", "gnd", "Ground (pin 6).", ["pin 6"]),
      pin("BYP", "Bypass", "analog", "Bypass capacitor pin (pin 7). A 1 uF capacitor to ground sets the click and pop suppression (datasheet figure 1, Cb).", ["pin 7"]),
      pin("VO2", "Vo2", "analog", "Bridge output 2 (pin 8). It drives the other side of the speaker.", ["pin 8"])],
     "LM4875", "TI",
     [["Output", "750 mW into 8 ohm at 1% THD+N, 5 V (datasheet key specifications)"], ["Shutdown current", "0.7 uA typical (datasheet electrical table, ISD)"],
      ["Gain", "18.8 to 20 dB with DC volume at 80% of VDD (datasheet electrical table)"]],
     ["Shutdown needs the DC Vol/SD pin below 0.3 V (datasheet). Leaving it floating can keep the amp off or at an unknown gain.",
      "This is a bridged amp: the speaker goes between Vo1 and Vo2. Do not connect either output to ground.",
      "Headphone mode: a voltage above 4 V on HP Sense disconnects the speaker drive (datasheet electrical table, VIH)."],
     [S("TI LM4875 datasheet SNAS042C (PDF)", TI + "lm4875.pdf",
        "Connection diagram (SOIC top view: 1 VDD, 2 -VIN, 3 HP Sense, 4 DC Vol/SD, 5 Vo1, 6 GND, 7 Bypass, 8 Vo2), supply range 2.7 V to 5.5 V and electrical characteristics table, shutdown and gain specs")],
     "Audio amp, not wired", "lm4875_note", """
// LM4875 audio power amplifier: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LM4875: 2.7 V to 5.5 V supply. Drive DC Vol/SD low to shut down.");
}

void loop() {
  delay(1000);
}
""", supply=(2.7, 5.5), inside="Bridged audio power amplifier chip with DC volume control (TI datasheet).",
     note="Pin order is from the TI connection diagram (rendered and read).",
     wiring=[{"pin": "VDD", "to": f"{UNO}:5V"}, {"pin": "GND", "to": f"{UNO}:GND_1"}],
     interfaces=("Analog",))

# =====================================================================================
# TLV3501 comparator (SOIC-8)
# =====================================================================================
smd8("tlv3501", "TLV3501 single comparator with shutdown (SOIC-8)",
     "A fast single comparator with a shutdown pin that idles the device. It runs from 2.2 V to 5.5 V, so it works from a 5 V Uno.",
     [pin("NC1", "NC", "nc", "No internal connection. Can be left floating (datasheet pin functions table).", ["pin 1"]),
      pin("INN", "-IN", "sig_in", "Inverting input (pin 2).", ["pin 2"]),
      pin("INP", "+IN", "sig_in", "Non-inverting input (pin 3).", ["pin 3"]),
      pin("VNEG", "V-", "gnd", "Negative supply, or ground for a single supply (pin 4).", ["pin 4"]),
      pin("NC2", "NC", "nc", "No internal connection. Can be left floating (datasheet pin functions table).", ["pin 5"]),
      pin("OUT", "OUT", "sig_out", "Comparator output (pin 6). Push-pull: it swings between V- and V+.", ["pin 6"], drives_v="vcc"),
      pin("VPOS", "V+", "power", "Positive supply (pin 7). Supply range 2.2 V to 5.5 V (datasheet recommended operating conditions).", ["pin 7", "2.2-5.5 V"], accepts=[2.2, 5.5]),
      pin("SHDN", "SHDN", "sig_in", "Shutdown, active low (pin 8). Pull it below V+ minus 1.7 V to enable the comparator, or above V+ minus 0.9 V to disable it (datasheet recommended operating conditions).", ["pin 8"])],
     "TLV3501", "TI",
     [["Supply", "2.2 V to 5.5 V (datasheet recommended operating conditions)"], ["Shutdown", "Active-low SHDN pin (datasheet table)"],
      ["Package", "SOIC-8 (D, pin functions table)"]],
     ["SHDN is not a fixed input: leaving it floating does not guarantee the comparator is enabled. Tie it to V- to keep the comparator on, or drive it as the datasheet describes.",
      "NC pins 1 and 5 are not connected. Leave them open.",
      "Comparators have no feedback. Add hysteresis with a resistor from OUT to +IN if the output chatters near the threshold."],
     [S("TI TLV3501 datasheet SBOS321E (PDF)", TI + "tlv3501.pdf",
        "Pin functions table and figure (SOIC: 1 NC, 2 -IN, 3 +IN, 4 V-, 5 NC, 6 OUT, 7 V+, 8 SHDN); recommended operating conditions (VS 2.2 V min, 5.5 V max), SHDN thresholds")],
     "Comparator demo", "tlv3501_demo", """
// TLV3501 comparator on the Uno: prints the state of OUT, read on D2.
// SHDN is tied to GND so the comparator stays on. The inputs are not wired in this model.
const int OUT_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(OUT_PIN, INPUT);
}

void loop() {
  int out = digitalRead(OUT_PIN);
  Serial.print("OUT = ");
  Serial.println(out ? "HIGH" : "LOW");
  delay(500);
}
""", supply=(2.2, 5.5), inside="Single comparator with shutdown, SOIC-8 (TI datasheet).",
     note="Pin order is from the TI pin functions table (rendered page 3 read to confirm the D package drawing).",
     wiring=[{"pin": "VPOS", "to": f"{UNO}:5V"}, {"pin": "VNEG", "to": f"{UNO}:GND_1"},
             {"pin": "OUT", "to": f"{UNO}:D2"}, {"pin": "SHDN", "to": f"{UNO}:GND_1", "tie": True}],
     interfaces=("Analog", "Logic"))
