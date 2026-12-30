"""Batch power_9: REF3030, MAX809S, TPS3839K33, TLV803EA29 (SOT-23-3), then the 78L08 / 78L18 / 78L24 (TO-92, onsemi
MC78L00A) and 78M08 / 78M12 / 78M15 (TO-220, onsemi MC78M00) fixed regulators.

78L: TO-92 drawing p.1 of mc78l00a-d.pdf (1 Output, 2 Ground, 3 Input). Input windows: the 'Output Voltage' row of each
voltage's electrical table that prints min/max limits (78L08 p.3 rendered: 10.5-23 V; 78L18 p.5 rendered: 20.7-33 V;
78L24 p.6 rendered: 27-38 V).
78M: TO-220 pins p.1 of mc78m00-d.pdf (1 Input, 2 Ground (heatsink), 3 Output); input windows: 'Output Voltage Variation'
rows (78M08 p.3: 10.5-23 V; 78M12 p.4: 14.5-27 V; 78M15 p.5 rendered: 17.5-30 V).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_power_6 as B
from batch_power_6 import P, S, ldo, GND_T, TI
from common import part, kicad, emit, pin

NS = B.A.note_sketch
ON = "https://www.onsemi.com/pdf/datasheet/"
TO92_FP = "Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod"
TO220_FP = "Package_TO_SOT_THT.pretty/TO-220-3_Vertical.kicad_mod"


def divider(label, volts, top, bottom, pin_in, pin_gnd, pin_out):
    ratio = bottom / (top + bottom)
    return f"""// Measure the {volts:g} V output through a divider: {top / 1000:g} kOhm from OUT to A0, {bottom / 1000:g} kOhm from A0 to GND.
// Ratio {bottom} / ({top} + {bottom}) = {ratio:.4f}, so a {volts:g} V output reads about {volts * ratio:.2f} V on A0.
// Wiring: input supply -> IN ({pin_in}), GND ({pin_gnd}) -> GND, OUT ({pin_out}) -> {top / 1000:g} kOhm -> A0, A0 -> {bottom / 1000:g} kOhm -> GND.

