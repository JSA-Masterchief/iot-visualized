"""Batch analog_2: TL081 (DIP-8), MCP3002 (DIP-8, SPI ADC), TDA2030 and LM1875 (5-lead power amplifiers).
Pin numbers and ratings come from the datasheet pin tables, package drawings and features lists
(text extracted with PyMuPDF; drawings rendered and read). Package geometry: KiCad footprints via fam.dip / fam.to220."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts

TI = "https://www.ti.com/lit/ds/symlink/"
ST = "https://www.st.com/resource/en/datasheet/"
MCHP = "https://ww1.microchip.com/downloads/en/DeviceDoc/"
FQBN = "arduino:avr:uno"
DIP = {8: "Package_DIP.pretty/DIP-8_W7.62mm.kicad_mod"}
TO220_5 = kicad("Package_TO_SOT_THT.pretty/TO-220-5_Vertical.kicad_mod", "5-lead spacing (1.7 mm pitch), body outline")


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
# TL081 single FET-input op amp (DIP-8)
# =====================================================================================
dip("tl081", "TL081 single FET-input op amp",
    "One FET-input op amp with very low input bias current. The industry-standard 081 for buffers, active filters and sensor front ends.",
    [pin("NC1", "NC", "nc", "Do not connect (datasheet table 4-1).", ["pin 1"]),
     pin("INN", "IN-", "sig_in", "Inverting input.", ["pin 2"]),
     pin("INP", "IN+", "sig_in", "Non-inverting input.", ["pin 3"]),
     pin("VNEG", "VCC-", "power", "Negative supply, -2.25 V to -20 V for split supplies (datasheet features). For a single supply, use the 4.5 V to 40 V range from the features list; the split-supply limits are listed above.", ["pin 4", "-2.25 to -20 V"], accepts=[-20.0, -2.25]),
     pin("NC2", "NC", "nc", "Do not connect (datasheet table 4-1).", ["pin 5"]),
     pin("OUT", "OUT", "sig_out", "Output. It swings close to the supply rails (datasheet).", ["pin 6"], drives_v="vcc"),
     pin("VPOS", "VCC+", "power", "Positive supply, +2.25 V to +20 V for split supplies, or 4.5 V to 40 V total (datasheet features).", ["pin 7", "+2.25 to +20 V"], accepts=[2.25, 20.0]),
     pin("NC3", "NC", "nc", "Do not connect (datasheet table 4-1).", ["pin 8"])],
    "TL081", "TI", "Single FET-input op amp with wide supply range and low noise (datasheet features).",
    [["Supply", "+/-2.25 V to +/-20 V, or 4.5 V to 40 V single (datasheet features)"],
     ["Noise", "37 nV/rtHz typical at 1 kHz (datasheet features)"], ["Package", "DIP-8 (P package, table 4-1)"]],
    ["The three NC pins are not connected inside the chip. Leave them open.",
     "Keep the supply within the range in the features list: the common-mode input range includes VCC+ (datasheet features), so do not drive the inputs above the supply.",
     "Unused amplifier: this is a single part; there is no spare amplifier."],
    [S("TI TL08xx FET-input op amp datasheet (PDF)", TI + "tl081.pdf",
       "pin table 4-1 (P package, DIP-8: NC 1, IN- 2, IN+ 3, VCC- 4, NC 5, OUT 6, VCC+ 7, NC 8), supply and noise specs")],
    "Op amp, not wired", "tl081_note", """
// TL081 single op amp: this model is not wired to the Uno (it needs a split or wide supply).
// This sketch only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TL081: needs a split supply (+/-2.25 V to +/-20 V). Read the datasheet before wiring it.");
}

void loop() {
  delay(1000);
}
""", interfaces=("Analog",), sub="Single FET-input op amp (TL081)")

# =====================================================================================
# MCP3002 2.7 V dual-channel 10-bit ADC with SPI (DIP-8)
# =====================================================================================
MCP_SKETCH = r"""
// MCP3002 on the Uno hardware SPI bus. Reads channel 0 in single-ended mode.
// Control byte 0xD0 = start bit 1, SGL/DIFF 1 (single-ended), ODD/SIGN 0 (CH0), MSBF 1 (MSB first).
// The 10-bit result follows a null bit: it is bits 2..0 of the first reply byte, then bits 7..1 of the second.
#include <SPI.h>

const int CS_PIN = 10;

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

int readCH0() {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  uint8_t b1 = SPI.transfer(0xD0);  // start, SGL, ODD=0 (CH0), MSBF
  uint8_t b2 = SPI.transfer(0x00);  // clocks out the rest of the result
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  return ((b1 & 0x07) << 7) | (b2 >> 1);   // 10-bit result, 0..1023
}

