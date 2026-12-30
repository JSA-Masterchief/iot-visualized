"""Batch analog_3: LM4871 1.5 W bridged audio power amplifier (DIP-8).
Pins from the TI LM4871 datasheet (SNAS002F) connection diagram, PDIP view (rendered and read).
Supply range from the datasheet key specifications. Package geometry: KiCad DIP-8 footprint."""
from common import S, pin, part, kicad, emit, dip_build, dip_parts

TI = "https://www.ti.com/lit/ds/symlink/"
FQBN = "arduino:avr:uno"
DIP8 = "Package_DIP.pretty/DIP-8_W7.62mm.kicad_mod"

pins = [
    pin("SHUTDOWN", "SHUTDOWN", "ctl", "Shutdown control. The datasheet sets the active level; leave it at the level the datasheet's shutdown table gives for normal operation.", ["pin 1"]),
    pin("BYPASS", "BYPASS", "analog", "Bypass capacitor pin. A capacitor here sets the reference for the output (datasheet application section).", ["pin 2"]),
    pin("INP", "+IN", "sig_in", "Non-inverting audio input.", ["pin 3"]),
    pin("INN", "-IN", "sig_in", "Inverting audio input. The gain is set by the external resistors (datasheet).", ["pin 4"]),
    pin("VO1", "Vo1", "sig_out", "Output 1 of the bridged output. The speaker goes between Vo1 and Vo2 (bridge-tied load).", ["pin 5"]),
    pin("VDD", "VDD", "power", "Supply, 2.0 V to 5.5 V (datasheet key specifications).", ["pin 6", "2.0-5.5 V"], accepts=[2.0, 5.5]),
    pin("GND", "GND", "gnd", "Ground.", ["pin 7"]),
    pin("VO2", "Vo2", "sig_out", "Output 2 of the bridged output.", ["pin 8"]),
]

data = dict(
    name="LM4871 1.5 W audio power amplifier", category="ic",
    summary="A small audio power amplifier in a DIP-8. It runs from a single 2.0 V to 5.5 V supply, so it works from a 5 V Uno, and drives an 8 ohm speaker with about 1.5 W.",
    interfaces=["Analog"], camera=[14, 26, 30],
    specs=[["Supply", "2.0 V to 5.5 V (datasheet key specifications)"],
           ["Output", "1.5 W into 8 ohm at 10% THD+N, 1 kHz (datasheet key specifications)"],
           ["Shutdown current", "0.6 uA typical (datasheet key specifications)"],
           ["Package", "DIP-8 (PDIP)"]],
    pins=pins,
    parts=dip_parts("Bridged audio power amplifier chip, 1.5 W into 8 ohm, with shutdown and bypass pins (TI datasheet)."),
    gotchas=["The output is bridged: the speaker connects between Vo1 and Vo2, not from an output to ground. Wiring it to ground ruins the output.",
             "The 1.5 W figure is for 8 ohm at 10% THD+N (datasheet key specifications). Lower speaker impedance or higher supply draws more current and heats the chip.",
             "Keep the shutdown pin at the level the datasheet gives. Do not leave it floating."],
    model_notes=("Pin pitch (2.54 mm) and row spacing (7.62 mm) follow KiCad's DIP-8 footprint. The body outline and marking text are "
                 "derived from that footprint; the lead shape is approximate. Pin names and numbers follow the TI LM4871 connection "
                 "diagram (PDIP top view, rendered and read)."),
    sources=[S("TI LM4871 datasheet SNAS002F (PDF)", TI + "lm4871.pdf",
               "PDIP connection diagram (1 SHUTDOWN, 2 BYPASS, 3 +IN, 4 -IN, 5 Vo1, 6 VDD, 7 GND, 8 Vo2), supply range 2.0 V to 5.5 V, 1.5 W into 8 ohm, shutdown current"),
             kicad(DIP8, "pin pitch, row spacing, package outline")],
    code=dict(title="Audio amp, not wired", fqbn=FQBN, libraries=[]),
)
sketch = r"""
// LM4871 1.5 W audio amplifier: this model is not wired to the Uno.
// The audio input and the speaker need a signal source and a bridged speaker load.
// Read the datasheet's shutdown and bypass sections before wiring it.
void setup() {
  Serial.begin(9600);
  Serial.println("LM4871: bridged output, 2.0 V to 5.5 V supply. Wire the speaker between Vo1 and Vo2.");
}

void loop() {
  delay(1000);
}
"""
emit("lm4871",
     dip_build("LM4871 1.5 W audio power amplifier, DIP-8.", [p["id"] for p in pins], "LM4871", "Audio power amp (LM4871)"),
     data, "lm4871_note", sketch)
