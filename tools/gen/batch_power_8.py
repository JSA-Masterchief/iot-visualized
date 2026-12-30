"""Batch power_8: MT3608, XL6009, TP4056, MCP73831, MCP73832, BQ24075, DW01A, FS8205A, LM336-2.5, LM385-1.2.
Helpers come from batch_power_6/7 (and batch_analog_5). Pin numbers: each datasheet's pin table or drawing (named in sources;
rendered drawings read for FS8205A, TP4056, DW01A, LM336, LM385). Input windows: Recommended Operating Conditions or the
electrical-table row named in the pin text.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_power_6 as B
from batch_power_6 import P, S, ldo, GND_T, TI
from common import part, kicad, emit

B.A.SMDFP.update({
    "QFN-16": ("Package_DFN_QFN.pretty/QFN-16-1EP_3x3mm_P0.5mm_EP1.9x1.9mm", (3.0, 3.0, 0.8)),
    "TSSOP-8": ("Package_SO.pretty/TSSOP-8_4.4x3mm_P0.65mm", (3.0, 3.0, 1.1)),
})
NS = B.A.note_sketch
TO92_FP = "Package_TO_SOT_THT.pretty/TO-92_Inline.kicad_mod"


def main():
    # ------------------------------------------------------------ MT3608
    ldo("mt3608", "MT3608 2 A boost converter (SOT-23-6)", "SOT-23-6",
        [P(1, "SW", "SW", "analog", "Switch node: the drain of the internal MOSFET. The inductor and the output rectifier (Schottky diode) connect here; it can swing between GND and 28 V.", ["pin 1"]),
         P(2, "GND", "GND", "gnd", GND_T, ["pin 2"]),
         P(3, "FB", "FB", "sig_in", "Feedback input, regulated to 0.6 V: a resistor divider from the output sets VOUT = 0.6 V x (1 + R1/R2).", ["pin 3"]),
         P(4, "EN", "EN", "sig_in", "Enable: high (1.5 V or more) turns the converter on, low (0.4 V or less) turns it off. Tie it to IN for automatic start-up.", ["pin 4"]),
         P(5, "IN", "IN", "power", "Input supply, 2 V to 24 V (Operating Input Voltage row, electrical characteristics). Must be bypassed locally.", ["pin 5"], accepts=[2.0, 24.0]),
         P(6, "NC", "NC", "nc", "No connection.", ["pin 6"])],
        "MT3608", "Aerosemi",
        "The chip on the common blue 'MT3608 2 A boost' modules: 2 V to 24 V in, up to 28 V out, 1.2 MHz, set by a feedback divider.",
        [["Input", "2 V to 24 V (electrical characteristics)"], ["Output", "up to 28 V (datasheet features)"], ["Switch current limit", "4 A internal (features)"],
         ["Switching frequency", "1.2 MHz fixed (features)"], ["Feedback voltage", "0.6 V (0.588 V to 0.612 V, electrical table)"]],
        ["It only boosts: the output is always at or above the input minus a diode drop. Feeding 12 V and asking for 5 V gives about 11.5 V.",
         "SW is pin 1 and IN is pin 5. Do not read it like a three-pin regulator.",
         "Output is set only by the feedback divider on FB; a wrong divider can give up to 28 V, above the ratings of the loads and the output capacitor.",
         "The datasheet absolute maximum for IN and EN is 26 V and for SW 30 V."],
        [S("Aerosemi MT3608 datasheet (PDF, Olimex-hosted copy)", "https://www.olimex.com/Products/Breadboarding/BB-PWR-3608/resources/MT3608.pdf",
           "pin description p.2 (1 SW, 2 GND, 3 FB, 4 EN, 5 IN, 6 NC), electrical characteristics p.3 (input 2 V to 24 V, FB 0.588-0.612 V, EN 1.5 V / 0.4 V), features")],
        "check_mt3608", NS("MT3608", "MT3608: a boost converter chip, build it from the datasheet circuit."),
        "A current-mode boost converter with an 80 mOhm power MOSFET and an internal 4 A current limit.")

    # ------------------------------------------------------------ XL6009
    ldo("xl6009", "XL6009 4 A boost/buck-boost converter (TO-263-5)", "TO-263-5",
        [P(1, "GND", "GND", "gnd", GND_T, ["pin 1"]),
         P(2, "EN", "EN", "sig_in", "Enable: low turns the device off, high turns it on, floating defaults to high (datasheet). About 1.4 V on, 0.8 V off.", ["pin 2"]),
         P(3, "SW", "SW", "analog", "Power switch output: the inductor and diode connect here. The metal tab is this same net and is at the switching voltage (up to 60 V).", ["pin 3", "tab"]),
         P(4, "VIN", "VIN", "power", "Supply input, 5 V to 32 V (pin description and input operation voltage row). Bypass to GND with a large capacitor.", ["pin 4"], accepts=[5.0, 32.0]),
         P(5, "FB", "FB", "sig_in", "Feedback: a divider from the output sets VOUT against the 1.25 V feedback threshold.", ["pin 5"])],
        "XL6009", "XLSEMI",
        "The chip on the common 'XL6009 4 A boost' modules: 5 V to 32 V in, 400 kHz, 4 A switch, boost, buck-boost or inverting.",
        [["Input", "5 V to 32 V (datasheet features and electrical table)"], ["Switch current limit", "4 A (electrical table)"],
         ["Switching frequency", "400 kHz (320 to 480 kHz, electrical table)"], ["Feedback", "1.25 V (1.213 V to 1.287 V)"], ["Absolute maximum", "VIN 36 V, switch pin 60 V"]],
        ["The metal tab is the SW node, not ground: bolting it to a grounded heatsink shorts the switch.",
         "Pin order is GND, EN, SW, VIN, FB: VIN is pin 4 and FB pin 5.",
         "Input maximum is 32 V in the electrical table (36 V absolute): not for 48 V.",
         "Some modules sold as XL6009 are clones with different limits; this model follows XLSEMI's Rev 1.1 datasheet."],
        [S("XLSEMI XL6009 datasheet Rev 1.1 (PDF, Makerfabs-hosted copy)", "https://www.makerfabs.com/desfile/files/Makerfabs-XL6009.pdf",
           "Figure 2 pin configuration TO263-5L (1 GND, 2 EN, 3 SW, 4 VIN, 5 FB, metal tab SW) and Table 1, electrical characteristics: input 5 V to 32 V, 4 A, 400 kHz, VFB 1.25 V")],
        "check_xl6009", NS("XL6009", "XL6009: a boost/buck-boost converter chip, build it from the datasheet circuit."),
        "A current-mode DC-DC converter with an internal N-channel power MOSFET and fixed-frequency oscillator.")

    # ------------------------------------------------------------ TP4056
    ldo("tp4056", "TP4056 1 A Li-ion charger (SOP-8)", "SOP-8-EP",
        [P(1, "TEMP", "TEMP", "analog", "Battery temperature input: connect to an NTC thermistor in the pack. Charging pauses if it is below 45% or above 80% of the supply voltage. Ground it to disable the function.", ["pin 1"]),
         P(2, "PROG", "PROG", "analog", "Charge-current set: a resistor to GND sets it. IBAT = (VPROG / RPROG) x 1200 with VPROG = 1 V, so 1.2 kOhm gives 1000 mA. The pin voltage also monitors the current.", ["pin 2"]),
         P(3, "GND", "GND", "gnd", GND_T, ["pin 3"]),
         P(4, "VCC", "VCC", "power", "Input supply, 4.0 V to 8.0 V (Input Supply Voltage row, electrical characteristics; 5 V typical).", ["pin 4"], accepts=[4.0, 8.0]),
         P(5, "BAT", "BAT", "power", "Battery connection: the positive terminal of the cell. Regulated to 4.2 V while charging.", ["pin 5"], volts=4.2),
         P(6, "STDBY", "STDBY", "sig_out", "Open-drain status output: pulled low when charge has terminated, otherwise high impedance.", ["pin 6"]),
         P(7, "CHRG", "CHRG", "sig_out", "Open-drain status output: pulled low while the battery is charging, otherwise high impedance.", ["pin 7"]),
         P(8, "CE", "CE", "sig_in", "Chip enable: high (TTL/CMOS) for normal operation, low disables the charger.", ["pin 8"])],
        "TP4056", "NanJing Top Power",
        "A 1 A linear charger for one Li-ion cell in SOP-8: constant current then constant 4.2 V, set by one resistor.",
        [["Charge voltage", "4.2 V +/-1.5% (4.137 V to 4.263 V, electrical table)"], ["Charge current", "up to 1000 mA, set by RPROG"],
         ["Input", "4.0 V to 8.0 V (electrical table)"], ["Trickle threshold", "2.9 V (datasheet features)"], ["Termination", "C/10"]],
        ["It charges a single 4.2 V Li-ion/LiPo cell only: never use it on a 2-cell pack or a different chemistry.",
         "Pin 6 is STDBY and pin 7 is CHRG: both are open-drain, so they need a pull-up or an LED to a positive rail.",
         "The exposed pad (radiator) is to be connected to GND or left alone, per the datasheet; it carries the heat at high charge current.",
         "Thermal regulation limits the current when the die hits 145 C, so a 1 A setting on a small board will taper off."],
        [S("NanJing Top Power TP4056 datasheet (PDF, SparkFun CDN copy)", "https://dlnmh9ip6v2uc.cloudfront.net/datasheets/Prototyping/TP4056.pdf",
           "pin descriptions p.2 (TEMP 1, PROG 2, GND 3, Vcc 4, BAT 5, STDBY 6, CHRG 7, CE 8), electrical characteristics: VCC 4.0 V to 8.0 V, float voltage 4.2 V, trickle 2.9 V")],
        "check_tp4056", NS("TP4056", "TP4056: a Li-ion charger chip. Charge only one 4.2 V cell."),
        "A constant-current / constant-voltage linear charger with an internal PMOSFET pass element.",
        note="The exposed pad (pad 9) is drawn from the KiCad footprint (the datasheet says to connect it to GND).")

    # ------------------------------------------------------------ MCP73831 / MCP73832
    for cid, num, stat_text, stat_kind in [
            ("mcp73831", "MCP73831", "Charge status output, tri-state logic on the MCP73831: low while charging, high when done, high impedance with no battery or in shutdown. Can drive an LED or a microcontroller input.", "sig_out"),
            ("mcp73832", "MCP73832", "Charge status output, open-drain on the MCP73832: pulls low while charging and is otherwise high impedance. Needs a pull-up or an LED to VDD.", "sig_out")]:
        ldo(cid, f"{num} 500 mA Li-ion charger, 4.20 V (SOT-23-5)", "SOT-23-5",
            [P(1, "STAT", "STAT", stat_kind, stat_text, ["pin 1"]),
             P(2, "VSS", "VSS", "gnd", "Battery management 0 V reference: the negative terminal of the battery and the input supply.", ["pin 2"]),
             P(3, "VBAT", "VBAT", "power", "Battery charge control output: connect to the positive terminal of the battery. Bypass with at least 4.7 uF. Regulates to 4.20 V in the -2 option.", ["pin 3"], volts=4.2),
             P(4, "VDD", "VDD", "power", "Input supply: the datasheet recommends VREG + 0.3 V to 6 V, so 4.5 V to 6.0 V for the 4.20 V option (supply voltage row: 3.75 V to 6 V). Bypass with at least 4.7 uF.", ["pin 4"], accepts=[4.5, 6.0]),
             P(5, "PROG", "PROG", "analog", "Charge current set: a resistor to VSS scales the preconditioning, fast-charge and termination currents (15 mA to 500 mA). Leaving it floating disables the charger.", ["pin 5"])],
            num, "Microchip",
            f"A single-cell Li-ion/Li-polymer linear charge controller, up to 500 mA, 4.20 V option, in SOT-23-5 ({num}: "
            + ("tri-state STAT" if cid == "mcp73831" else "open-drain STAT") + ").",
            [["Regulation voltage", "4.20 V option (+/-0.75%, features; 4.168 V to 4.232 V)"], ["Charge current", "15 mA to 500 mA (features)"],
             ["Supply", "VREG + 0.3 V to 6 V recommended; 3.75 V to 6 V (electrical table)"], ["Status output", "tri-state" if cid == "mcp73831" else "open-drain"]],
            ["Four regulation options exist (4.20, 4.35, 4.40, 4.50 V): this model is the 4.20 V one. A 4.35 V or higher option overcharges a standard cell.",
             "SOT-23-5 pin order is STAT, VSS, VBAT, VDD, PROG. The DFN-8 version numbers the pins differently.",
             "PROG must have a resistor: a floating PROG disables the charger.",
             f"{num} STAT is " + ("tri-state: do not wire it to an open-drain bus." if cid == "mcp73831" else "open-drain: it needs a pull-up to read as a logic high.")],
            [S("Microchip MCP73831/2 datasheet DS20001984H (PDF)", "https://ww1.microchip.com/downloads/en/DeviceDoc/MCP73831-Family-Data-Sheet-DS20001984H.pdf",
               "pin function table (SOT-23-5: 1 STAT, 2 VSS, 3 VBAT, 4 VDD, 5 PROG), section 3.1 supply recommendation, electrical characteristics: supply 3.75 V to 6 V, VREG 4.20 V, features")],
            f"check_{cid}", NS(num, f"{num}: a Li-ion charger chip. Charge only one cell of the matching voltage option."),
            "A linear charge controller with an integrated pass transistor and current sense.")

    # ------------------------------------------------------------ BQ24075
    ldo("bq24075", "BQ24075 1.5 A Li-ion charger with power path (VQFN-16)", "QFN-16",
        [P(1, "TS", "TS", "analog", "External NTC thermistor input (10 kOhm NTC). If unused, connect a fixed 10 kOhm resistor to VSS.", ["pin 1"]),
         P(2, "BAT_A", "BAT", "power", "Charger power stage output and battery voltage sense (pins 2 and 3). Connect to the battery positive; bypass with 4.7 uF to 47 uF.", ["pin 2"], volts=4.2),
         P(3, "BAT_B", "BAT", "power", "Second BAT pin, tied to pin 2.", ["pin 3"], volts=4.2),
         P(4, "CE", "CE", "sig_in", "Charge enable, active-low: high disables charging (OUT still works), low enables. Internal 285 kOhm pull-down; do not leave it open.", ["pin 4"]),
         P(5, "EN2", "EN2", "sig_in", "Input current limit select with EN1: 00 = 100 mA (USB100), 01 = 500 mA (USB500), 10 = set by ILIM resistor, 11 = standby. Internal pull-down; do not leave open.", ["pin 5"]),
         P(6, "EN1", "EN1", "sig_in", "Second input current limit select (see EN2).", ["pin 6"]),
         P(7, "PGOOD", "PGOOD", "sig_out", "Open-drain power-good output: low when a valid input is present. Needs a pull-up or an LED.", ["pin 7"]),
         P(8, "VSS", "VSS", "gnd", "Ground. Also connects to the thermal pad.", ["pin 8", "thermal pad"]),
         P(9, "CHG", "CHG", "sig_out", "Open-drain charge status: low while charging, high impedance when done or disabled.", ["pin 9"]),
         P(10, "OUT_A", "OUT", "power", "System supply output (pins 10 and 11): regulated 5.5 V on the BQ24075 while the input is valid, otherwise connected to the battery.", ["pin 10"], volts=5.5),
         P(11, "OUT_B", "OUT", "power", "Second OUT pin, tied to pin 10.", ["pin 11"], volts=5.5),
         P(12, "ILIM", "ILIM", "analog", "Adjustable input current limit: 1100 ohm to 8 kOhm to VSS (when EN2 = 1, EN1 = 0). Leaving it open disables charging.", ["pin 12"]),
         P(13, "IN", "IN", "power", "Input power from the adapter or USB. Operating range 4.35 V to 6.4 V for the BQ24075 (Recommended Operating Conditions); up to 26 V is tolerated without damage but operation is suspended above the 6.6 V OVP threshold. Bypass 1 uF to 10 uF.", ["pin 13"], accepts=[4.35, 6.4]),
         P(14, "TMR", "TMR", "analog", "Safety timer programming: ground to disable the timers, 18 kOhm to 72 kOhm to program them, open for the default.", ["pin 14"]),
         P(15, "SYSOFF", "SYSOFF", "sig_in", "System off (BQ24075 only): high turns off the battery-to-system FET and disables charging. Pulled up internally to VBAT.", ["pin 15"]),
         P(16, "ISET", "ISET", "analog", "Fast-charge current set: 590 ohm to 8.9 kOhm to VSS. Charging is disabled if it is open.", ["pin 16"])],
        "BQ24075", "TI",
        "A 1-cell linear charger with a power path: the system runs from the adapter while the battery charges, up to 1.5 A, USB-compliant.",
        [["Input operating range", "4.35 V to 6.4 V (BQ24075, Recommended Operating Conditions); 26 V tolerated"], ["Charge current", "up to 1.5 A"],
         ["Battery regulation", "4.2 V (device comparison table)"], ["System output", "5.5 V regulated (VOUT(REG), device comparison table)"], ["Overvoltage", "6.6 V OVP threshold"]],
        ["The datasheet's pin table says the input operating range is 4.35 V to 6.6 V; the Recommended Operating Conditions table says 6.4 V. This model uses the conservative 6.4 V.",
         "EN1, EN2, CE and SYSOFF must be driven: do not leave them open.",
         "BAT (pins 2, 3) and OUT (pins 10, 11) are each two pads that must be tied together.",
         "Charging is disabled unless ISET (and ILIM in the programmable mode) has its resistor."],
        [S("TI BQ2407x datasheet SLUS810N (PDF)", TI + "bq24075.pdf",
           "Figure 7-3 BQ24075 RGT0016C 16-pin top view and Table 7-1 pin functions ('75 column: BAT 2/3, CE 4, CHG 9, EN1 6, EN2 5, ILIM 12, IN 13, ISET 16, OUT 10/11, PGOOD 7, SYSOFF 15, TMR 14, TS 1, VSS 8), 8.3 Recommended Operating Conditions, device comparison table")],
        "check_bq24075", NS("BQ24075", "BQ24075: a Li-ion charger with power path. Charge only one 4.2 V cell."),
        "A linear battery charger with a dynamic power-path switch between the input, the battery and the system.",
        note="The thermal pad (pad 17) is drawn from the KiCad footprint and is the VSS net.")

    # ------------------------------------------------------------ DW01A
    ldo("dw01a", "DW01A Li-ion battery protection IC (SOT-23-6)", "SOT-23-6",
        [P(1, "OD", "OD", "sig_out", "Gate drive for the discharge-control MOSFET (the one in the FS8205A).", ["pin 1"]),
         P(2, "CS", "CS", "sig_in", "Current sense and charger-detect input, measured across the two MOSFETs.", ["pin 2"]),
         P(3, "OC", "OC", "sig_out", "Gate drive for the charge-control MOSFET.", ["pin 3"]),
         P(4, "TD", "TD", "analog", "Test pin that reduces the delay times; leave it open in normal use.", ["pin 4"]),
         P(5, "VCC", "VCC", "power", "Power supply, taken from the battery positive through a 100 ohm resistor. The window is the cell voltage: tested at 2.0 V and 3.9 V, overcharge protection at 4.25 V to 4.35 V.", ["pin 5"], accepts=[2.0, 4.35]),
         P(6, "GND", "GND", "gnd", "Ground: the battery negative terminal.", ["pin 6"])],
        "DW01A", "Fortune Semiconductor",
        "A one-cell Li-ion protection IC: overcharge 4.30 V, overdischarge 2.40 V and overcurrent cut-off, driving two back-to-back MOSFETs (usually an FS8205A).",
        [["Overcharge protection", "4.30 V +/-50 mV (datasheet features)"], ["Overdischarge protection", "2.40 V +/-100 mV"],
         ["Overcurrent protection", "150 mV across the MOSFETs (120-180 mV)"], ["Supply current", "3.0 uA typ at VCC = 3.9 V"], ["Package", "SOT-23-6"]],
        ["It is a controller: it does nothing without the two MOSFETs (the FS8205A) in series with the battery negative.",
         "VCC is fed through a 100 ohm resistor from the cell, and the absolute maximum is GND + 10 V.",
         "Datasheet revisions differ in thresholds; this model follows Rev. 1.2.",
         "Pin 1 is OD (discharge gate), pin 3 is OC (charge gate): swapping them blocks the wrong direction."],
        [S("Fortune Semiconductor DW01A datasheet Rev. 1.2 (PDF)", "http://www.ic-fortune.com/upload/Download/DW01A-DS-12_EN.pdf",
           "section 6 pin configuration (1 OD, 2 CS, 3 OC, 4 TD, 5 VCC, 6 GND, SOT-23-6), electrical characteristics (VOCP 4.25-4.35 V, VODP 2.30-2.50 V, VOIP 120-180 mV, ICC 3.0 uA at 3.9 V, IOD at 2.0 V)")],
        "check_dw01a", NS("DW01A", "DW01A: a protection IC for one Li-ion cell, used with two MOSFETs."),
        "Overcharge, overdischarge and overcurrent detectors with internal delay timers and two gate drivers.")

    # ------------------------------------------------------------ FS8205A
    ldo("fs8205a", "FS8205A dual N-channel MOSFET (TSSOP-8)", "TSSOP-8",
        [P(1, "D12_A", "D12", "lead", "Common drain of both MOSFETs (pins 1 and 8 are the same net).", ["pin 1"]),
         P(2, "S1_A", "S1", "lead", "Source of MOSFET 1 (pins 2 and 3).", ["pin 2"]),
         P(3, "S1_B", "S1", "lead", "Source of MOSFET 1, tied to pin 2.", ["pin 3"]),
         P(4, "G1", "G1", "lead", "Gate of MOSFET 1 (driven by DW01A OD).", ["pin 4"]),
         P(5, "G2", "G2", "lead", "Gate of MOSFET 2 (driven by DW01A OC).", ["pin 5"]),
         P(6, "S2_A", "S2", "lead", "Source of MOSFET 2 (pins 6 and 7).", ["pin 6"]),
         P(7, "S2_B", "S2", "lead", "Source of MOSFET 2, tied to pin 6.", ["pin 7"]),
         P(8, "D12_B", "D12", "lead", "Common drain of both MOSFETs, tied to pin 1.", ["pin 8"])],
        "FS8205A", "Fortune Semiconductor",
        "Two 20 V N-channel MOSFETs with a common drain in TSSOP-8: the back-to-back switch in Li-ion protection circuits with a DW01A.",
        [["Drain-source voltage", "20 V (absolute maximum)"], ["Gate-source voltage", "+/-12 V"], ["On-resistance", "28 mOhm max at VGS 4.5 V, ID 4 A; 37 mOhm max at 2.5 V, 3 A"],
         ["Continuous current", "6 A at 25 C"], ["Gate threshold", "0.45 V to 1.2 V"]],
        ["The two MOSFETs share the drain (pins 1 and 8): they sit back to back so they block current in both directions.",
         "Pins 2/3 are S1, pins 6/7 are S2: connect both pins of each pair.",
         "In a DW01A circuit the battery negative goes to S1 and the load/charger negative to S2 (see the DW01A application circuit).",
         "20 V and +/-12 V are absolute maxima: a 1-cell pack is far below them but a charger spike is not."],
        [S("Fortune Semiconductor FS8205A datasheet Rev. 1.7 (PDF)", "https://www.ic-fortune.com/upload/Download/FS8205A-DS-17_EN.pdf",
           "section 4 pin assignment TSSOP-8 top view (1 D12, 2 S1, 3 S1, 4 G1, 5 G2, 6 S2, 7 S2, 8 D12), absolute maximum ratings and electrical characteristics")],
        "check_fs8205a", NS("FS8205A", "FS8205A: a dual MOSFET for battery protection."),
        "Two N-channel enhancement MOSFETs with a shared drain.")

    # ------------------------------------------------------------ LM336-2.5 (SOIC-8)
    ldo("lm336-2-5", "LM336-2.5 2.5 V shunt reference (SOIC-8, D)", "SOIC-8",
        [P(1, "NC1", "NC", "nc", "No internal connection.", ["pin 1"]),
         P(2, "NC2", "NC", "nc", "No internal connection.", ["pin 2"]),
         P(3, "NC3", "NC", "nc", "No internal connection.", ["pin 3"]),
         P(4, "ANODE", "ANODE", "anode", "Anode: the low side of the reference (ground side), D package pin 4.", ["pin 4"]),
         P(5, "ADJ", "ADJ", "analog", "Adjust: a trimmer here sets the reference voltage and temperature coefficient. Leave open if unused.", ["pin 5"]),
         P(6, "NC6", "NC", "nc", "No internal connection.", ["pin 6"]),
         P(7, "NC7", "NC", "nc", "No internal connection.", ["pin 7"]),
         P(8, "CATHODE", "CATHODE", "cathode", "Cathode: the 2.5 V reference voltage appears here relative to the anode. Feed it through a resistor from a supply.", ["pin 8"])],
        "LM336D-2.5", "TI",
        "A precision 2.5 V shunt reference (zener-like, 0.2 ohm dynamic impedance) with a trim pin, 0 C to 70 C.",
        [["Reference voltage", "2.49 V typ (2.39 V to 2.59 V at IZ = 1 mA, 25 C, LM336)"], ["Operating current", "400 uA to 10 mA (datasheet features)"],
         ["Dynamic impedance", "0.2 ohm (datasheet description)"], ["Temperature", "0 C to 70 C (LM336)"], ["Package", "SOIC-8 (D)"]],
        ["Run it like a zener: a series resistor from the supply sets the current, between 400 uA and 10 mA. Without the resistor it burns out.",
         "SOIC-8 has only anode (4), adjust (5) and cathode (8); the other five pins are NC.",
         "The LM336 is 2.5 V only; the LM336-5.0 is a different part with a different datasheet.",
         "Tolerance is about +/-4% unless the adjust pin is trimmed (the B version is +/-2%)."],
        [S("TI LM236-2.5 / LM336-2.5 datasheet SLVS063E (PDF)", TI + "lm336-2.5.pdf",
           "D package top view (1-3 NC, 4 ANODE, 5 ADJ, 6-7 NC, 8 CATHODE), electrical characteristics (VZ 2.39 V-2.59 V), features: 400 uA to 10 mA")],
        "check_lm336", NS("LM336-2.5", "LM336-2.5: a 2.5 V shunt reference. Feed it through a resistor."),
        "A bandgap shunt reference that clamps its cathode at 2.5 V.")

    # ------------------------------------------------------------ LM385-1.2 (TO-92, LP)
    pins = [P(1, "ANODE", "ANODE", "anode", "Pin 1 of the LP package. Connect it to ground (the negative side of the reference).", ["pin 1"]),
            P(2, "CATHODE", "CATHODE", "cathode", "Pin 2 of the LP package. Feed it from the supply through a resistor; 1.235 V appears here, measured from the anode. TI: current must be sourced into the cathode.", ["pin 2"]),
            P(3, "NC", "NC", "nc", "No internal connection.", ["pin 3"])]
    ids = [p["id"] for p in pins]
    data = dict(name="LM385-1.2 1.235 V micropower reference (TO-92, LP)", category="power",
                summary="A two-terminal 1.235 V micropower band-gap reference that works from 15 uA to 20 mA.",
                interfaces=[], camera=[14, 26, 30],
                specs=[["Reference voltage", "1.235 V typ (1.21 V to 1.26 V at 25 C, LM385-1.2)"], ["Operating current", "15 uA to 20 mA (LM385-1.2)"],
                       ["Dynamic impedance", "1 ohm max at 25 C (LM385-1.2)"], ["Temperature", "0 C to 70 C (LM385)"], ["Package", "TO-92 (LP)"]],
                pins=pins,
                parts=[part("die", "Reference chip", "A micropower band-gap reference that holds 1.235 V across its two terminals.")],
                gotchas=["It is a two-terminal shunt reference: feed it with a resistor from a supply so the current stays between 15 uA and 20 mA.",
                         "The LP package has three leads but only two are connected; pin 3 is NC.",
                         "Other LM385 voltages (2.5 V, adjustable) have separate datasheets and pinouts.",
                         "Wire it like a zener: ANODE to ground, CATHODE to the resistor from the supply. TI's Pin Functions table words the two pins confusingly; the application section is clear that current must be sourced into the cathode."],
                model_notes=("Lead spacing and body follow the shared TO-92 model (KiCad TO-92_Inline lead pitch). Pin numbers and names follow TI's pin function table for the LP package. "
                             "The body is a nominal TO-92 shape (approximate)."),
                sources=[S("TI LM285-1.2 / LM385-1.2 datasheet SLVS075J (PDF)", TI + "lm385-1.2.pdf",
                           "LP package drawing and Pin Functions table (ANODE 1, CATHODE 2, NC 3), application text (current sourced into the cathode), electrical characteristics (VZ 1.235 V, 1.21 V to 1.26 V), features (15 uA to 20 mA)"),
                         kicad(TO92_FP, "lead spacing")],
                code=dict(title="Reference, not wired", fqbn="arduino:avr:uno", libraries=[]))
    build = f'''
    """LM385-1.2 reference, TO-92 (LP). Units: mm. Lead pitch from KiCad TO-92_Inline."""
    import kit, fam
    kit.start()
    fam.to92({ids!r}, 'LM385-1.2')
    kit.export()
    '''
    emit("lm385-1-2", build, data, "lm385_note", NS("LM385-1.2", "LM385-1.2: a 1.235 V two-terminal reference. Feed it through a resistor."))


if __name__ == "__main__":
    main()
