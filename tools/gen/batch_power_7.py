"""Batch power_7: MCP1703A-3302, MCP1825S-3302 (SOT-223), LM2596-5.0, LM2596-ADJ, LM2575-5.0 (TO-220-5), MC34063A (DIP-8),
MP1584 (SOIC-8E), MP2307 (SOIC-8E), TPS5430 (SO PowerPAD), TPS61023 (SOT-563).
Helpers come from batch_power_6 (and through it batch_analog_5). Pin numbers: each datasheet (see sources and
scratchpad verified.txt); input windows are the recommended operating conditions or the output row named in the pin text.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_power_6 as B
from batch_power_6 import P, S, ldo, meas, GND_T, TI
from common import part, kicad, emit

TO220_5 = "Package_TO_SOT_THT.pretty/TO-220-5_Vertical.kicad_mod"
ONS = "https://www.onsemi.com/pdf/datasheet/"


def to220_5(cid, name, label, pins, summary, specs, gotchas, sources, sketch_name, sketch, note="", tab_text="Connected to the GND pin (pin 3): the datasheet notes the heatsink surface is connected to pin 3."):
    ids = [p["id"] for p in pins]
    assert len(ids) == 5
    data = dict(name=name, category="power", summary=summary, interfaces=[], camera=[30, 26, 44], specs=specs + [["Package", "TO-220-5"]],
                pins=pins,
                parts=[part("tab", "Metal tab", tab_text),
                       part("die", "Regulator chip", "A reference, an oscillator, an error amplifier and a power switch: a buck converter chip.")],
                gotchas=gotchas,
                model_notes=("Lead pitch (1.7 mm) and body outline follow KiCad's TO-220-5_Vertical footprint; tab height and hole are approximate. "
                             "Pin numbers and names follow the datasheet pin table. " + note).strip(),
                sources=sources + [kicad(TO220_5, "5-lead spacing (1.7 mm pitch), body outline")],
                code=dict(title="Check the output rail", fqbn="arduino:avr:uno", libraries=[]))
    build = f'''
    """{name}, TO-220-5 vertical. Units: mm. Lead spacing from KiCad TO-220-5_Vertical."""
    import kit, fam
    kit.start()
    fam.to220({ids!r}, {label!r}, pitch=1.7)
    kit.export()
    '''
    emit(cid, build, data, sketch_name, sketch)


def lm2596_pins(fb_text, vin_accepts, vin_text, tab=True):
    return [P(1, "VIN", "VIN", "power", vin_text, ["pin 1"], accepts=vin_accepts),
            P(2, "OUT", "OUTPUT", "analog", "Switch node, not a regulated rail: it swings between about VIN and -0.5 V. The inductor goes here and a Schottky catch diode goes from here to ground. Keep the copper small.", ["pin 2"]),
            P(3, "GND", "GROUND", "gnd", "Circuit ground." + (" The metal tab is connected to this pin (LM2575 datasheet)." if tab else ""), ["pin 3"] + (["tab"] if tab else [])),
            P(4, "FB", "FEEDBACK", "sig_in", fb_text, ["pin 4"]),
            P(5, "ON_OFF", "ON/OFF", "sig_in", "Shutdown: above about 1.3 V (up to 25 V) shuts the regulator down (about 80 uA input). Below 1.3 V, tied to GND, or open, it runs.", ["pin 5"])]


def main():
    # ------------------------------------------------------------ MCP1703A-3302 (SOT-223)
    ldo("mcp1703a-3302", "MCP1703A-3302 3.3 V LDO (SOT-223)", "SOT-223",
        [P(1, "IN", "VIN", "power", "Input, 2.7 V to 16.0 V (datasheet features and DC characteristics).", ["pin 1"], accepts=[2.7, 16.0]),
         P(2, "GND", "GND", "gnd", "Ground. The metal tab is also ground on this part (Table 3-1: SOT-223 GND = 2, Tab).", ["pin 2", "tab"]),
         P(3, "OUT", "VOUT", "power", "Regulated 3.3 V output, 250 mA. Stable with 1.0 uF to 22 uF ceramic.", ["pin 3"], volts=3.3)],
        "MCP1703A-3302", "Microchip",
        "A 250 mA, 2 uA quiescent LDO with a 16 V input in SOT-223. Unlike the AMS1117 the tab is GROUND and the order is VIN, GND, VOUT.",
        [["Output", "3.3 V fixed, 0.4% typ tolerance (datasheet features)"], ["Output current", "250 mA for VOUT >= 2.5 V"],
         ["Input", "2.7 V to 16.0 V (datasheet features)"], ["Quiescent current", "2.0 uA typ"], ["Dropout", "625 mV typ at 250 mA, VR = 2.8 V"]],
        ["SOT-223 pin order is VIN, GND, VOUT (tab = GND): the AMS1117/LM1117 SOT-223 order is GND, VOUT, VIN, so the two are not drop-in swaps on one footprint.",
         "The tab is ground here. On an AMS1117 footprint the tab is VOUT.",
         "Max input is 16 V; a 12 V car supply spikes above that.",
         "The SOT-23A and SOT-89 versions use different pin numbers (Table 3-1)."],
        [S("Microchip MCP1703A datasheet DS20005122B (PDF)", "https://ww1.microchip.com/downloads/en/DeviceDoc/20005122B.pdf",
           "Table 3-1 MCP1703A pin function table (SOT-223: GND 2 and Tab, VOUT 3, VIN 1), features (2.7 V to 16.0 V, 250 mA, 2.0 uA, 625 mV)")],
        "check_mcp1703a_3302", meas("MCP1703A-3302", 3.3), "Reference, error amplifier and P-channel pass transistor.",
        note="The tab pad is modeled from the KiCad footprint (pin 2 net = GND).")

    # ------------------------------------------------------------ MCP1825S-3302 (SOT-223-3)
    ldo("mcp1825s-3302", "MCP1825S-3302 3.3 V 500 mA LDO (SOT-223-3)", "SOT-223",
        [P(1, "IN", "VIN", "power", "Input, 2.1 V to 6.0 V (Input Operating Voltage row). A 3.3 V output needs about 3.5 V in (dropout 210 mV typ at 500 mA).", ["pin 1"], accepts=[2.1, 6.0]),
         P(2, "GND", "GND (TAB)", "gnd", "Ground. The tab (pins 2 and 4 in the datasheet) is ground.", ["pin 2", "tab"]),
         P(3, "OUT", "VOUT", "power", "Regulated 3.3 V output. At least 1.0 uF is required for stability.", ["pin 3"], volts=3.3)],
        "MCP1825S-3302", "Microchip",
        "A 500 mA, low-dropout (210 mV typ) 3.3 V LDO in 3-pin SOT-223. Pins: VIN, GND, VOUT, tab = GND.",
        [["Output", "3.3 V fixed, 0.5% typ (datasheet features)"], ["Output current", "500 mA (datasheet features)"],
         ["Input", "2.1 V to 6.0 V (datasheet features)"], ["Dropout", "210 mV typ at 500 mA"], ["Supply current", "120 uA typ"]],
        ["Input maximum is 6.0 V: a 9 V or 12 V supply destroys it. Use the MCP1703A or AMS1117 for higher inputs.",
         "The tab is GND (pin 4 in the SOT-223 drawing), the opposite of an AMS1117 where the tab is VOUT.",
         "Minimum 1.0 uF on VOUT; the MCP1825S has no shutdown or power-good pin (those are on the 5-pin MCP1825).",
         "At 500 mA with 5 V in, 0.85 W is dissipated: use a copper pad."],
        [S("Microchip MCP1825/MCP1825S datasheet DS22056B (PDF)", "https://ww1.microchip.com/downloads/en/DeviceDoc/22056b.pdf",
           "Package Types p.1 (MCP1825S SOT-223-3: 1 VIN, 2 GND (TAB), 3 VOUT, 4 GND (TAB)), AC/DC characteristics: input 2.1 V to 6.0 V, dropout 210 mV typ, 500 mA")],
        "check_mcp1825s_3302", meas("MCP1825S-3302", 3.3), "Reference, error amplifier and pass transistor.")

    # ------------------------------------------------------------ LM2596 TO-220-5
    sk = lambda lab, v, extra="": f"""// {lab}: measure the {v} V output through a 10k / 10k divider on A0.