void loop() {
  int raw = readCH0();
  Serial.print("CH0 = ");
  Serial.println(raw);
  delay(500);
}
"""
dip("mcp3002", "MCP3002 10-bit ADC (SPI)",
    "Two-channel 10-bit successive-approximation ADC with an SPI interface, running from 2.7 V to 5.5 V. It reads sensors that the Uno cannot read with its own 10-bit analog pins.",
    [pin("CS", "CS/SHDN", "input", "Chip select, active low. Drive it low to start a conversion; a high level ends it (datasheet section 5.1).", ["pin 1"]),
     pin("CH0", "CH0", "analog", "Analog input channel 0. Single-ended or pseudo-differential, set by the control bits (datasheet table 5-1).", ["pin 2"]),
     pin("CH1", "CH1", "analog", "Analog input channel 1.", ["pin 3"]),
     pin("VSS", "VSS", "gnd", "Ground.", ["pin 4"]),
     pin("DIN", "DIN", "sig_in", "SPI data in. The control bits are clocked in here, MSB first (datasheet section 5.1).", ["pin 5"]),
     pin("DOUT", "DOUT", "sig_out", "SPI data out. It sends a null bit and then the 10-bit result.", ["pin 6"], drives_v="vcc"),
     pin("CLK", "CLK", "sig_in", "SPI clock input. Mode 0,0 and 1,1 are both supported (datasheet features).", ["pin 7"]),
     pin("VDD", "VDD/VREF", "power", "Supply and voltage reference. VDD also sets the full-scale input range, so the supply is the reference here.", ["pin 8", "2.7-5.5 V"], accepts=[2.7, 5.5])],
    "MCP3002", "Microchip", "Dual-channel 10-bit SAR ADC with SPI. Supply 2.7 V to 5.5 V; 200 ksps at 5 V.",
    [["Supply", "2.7 V to 5.5 V (datasheet features)"], ["Resolution", "10 bit"], ["Sampling rate", "200 ksps at VDD = 5 V; 75 ksps at 2.7 V (datasheet features)"],
     ["Interface", "SPI modes 0,0 and 1,1"], ["Package", "PDIP-8"]],
    ["VDD is also the voltage reference (pin 8 is VDD/VREF). The reading is a ratio of the input to the supply: a noisy supply means a noisy reading.",
     "CH0 and CH1 are single-ended to ground in this model. Keep each input between VSS and VDD.",
     "Clock out the 16 bits in one CS-low frame: the null bit and the result come out after the control bits (datasheet section 5.1)."],
    [S("Microchip MCP3002 datasheet DS21294E (PDF)", MCHP + "21294E.pdf",
       "pin table (package drawing: CS/SHDN 1, CH0 2, CH1 3, VSS 4, DIN 5, DOUT 6, CLK 7, VDD/VREF 8), supply range, control bits table 5-1, null bit and result timing"),
     ],
    "Read CH0 over SPI", "mcp3002_read", MCP_SKETCH, interfaces=("SPI", "Analog"), sub="10-bit SPI ADC (MCP3002)",
    wiring=[{"pin": "VDD", "to": "arduino-uno-r3:5V"},
            {"pin": "VSS", "to": "arduino-uno-r3:GND_1"},
            {"pin": "CS", "to": "arduino-uno-r3:D10"},
            {"pin": "DIN", "to": "arduino-uno-r3:D11"},
            {"pin": "DOUT", "to": "arduino-uno-r3:D12"},
            {"pin": "CLK", "to": "arduino-uno-r3:D13"}])

# =====================================================================================
# TDA2030 audio power amplifier (Multiwatt5 drawing, modelled as TO-220-5)
# =====================================================================================
to220_5("tda2030", "TDA2030 audio power amplifier",
    "A split-supply audio power amplifier in a 5-lead Multiwatt package. External parts are needed to make a complete speaker amplifier. ST marks it obsolete.",
    [pin("INP", "Non-inverting input", "sig_in", "Non-inverting input (pin 1 in the datasheet drawing).", ["pin 1"]),
     pin("INN", "Inverting input", "sig_in", "Inverting input (pin 2).", ["pin 2"]),
     pin("VNEG", "-Vs", "power", "Negative supply, -6 V to -18 V (datasheet electrical table). The tab is connected to this pin.", ["pin 3", "-6 to -18 V"], accepts=[-18.0, -6.0]),
     pin("OUT", "Output", "sig_out", "Amplifier output (pin 4). Drives the speaker through the output coupling network.", ["pin 4"]),
     pin("VPOS", "+Vs", "power", "Positive supply, +6 V to +18 V (datasheet electrical table).", ["pin 5", "+6 to +18 V"], accepts=[6.0, 18.0])],
    "TDA2030", "STMicroelectronics",
    [["Supply", "+/-6 V to +/-18 V (datasheet electrical characteristics, Vs)"], ["Absolute max", "+/-18 V (36 V total), datasheet table 2"],
     ["Package", "Multiwatt5 (pin order from datasheet figure 2)"]],
    ["Obsolete product: the datasheet carries an 'Obsolete Product(s)' notice. Check ST's status before using it in a new design.",
     "The tab is connected to pin 3 (-Vs), not to ground. Insulate the heatsink from ground or use a mica washer.",
     "This is a split-supply amplifier. The Uno cannot drive its supply pins, so the model has no wiring."],
    [S("ST TDA2030 datasheet, Doc ID 1458 Rev 3 (PDF)", ST + "tda2030.pdf",
       "pin connections (figure 2, top view: 1 non-inverting input, 2 inverting, 3 -Vs with tab, 4 output, 5 +Vs), supply range, absolute maximum ratings")],
    "Audio amp, not wired", "tda2030_note", """