void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float v = adc / {ratio:.4f};
  Serial.print("{label} output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}}
"""


def make78l(volts, lo, hi, row_note):
    v = f"{volts:g}"
    cid = f"lm78l{int(volts):02d}"
    label = f"LM78L{int(volts):02d}"
    pins = [pin("OUT", "Output", "power", f"Regulated {v} V output, 100 mA maximum. The datasheet test circuit uses a 0.1 uF output capacitor and a 0.33 uF input capacitor.", ["pin 1"], volts=float(volts)),
            pin("GND", "Ground", "gnd", "Common ground for input and output.", ["pin 2"]),
            pin("IN", "Input", "power", f"Unregulated input, {lo:g} V to {hi:g} V ({row_note}). Add a 0.33 uF capacitor here if the supply is far away.", ["pin 3"], accepts=[lo, hi])]
    data = dict(name=f"{label} {v} V regulator (100 mA)", category="power",
                summary=f"A 100 mA regulator that makes {v} V from about {lo:g} V to {hi:g} V in, in a TO-92.",
                interfaces=[], camera=[30, 26, 44],
                specs=[["Output", f"{v} V (fixed)"], ["Output current", "100 mA (datasheet title/features)"],
                       ["Input", f"{lo:g} V to {hi:g} V ({row_note})"], ["Dropout", "1.7 V typ (MC78L00A electrical table)"], ["Package", "TO-92"]],
                pins=pins,
                parts=[part("die", "Regulator chip", "A regulator with internal current limiting and thermal shutdown. It needs no external parts for basic use.")],
                gotchas=["Pin order on the TO-92 is Output 1, Ground 2, Input 3. It is the reverse of the 79L order and not the 78xx TO-220 order: check the flat face and numbers before wiring.",
                         f"Heat: (input - {v} V) x 0.1 A is wasted as heat; at the top of the input range it is far above what a TO-92 can shed without derating.",
                         f"The input must stay inside the window ({lo:g} V to {hi:g} V, {row_note}) for the output to hold {v} V.",
                         "Several grades exist (AC/AB): the limits in the datasheet table can differ by grade."],
                model_notes=("Lead spacing follows KiCad's TO-92_Inline footprint (exact for the pads). The pin order (Output 1, Ground 2, Input 3) follows the drawing on page 1 of the onsemi MC78L00A datasheet. The body outline is approximate."),
                sources=[S("onsemi MC78L00A / NCV78L00A datasheet (PDF)", ON + "mc78l00a-d.pdf",
                           f"TO-92 pin drawing p.1 (1 Output, 2 Ground, 3 Input), {v} V output, input window {lo:g} to {hi:g} V ({row_note}), dropout 1.7 V"),
                         kicad(TO92_FP, "lead spacing")],
                code=dict(title=f"Check the {v} V rail", fqbn="arduino:avr:uno", libraries=[]))
    build = f'''
    """{label} {v} V fixed 100 mA regulator, TO-92. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
    import kit, fam
    kit.start()
    fam.to92(['OUT', 'GND', 'IN'], {label!r})
    kit.export()
    '''
    emit(cid, build, data, f"check_78l{int(volts):02d}_rail", divider(f"{v} V rail", volts, 22000, 4700, "pin 3", "pin 2", "pin 1") if volts > 9 else divider(f"{v} V rail", volts, 10000, 4700, "pin 3", "pin 2", "pin 1"))


def make78m(volts, lo, hi, page, note=""):
    v = f"{volts:g}"
    cid = f"lm78m{int(volts):02d}"
    label = f"LM78M{int(volts):02d}"
    pins = [pin("IN", "Input", "power", f"Unregulated input, {lo:g} V to {hi:g} V (MC78M{int(volts):02d} 'Output Voltage Variation' row, p.{page}). Add a 0.33 uF capacitor here if the supply is far away.", ["pin 1"], accepts=[lo, hi]),
            pin("GND", "Ground", "gnd", "Common ground for input and output. The metal tab is connected to it.", ["pin 2", "tab"]),
            pin("OUT", "Output", "power", f"Regulated {v} V output, 500 mA maximum with a heatsink. A 0.1 uF output capacitor is shown in the datasheet circuit.", ["pin 3"], volts=float(volts))]
    data = dict(name=f"{label} {v} V regulator (500 mA)", category="power",
                summary=f"A 500 mA fixed {v} V regulator: the half-current relative of the 7800 series, TO-220, pin order Input, Ground, Output.",
                interfaces=[], camera=[30, 26, 44],
                specs=[["Output", f"{v} V (fixed)"], ["Output current", "500 mA maximum with adequate heatsinking (datasheet)"],
                       ["Input", f"{lo:g} V to {hi:g} V (Output Voltage Variation row, p.{page})"], ["Dropout", "2.0 V typ (electrical table)"], ["Package", "TO-220"]],
                pins=pins,
                parts=[part("tab", "Metal tab", "Connected to GND (pin 2): the datasheet says the heatsink surface is connected to pin 2."),
                       part("die", "Regulator chip", "A reference, an error amplifier and a pass transistor that drops the extra voltage as heat.")],
                gotchas=["The 78M is rated 500 mA, half of the 7800's 1 A; do not size a 78M for a 1 A load.",
                         "Pin order is Input 1, Ground 2, Output 3, and the tab is ground. It is the 7800 order, not the 79xx order.",
                         f"Heat: (input - {v} V) x current is wasted: 3 V in excess at 0.5 A is already 1.5 W.",
                         "Several grades (C, AC, B, AB) exist: the limits in the datasheet differ slightly by grade."],
                model_notes=("Lead spacing and body outline follow KiCad's TO-220-3_Vertical footprint. The pinout (Input 1, Ground 2, Output 3) follows the onsemi MC78M00 page-1 pin list. Tab height and hole are approximate."),
                sources=[S("onsemi MC78M00 / MC78M00A datasheet (PDF)", ON + "mc78m00-d.pdf",
                           f"page 1 pin list (1 Input, 2 Ground, 3 Output; heatsink surface connected to pin 2), MC78M{int(volts):02d} electrical characteristics (Output Voltage Variation {lo:g} V to {hi:g} V), 500 mA, dropout 2.0 V"),
                         kicad(TO220_FP, "lead spacing, body outline")],
                code=dict(title=f"Check the {v} V rail", fqbn="arduino:avr:uno", libraries=[]))
    build = f'''
    """{label} {v} V fixed positive regulator, TO-220. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical."""
    import kit, fam
    kit.start()
    fam.to220(['IN', 'GND', 'OUT'], {label!r})
    kit.export()
    '''
    emit(cid, build, data, f"check_78m{int(volts):02d}_rail", divider(f"{v} V rail", volts, 22000, 4700, "pin 1", "pin 2", "pin 3") if volts > 9 else divider(f"{v} V rail", volts, 10000, 4700, "pin 1", "pin 2", "pin 3"))


def main():
    # ------------------------------------------------------------ REF3030
    ldo("ref3030", "REF3030 3.0 V series voltage reference (SOT-23-3)", "SOT-23-3",
        [P(1, "IN", "IN", "power", "Input supply, from VOUT + 0.05 V (3.05 V) to 5.5 V (Recommended Operating Conditions, REF30xx). Bypass with 1 uF.", ["pin 1"], accepts=[3.05, 5.5]),
         P(2, "OUT", "OUT", "power", "Reference output, 3.0 V, 0.2% initial accuracy, up to 25 mA load for the REF30 (not the E version).", ["pin 2"], volts=3.0),
         P(3, "GND", "GND", "gnd", GND_T, ["pin 3"])],
        "REF3030", "TI",
        "A 3.0 V series reference in SOT-23-3 with 0.2% initial accuracy and 42 uA typical supply current: a stable reference for an ADC.",
        [["Output", "3.0 V, 0.2% initial accuracy (REF30, datasheet features)"], ["Temperature drift", "75 ppm/C max (REF30)"], ["Supply current", "42 uA typ (REF30)"],
         ["Input", "VOUT + 0.05 V to 5.5 V (Recommended Operating Conditions)"], ["Load current", "25 mA (REF30)"]],
        ["Pin order is IN, OUT, GND (pin 3 is the ground on the far side): this is not the 78L / LDO order.",
         "REF3030 is the REF30 version; the REF3030E is the higher-accuracy part with 10 mA load and a different ordering code (REF3030EAIDBZR).",
         "A series reference needs a load or ADC input only; it is not a power supply for a circuit.",
         "Input maximum is 5.5 V."],
        [S("TI REF30E and REF30 datasheet SBVS032K (PDF)", TI + "ref30.pdf",
           "Figure 5-1 / Table 5-1 DBZ 3-pin SOT-23 (1 IN, 2 OUT, 3 GND), 6.3 Recommended Operating Conditions, device comparison (REF3030AIDBZR 3 V), features")],
        "check_ref3030", NS("REF3030", "REF3030: a 3.0 V reference. Use it as an ADC reference."),
        "A low-power bandgap reference with an output buffer.")

    # ------------------------------------------------------------ MAX809S
    ldo("max809s", "MAX809S 2.93 V reset monitor (SOT-23)", "SOT-23-3",
        [P(1, "GND", "GND", "gnd", GND_T, ["pin 1"]),
         P(2, "RESET", "RESET", "sig_out", "Active-low reset output (complementary push-pull on the MAX809): stays low while VCC is below the reset threshold and for a timeout after it rises above.", ["pin 2"], drives_v="vcc"),
         P(3, "VCC", "VCC", "power", "Supply voltage being monitored: 1.2 V to 5.5 V over -40 C to +105 C (VCC Range row; 1.0 V at 0 C to 70 C).", ["pin 3"], accepts=[1.2, 5.5])],
        "MAX809S", "onsemi",
        "A 3-pin supervisor that resets a 3.3 V processor when VCC drops below 2.93 V and holds reset for 140 ms to 460 ms after it recovers.",
        [["Reset threshold", "2.93 V typ (MAX809STRG, ordering table)"], ["Reset timeout", "140 ms to 460 ms (ordering table)"],
         ["VCC range", "1.2 V to 5.5 V over -40 C to +105 C (electrical table)"], ["Supply current", "0.5 uA typ at VCC = 3.2 V (datasheet)"], ["Output", "push-pull active-low RESET (MAX809)"]],
        ["Pin order is GND 1, RESET 2, VCC 3: it is not the usual VCC-first order.",
         "The MAX809 RESET is active low; the MAX810 has the same pins but an active-high output.",
         "Threshold options span 1.2 V to 4.9 V (the letter in the part number): this is the S version, 2.93 V.",
         "The output is push-pull, so do not wire it to a bus that other devices pull down."],
        [S("onsemi MAX809 / MAX810 datasheet MAX809S/D Rev. 28 (PDF, km-cs.com copy)", "http://www.km-cs.com/datasheet/ON%20Semiconductor/MAX809S-D.PDF",
           "page 1 pin configuration and page 3 pin description (1 GND, 2 RESET, 3 VCC), electrical characteristics (VCC range, threshold rows), ordering table (MAX809STRG 2.93 V, 140-460 ms)")],
        "check_max809s", NS("MAX809S", "MAX809S: a reset monitor for a 3.3 V supply."),
        "A reference, a comparator and a timeout counter that drives RESET.")

    # ------------------------------------------------------------ TPS3839K33
    ldo("tps3839k33", "TPS3839K33 2.93 V supply monitor (SOT-23-3)", "SOT-23-3",
        [P(1, "GND", "GND", "gnd", GND_T, ["pin 1"]),
         P(2, "RESET", "RESET", "sig_out", "Active-low push-pull reset output: low while VDD is below the 2.93 V threshold and until the delay (200 ms typ) elapses after it recovers.", ["pin 2"], drives_v="vcc"),
         P(3, "VDD", "VDD", "power", "Supply voltage being monitored, 0.9 V to 6.5 V (Recommended Operating Conditions).", ["pin 3"], accepts=[0.9, 6.5])],
        "TPS3839K33", "TI",
        "A 150 nA, ultralow-power supply monitor in SOT-23-3: resets a 3.3 V processor below 2.93 V.",
        [["Threshold", "2.93 V (TPS3839K33, device options table)"], ["Supply current", "150 nA typ (datasheet features)"],
         ["Operating supply", "0.9 V to 6.5 V (datasheet features and Recommended Operating Conditions)"], ["Reset delay", "200 ms typ (datasheet description)"], ["Output", "push-pull active-low RESET"]],
        ["SOT-23-3 order is GND 1, RESET 2, VDD 3. The X2SON version numbers the pins differently.",
         "The reset is push-pull: it can directly drive a processor's reset pin but cannot be wire-ORed.",
         "Threshold letter codes: K33 is 2.93 V, G33 is 3.08 V, L30 is 2.63 V; choose by the rail.",
         "The TPS3831 has the same family but a manual reset pin."],
        [S("TI TPS3831 / TPS3839 datasheet SBVS193D (PDF)", TI + "tps3839.pdf",
           "Pin Configuration and Functions figure and table (TPS3839 DBZ SOT23-3: 1 GND, 2 RESET, 3 VDD, rendered), device options (TPS3839K33 2.93 V), Recommended Operating Conditions")],
        "check_tps3839", NS("TPS3839K33", "TPS3839K33: a supply monitor for a 3.3 V rail."),
        "A voltage comparator with a trimmed threshold and a delay counter.")

    # ------------------------------------------------------------ TLV803EA29
    ldo("tlv803ea29", "TLV803EA29 2.93 V supervisor (SOT-23-3, DBZ)", "SOT-23-3",
        [P(1, "GND", "GND", "gnd", GND_T, ["pin 1"]),
         P(2, "RESET", "RESET", "sig_out", "Active-low open-drain reset: it pulls low when VDD falls below 2.93 V and stays low for 200 ms after it recovers. It needs a pull-up resistor.", ["pin 2"]),
         P(3, "VDD", "VDD", "power", "Supply voltage being monitored, 0.9 V to 6.5 V (Recommended Operating Conditions).", ["pin 3"], accepts=[0.9, 6.5])],
        "TLV803EA29", "TI",
        "A 250 nA open-drain supervisor in SOT-23-3: 2.93 V threshold, 200 ms reset delay, pin 1 = GND.",
        [["Threshold", "2.93 V (suffix 29)"], ["Reset delay", "200 ms (suffix A)"], ["Supply current", "250 nA typ (datasheet features)"],
         ["Supply", "0.9 V to 6.5 V (Recommended Operating Conditions)"], ["Output", "open-drain, active-low (TLV803E)"]],
        ["The DBZ package has three pinouts (Pin 1 = GND, R, V): this model is the default one, TLV803EA29DBZR, pin 1 = GND, 2 = RESET, 3 = VDD. The R and V variants swap pins.",
         "RESET is open-drain: add a pull-up (about 10 kOhm) or it will never go high.",
         "The TLV809E is the push-pull version and the TLV810E has an active-high output.",
         "Check the pinout letter in the part number before soldering."],
        [S("TI TLV803E / TLV809E / TLV810E datasheet SLVSES2J (PDF)", TI + "tlv803e.pdf",
           "Figure 6-1 (DBZ, Pin 1 = GND) and Table 6-1 pin functions (GND 1, RESET 2, VDD 3), device nomenclature (A = 200 ms, 29 = 2.93 V), 7.3 Recommended Operating Conditions, features")],
        "check_tlv803", NS("TLV803EA29", "TLV803EA29: a supervisor with an open-drain RESET. Pull RESET up."),
        "A voltage comparator with a trimmed threshold, an open-drain output and a delay timer.")

    # ------------------------------------------------------------ 78L08 / 78L18 / 78L24
    make78l(8, 10.5, 23.0, "10.5 V to 23 V Output Voltage row, MC78L08AC/AB p.3")
    make78l(18, 20.7, 33.0, "20.7 V to 33 V Output Voltage row, MC78L18AC p.5")
    make78l(24, 27.0, 38.0, "27 V to 38 V Output Voltage row, MC78L24AC p.6")
    # ------------------------------------------------------------ 78M08 / 78M12 / 78M15
    make78m(8, 10.5, 23.0, 3)
    make78m(12, 14.5, 27.0, 4)
    make78m(15, 17.5, 30.0, 5)


if __name__ == "__main__":
    main()