// Wiring: supply -> VIN (pin 1), GND (pin 3) -> GND, ON/OFF (pin 5) -> GND (on), output after the inductor -> 10k -> A0, A0 -> 10k -> GND.{extra}
// Ratio 0.5, so {v} V reads {v / 2:.2f} V on A0.

void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  float v = analogRead(A0) * 5.0 / 1023.0 / 0.5;
  Serial.print("{lab} output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}}
"""
    LMSRC = S("TI LM2596 datasheet SNVS124G (PDF)", TI + "lm2596.pdf",
              "Table 6-1 pin functions (TO-220 NDH and TO-263 KTT: 1 VIN, 2 Output, 3 Ground, 4 Feedback, 5 ON/OFF), 7.3 operating conditions 4.5 V to 40 V, electrical characteristics 5-V and adjustable versions")
    to220_5("lm2596-5-0", "LM2596-5.0 5 V 3 A buck regulator (TO-220-5)", "LM2596-5.0",
            lm2596_pins("Connect to the 5 V output (after the inductor): the fixed version has its divider inside, so this pin senses the output directly.",
                        [7.0, 40.0], "Input, 7 V to 40 V: the 5-V version's output row is specified for 7 V <= VIN <= 40 V at 0.2 A to 3 A (the general supply range is 4.5 V to 40 V).", tab=False),
            "A 3 A, 150 kHz step-down switching regulator with a fixed 5 V output. It needs an inductor, catch diode and capacitors.",
            [["Output", "5 V (4.8 V to 5.2 V at 25 C; datasheet 5-V version table)"], ["Output current", "3 A (datasheet features)"],
             ["Input", "7 V to 40 V (5-V version output row); supply 4.5 V to 40 V (operating conditions)"], ["Switching frequency", "150 kHz (datasheet features)"],
             ["Efficiency", "80% at 12 V in, 3 A (5-V table)"]],
            ["It is a controller with a switch only: without the inductor, Schottky catch diode (1N5822 class) and capacitors on pin 2 it does nothing useful.",
             "Pin 2 (OUTPUT) is the switching node, not the 5 V rail. The rail is after the inductor and goes back to pin 4.",
             "The LM2596 datasheet does not state what the TO-220 tab is wired to: do not bolt it to a shared grounded or live heatsink without measuring.",
             "Minimum input for 5 V regulation is about 7 V (output row); 5 V in cannot give 5 V out."],
            [LMSRC], "check_lm2596_50", sk("LM2596-5.0", 5.0), note="", tab_text="Metal tab of the TO-220 package. The LM2596 datasheet does not state its net here; treat it as unspecified and keep it isolated.")
    to220_5("lm2596-adj", "LM2596-ADJ adjustable 3 A buck regulator (TO-220-5)", "LM2596-ADJ",
            lm2596_pins("Feedback input, regulated to 1.23 V: connect the midpoint of a divider from the output to ground. VOUT = 1.23 V x (1 + R2/R1).",
                        [4.5, 40.0], "Input, 4.5 V to 40 V (adjustable-version table: 4.5 V <= VIN <= 40 V, 0.2 A to 3 A).", tab=False),
            "A 3 A, 150 kHz step-down switching regulator with a 1.2 V to 37 V adjustable output, set by two resistors on the FB pin.",
            [["Output range", "1.2 V to 37 V, +/-4% max (datasheet features)"], ["Feedback voltage", "1.23 V typ (adjustable table)"],
             ["Output current", "3 A (datasheet features)"], ["Input", "4.5 V to 40 V (adjustable table)"], ["Switching frequency", "150 kHz"]],
            ["The output is set only by the divider on FB (pin 4). A wrong resistor ratio gives the wrong voltage and the datasheet limits FB voltage to 25 V maximum.",
             "A buck converter only steps down: VIN has to stay above the set output voltage.",
             "Pin 2 is the switch node, not the output rail.",
             "Add the inductor, catch diode, input and output capacitors: the part cannot work alone."],
            [LMSRC], "check_lm2596_adj", sk("LM2596-ADJ", 5.0, "\n// Example: R1 = 1k (FB to GND) and R2 = 3.06k (output to FB) gives about 5 V."), tab_text="Metal tab of the TO-220 package. The LM2596 datasheet does not state its net here; treat it as unspecified and keep it isolated.")

    # ------------------------------------------------------------ LM2575-5.0
    to220_5("lm2575-5-0", "LM2575-5 5 V 1 A buck regulator (TO-220-5)", "LM2575-5",
            lm2596_pins("Connect to the 5 V output (after the inductor): the fixed version has its divider inside.",
                        [8.0, 40.0], "Input, 8 V to 40 V (LM2575-5 output row: 8.0 V <= Vin <= 40 V, 0.2 A to 1.0 A)."),
            "A 1 A, 52 kHz step-down switching regulator with a fixed 5 V output from onsemi.",
            [["Output", "5.0 V (4.8 V to 5.2 V at 25 C, LM2575-5 table)"], ["Output current", "1.0 A (datasheet features)"],
             ["Input", "8 V to 40 V (LM2575-5 output row); wide range 4.75 V to 40 V (features)"], ["Switching frequency", "52 kHz (datasheet features)"],
             ["Standby", "80 uA typical with ON/OFF high"]],
            ["It needs an inductor, a Schottky catch diode and capacitors; the chip alone is only the switch and control.",
             "Pin 2 is the switch node, not the 5 V rail.",
             "The heatsink surface is connected to pin 3 (GND).",
             "ON/OFF above about 1.4 V shuts it down; grounded or open it runs."],
            [S("onsemi LM2575 datasheet (PDF)", ONS + "lm2575-d.pdf",
               "page 1 pin list (TO-220 T/TV: 1 Vin, 2 Output, 3 Ground, 4 Feedback, 5 ON/OFF; heatsink surface connected to pin 3), electrical characteristics LM2575-5 (8.0 V <= Vin <= 40 V), 52 kHz, 1.0 A")],
            "check_lm2575_5", sk("LM2575-5", 5.0))

    # ------------------------------------------------------------ MC34063A (DIP-8)
    ldo("mc34063a", "MC34063A DC-DC converter controller (DIP-8)", "DIP-8",
        [P(1, "SWC", "Switch Collector", "analog", "Collector of the internal output switch (Q1). Up to 1.5 A.", ["pin 1"]),
         P(2, "SWE", "Switch Emitter", "analog", "Emitter of the output switch.", ["pin 2"]),
         P(3, "CT", "Timing Capacitor", "analog", "Timing capacitor to ground sets the switching frequency (up to 100 kHz).", ["pin 3"]),
         P(4, "GND", "GND", "gnd", GND_T, ["pin 4"]),
         P(5, "CINV", "Comparator Inverting Input", "sig_in", "Feedback input to the comparator; regulates to the internal 1.25 V reference through a divider from the output.", ["pin 5"]),
         P(6, "VCC", "VCC", "power", "Supply, 3.0 V to 40 V (datasheet features: operation from 3.0 V to 40 V input).", ["pin 6"], accepts=[3.0, 40.0]),
         P(7, "IPK", "Ipk Sense", "sig_in", "Peak current sense: a resistor from VCC to this pin sets the current limit.", ["pin 7"]),
         P(8, "DRVC", "Drive Collector", "analog", "Collector of the driver transistor Q2 that drives the switch.", ["pin 8"])],
        "MC34063A", "onsemi",
        "A 1.5 A switching regulator controller that builds step-down, step-up or inverting converters with an inductor, a diode and a few parts.",
        [["Input", "3.0 V to 40 V (datasheet features)"], ["Output switch current", "up to 1.5 A (features)"],
         ["Reference", "1.25 V, 2% (features and figure 1)"], ["Switching frequency", "up to 100 kHz (features)"]],
        ["The pins are not a regulator's IN, OUT, GND: it is a controller, the switch collector and emitter are pins 1 and 2 and the topology decides how they connect.",
         "Pin 7 sense resistor sets the peak current: the datasheet's current-limit circuit trips on the voltage across it.",
         "The datasheet's representative schematic prints the pin numbers in a bottom view; the numbers themselves are unchanged on the DIP-8 (pin 1 is next to the notch dot).",
         "Frequency is 100 kHz at best, so inductors must be larger than for modern converters."],
        [S("onsemi MC34063A datasheet (PDF)", ONS + "mc34063a-d.pdf",
           "page 1 representative schematic and pin labels (1 Switch Collector, 2 Switch Emitter, 3 Timing Capacitor, 4 GND, 5 Comparator Inverting Input, 6 VCC, 7 Ipk Sense, 8 Drive Collector), features")],
        "check_mc34063a", B.A.note_sketch("MC34063A", "MC34063A: a switching controller, build the inductor circuit from the datasheet."),
        "Oscillator, comparator with 1.25 V reference, current limiter and a driver plus output switch.",
        note="The 3.0 V to 40 V window is the features-list input range.")

    # ------------------------------------------------------------ MP1584
    ldo("mp1584", "MP1584 3 A 28 V buck converter (SOIC-8E)", "SOIC-8-EP",
        [P(1, "SW", "SW", "analog", "Switch node: inductor and Schottky catch diode connect here.", ["pin 1"]),
         P(2, "EN", "EN", "sig_in", "Enable: pulled below the threshold it shuts down, above it or floating it runs.", ["pin 2"]),
         P(3, "COMP", "COMP", "analog", "Error amplifier output: loop compensation network.", ["pin 3"]),
         P(4, "FB", "FB", "sig_in", "Feedback: divider from the output sets VOUT against the internal 0.8 V reference.", ["pin 4"]),
         P(5, "GND", "GND", "gnd", "Ground. The exposed pad is the same net: solder it to a ground plane.", ["pin 5", "exposed pad"]),
         P(6, "FREQ", "FREQ", "analog", "Frequency program: a resistor to ground sets the switching frequency.", ["pin 6"]),
         P(7, "VIN", "VIN", "power", "Input supply, 4.5 V to 28 V (Recommended Operating Conditions). Decouple close to the pin.", ["pin 7"], accepts=[4.5, 28.0]),
         P(8, "BST", "BST", "analog", "Bootstrap: a capacitor from here to SW powers the high-side driver.", ["pin 8"])],
        "MP1584", "Monolithic Power Systems",
        "The chip on the tiny LM2596-sized 'mini 3 A buck' boards: 4.5 V to 28 V in, 3 A out, 1.5 MHz, adjustable output.",
        [["Input", "4.5 V to 28 V (Recommended Operating Conditions)"], ["Output current", "3 A (datasheet title)"],
         ["Switching frequency", "1.5 MHz (datasheet title)"], ["Feedback reference", "0.8 V (pin FB description)"], ["Output range", "0.8 V to 25 V (Recommended Operating Conditions)"]],
        ["The datasheet marks it NOT RECOMMENDED FOR NEW DESIGNS (refer to MP2338), but it is still on millions of modules.",
         "SW is pin 1 and BST is pin 8: do not read it like a regulator with IN on pin 1.",
         "The SOIC8E exposed pad must go to ground for the 3 A rating.",
         "VIN is limited to 28 V (Recommended Operating Conditions): a 24 V supply with spikes leaves little margin."],
        [S("MPS MP1584 datasheet Rev. 1.0 (PDF, M5Stack-hosted copy)", "https://m5stack.oss-cn-shenzhen.aliyuncs.com/resource/docs/datasheet/module/RCA%20Module%2013.2/MP1584EN_LF_Z.pdf",
           "PIN FUNCTIONS table (SOIC: 1 SW, 2 EN, 3 COMP, 4 FB, 5 GND/exposed pad, 6 FREQ, 7 VIN, 8 BST), Recommended Operating Conditions VIN 4.5 V to 28 V, VOUT 0.8 V to 25 V, 3 A, 1.5 MHz")],
        "check_mp1584", B.A.note_sketch("MP1584", "MP1584: a buck converter chip, build it from the datasheet circuit."),
        "A buck converter with an integrated high-side switch and current-mode control.",
        note="The exposed pad (pad 9) is drawn from the KiCad footprint; it is the GND net.")

    # ------------------------------------------------------------ MP2307
    ldo("mp2307", "MP2307 3 A 23 V buck converter (SOIC-8E)", "SOIC-8-EP",
        [P(1, "BS", "BS", "analog", "High-side gate drive boost input: 10 nF or more from SW to BS.", ["pin 1"]),
         P(2, "IN", "IN", "power", "Power input, 4.75 V to 23 V (Recommended Operating Conditions and pin description).", ["pin 2"], accepts=[4.75, 23.0]),
         P(3, "SW", "SW", "analog", "Switching node to the output inductor.", ["pin 3"]),
         P(4, "GND", "GND", "gnd", "Ground; the exposed pad is connected to pin 4.", ["pin 4", "exposed pad"]),
         P(5, "FB", "FB", "sig_in", "Feedback: threshold 0.925 V through a divider from the output.", ["pin 5"]),
         P(6, "COMP", "COMP", "analog", "Compensation node: series RC to ground.", ["pin 6"]),
         P(7, "EN", "EN", "sig_in", "Enable: high turns on, low turns off. Tie to IN with 100 kOhm for automatic start-up.", ["pin 7"]),
         P(8, "SS", "SS", "analog", "Soft-start: a capacitor to ground sets the time; 0.1 uF gives 15 ms.", ["pin 8"])],
        "MP2307", "Monolithic Power Systems",
        "A 3 A synchronous step-down converter (4.75 V to 23 V in, 340 kHz) with internal 100 mOhm switches; common on small buck modules.",
        [["Input", "4.75 V to 23 V (Recommended Operating Conditions)"], ["Output current", "3 A (datasheet title)"], ["Output", "0.925 V to 20 V adjustable"],
         ["Switching frequency", "340 kHz (datasheet title)"], ["Feedback threshold", "0.925 V (pin FB description)"]],
        ["The pin order is BS, IN, SW, GND, FB, COMP, EN, SS: IN is pin 2, not pin 1.",
         "Without a bootstrap capacitor between SW and BS the high-side switch never turns on.",
         "Absolute maximum input is 26 V; stay inside 23 V.",
         "The EN pin must be driven or pulled up to IN."],
        [S("MPS MP2307 datasheet Rev. 1.9 (PDF, Adafruit-hosted copy)", "https://cdn-shop.adafruit.com/datasheets/MP2307_r1.9.pdf",
           "PIN FUNCTIONS table (1 BS, 2 IN, 3 SW, 4 GND, 5 FB, 6 COMP, 7 EN, 8 SS), Recommended Operating Conditions input 4.75 V to 23 V, 0.925 V feedback")],
        "check_mp2307", B.A.note_sketch("MP2307", "MP2307: a buck converter chip, build it from the datasheet circuit."),
        "A synchronous buck converter with integrated high-side and low-side MOSFETs.",
        note="The exposed pad (pad 9) is drawn from the KiCad footprint; it is the GND net.")

    # ------------------------------------------------------------ TPS5430
    ldo("tps5430", "TPS5430 3 A 36 V buck converter (SO PowerPAD)", "SOIC-8-EP",
        [P(1, "BOOT", "BOOT", "analog", "Boost capacitor for the high-side gate driver: 10 nF low-ESR from BOOT to PH.", ["pin 1"]),
         P(2, "NC2", "NC", "nc", "Not connected internally.", ["pin 2"]),
         P(3, "NC3", "NC", "nc", "Not connected internally.", ["pin 3"]),
         P(4, "VSENSE", "VSENSE", "sig_in", "Feedback voltage from the output divider.", ["pin 4"]),
         P(5, "ENA", "ENA", "sig_in", "Enable: below 0.5 V stops switching, above 1.3 V starts. Can float (1.5 MOhm pull-up inside): do not add a resistor to ground.", ["pin 5"]),
         P(6, "GND", "GND", "gnd", "Ground; connect to the thermal pad.", ["pin 6", "thermal pad"]),
         P(7, "VIN", "VIN", "power", "Input supply, 5.5 V to 36 V for the TPS5430 (Recommended Operating Conditions). Bypass within 1 mm.", ["pin 7"], accepts=[5.5, 36.0]),
         P(8, "PH", "PH", "analog", "Source of the high-side MOSFET: inductor and catch diode.", ["pin 8"])],
        "TPS5430", "TI",
        "A 3 A, 500 kHz step-down converter with an integrated 100 mOhm switch and internal compensation, 5.5 V to 36 V in.",
        [["Input", "5.5 V to 36 V (TPS5430, Recommended Operating Conditions)"], ["Output current", "3 A continuous, 4 A peak"],
         ["Switching frequency", "500 kHz fixed"], ["Reference", "1.22 V, 1.5% (datasheet features)"]],
        ["The TPS5431 has the same pins but only 5.5 V to 23 V input.",
         "The PowerPAD must be soldered to ground for thermal performance; GND pin 6 connects to it.",
         "Do not put a resistor from ENA to ground: it has an internal 1.5 MOhm pull-up and the divider would disable the part.",
         "Pins 2 and 3 are NC; the supply is pin 7, not pin 1."],
        [S("TI TPS5430 / TPS5431 datasheet SLVS632L (PDF)", TI + "tps5430.pdf",
           "Table 4-1 pin functions (DDA 8-pin HSOIC: 1 BOOT, 2 NC, 3 NC, 4 VSENSE, 5 ENA, 6 GND, 7 VIN, 8 PH, DAP), 5.3 Recommended Operating Conditions")],
        "check_tps5430", B.A.note_sketch("TPS5430", "TPS5430: a buck converter chip, build it from the datasheet circuit."),
        "A buck converter with an integrated N-channel switch and a fixed-frequency PWM controller.",
        note="The exposed pad (pad 9) is drawn from the KiCad footprint; it is the GND net.")

    # ------------------------------------------------------------ TPS61023
    ldo("tps61023", "TPS61023 3.7 A boost converter (SOT563, DRL)", "SOT-563",
        [P(1, "FB", "FB", "sig_in", "Feedback of the adjustable output: divider from VOUT.", ["pin 1"]),
         P(2, "EN", "EN", "sig_in", "Enable: logic high enables, low disables.", ["pin 2"]),
         P(3, "VIN", "VIN", "power", "Supply input, 0.5 V to 5.5 V (Recommended Operating Conditions; 1.8 V is needed to start up).", ["pin 3"], accepts=[0.5, 5.5]),
         P(4, "GND", "GND", "gnd", "Ground.", ["pin 4"]),
         P(5, "SW", "SW", "analog", "Switch node: connected to the inductor.", ["pin 5"]),
         P(6, "VOUT", "VOUT", "power", "Boost output, set between 2.2 V and 5.5 V by the divider.", ["pin 6"], volts=5.0)],
        "TPS61023", "TI",
        "A tiny boost converter (SOT563, 1.2 x 1.6 mm) with a 3.7 A valley current limit that runs from 0.5 V once started.",
        [["Input", "0.5 V to 5.5 V; 1.8 V to start up (datasheet features)"], ["Output setting", "2.2 V to 5.5 V"],
         ["Switch current limit", "3.7 A valley (features)"], ["Switching frequency", "1 MHz above 1.5 V in (features)"],
         ["Efficiency", "94% at 3.6 V in, 5 V out, 1.5 A"]],
        ["The output voltage is whatever the FB divider sets; VOUT in this model shows 5 V as the typical example from the datasheet.",
         "It needs 1.8 V to start; once running, it keeps going down to 0.5 V.",
         "When VIN > VOUT it enters pass-through mode: the output is not regulated below the input.",
         "SOT563 is 1.2 x 1.6 mm: hand soldering is very hard."],
        [S("TI TPS61023 datasheet SLVSF14B (PDF)", TI + "tps61023.pdf",
           "Figure 5-1 and Pin Functions table (DRL 6-pin SOT563: 1 FB, 2 EN, 3 VIN, 4 GND, 5 SW, 6 VOUT), 6.3 Recommended Operating Conditions (0.5 V to 5.5 V in, 2.2 V to 5.5 V out), features")],
        "check_tps61023", B.A.note_sketch("TPS61023", "TPS61023: a 0.5 V to 5.5 V input boost converter, build it from the datasheet circuit."),
        "Synchronous boost converter with a low-side and high-side MOSFET.")


if __name__ == "__main__":
    main()