// TDA2030 audio power amplifier: this model is not wired to the Uno (it needs a split supply).
// This sketch only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TDA2030: needs a split supply (+/-6 V to +/-18 V). Read the datasheet before wiring it.");
}

void loop() {
  delay(1000);
}
""", tab_text="Connected to pin 3 (-Vs). Mounts on a heatsink, which must be insulated from ground.",
    die_text="Audio power amplifier chip in a Multiwatt5 package (ST datasheet).",
    note="Lead order is the drawing's pin 1 to pin 5, with the tab at pin 3.")

# =====================================================================================
# LM1875 20 W audio power amplifier (TO-220-5)
# =====================================================================================
to220_5("lm1875", "LM1875 20 W audio power amplifier",
    "A 20 W audio power amplifier in a TO-220-5 package, with protection for shorts and overheating. Needs a heatsink for large output.",
    [pin("INP", "+IN", "sig_in", "Non-inverting input (pin 1 in the TI front-view drawing).", ["pin 1"]),
     pin("INN", "-IN", "sig_in", "Inverting input (pin 2).", ["pin 2"]),
     pin("VEE", "-VEE", "power", "Negative supply (pin 3). Wide-range supply: total VCC to VEE from 16 V to 60 V (datasheet features).", ["pin 3", "-8 to -30 V"], accepts=[-30.0, -8.0]),
     pin("OUT", "OUTPUT", "sig_out", "Amplifier output (pin 4). Drives the speaker.", ["pin 4"]),
     pin("VCC", "VCC", "power", "Positive supply (pin 5). Total supply 16 V to 60 V (datasheet features).", ["pin 5", "+8 to +30 V"], accepts=[8.0, 30.0])],
    "LM1875", "TI",
    [["Output", "20 W into 4 or 8 ohm, +/-25 V supplies (datasheet description)"], ["Supply", "16 V to 60 V total (datasheet features)"],
     ["Package", "TO-220-5 (front view, pins 1 to 5)"]],
    ["The package needs a heatsink for any real output. The datasheet gives a 54 C/W junction-to-ambient figure for a TO-220 package without a heatsink; it will overheat and shut down without one.",
     "The -VEE pin (3) is the negative supply. Leave the split supply within the total range above.",
     "Keep the speaker load at 4 or 8 ohm as the datasheet describes; a lower load draws more current from the supply and heats the package."],
    [S("TI LM1875 20 W audio power amplifier datasheet SNAS524A (PDF)", TI + "lm1875.pdf",
       "connection diagram (front view: 1 +IN, 2 -IN, 3 -VEE, 4 OUTPUT, 5 VCC), supply range 16 V to 60 V, 20 W output, 54 C/W TO-220 thermal figure")],
    "Audio amp, not wired", "lm1875_note", """
// LM1875 20 W audio amplifier: this model is not wired to the Uno (it needs a split supply and a heatsink).
// This sketch only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LM1875: needs a split supply (16 V to 60 V total) and a heatsink. Read the datasheet first.");
}

void loop() {
  delay(1000);
}
""", tab_text="The metal tab is the mounting surface. Check the package drawing and the datasheet for its connection before mounting it on a heatsink.",
    die_text="20 W audio power amplifier chip, TO-220 package (TI datasheet).",
    note="Tab connection is not stated in the text layer used here; the model shows the tab as a mounting surface only.")
