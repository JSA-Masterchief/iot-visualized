"""Batch: Adafruit bq25185 chargers (basic, 5V boost, 3.3V buck) and CH334F USB hub breakouts (4-port, 2-port)
(adafruit5 group, third run, round 15, batch 19).

Same method as batch_adafruit_6.py (whose helpers it imports): geometry from Adafruit's Eagle .brd files, pin labels from
the guides and the Eagle net names, pin texts from the adafruit.com product page and the learn.adafruit.com guide named in
each part's sources.

    python batch_adafruit_19.py <folder with <repo>/<file>.brd>
"""
from batch_adafruit_6 import add_board, srcs, part, GND, UNO
from batch_adafruit_18 import VBUS_SKETCH

NOTE_NETS = "Header pads are named from the guide and the Eagle net names where the silkscreen is drawn as shapes."

STAT_SKETCH = """
// Print the two bq25185 status pads. Both are tied to LEDs on the board: S1 to the red FAULT LED, S2 to the orange CHRG LED.
// Wiring: GND -> GND, S1 -> D2, S2 -> D3, CE -> D4 (left unconnected is also fine; pulling it high disables the chip).
// The pads are read with the Arduino's pullups on, so a low reading means the matching LED is lit.

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT_PULLUP);
  pinMode(3, INPUT_PULLUP);
  pinMode(4, OUTPUT);
  digitalWrite(4, LOW);       // /CE low: chip enabled
}

void loop() {
  Serial.print("FAULT (S1) lit: ");
  Serial.print(digitalRead(2) == LOW ? "yes" : "no");
  Serial.print("   CHRG (S2) lit: ");
  Serial.println(digitalRead(3) == LOW ? "yes" : "no");
  delay(1000);
}
"""

EN_SKETCH = """
// Switch the converter output on the bq25185 board on and off with its EN pad, once a second.
// Wiring: GND -> GND, EN -> D2. The board is powered from a battery or USB, not from the Arduino.
// Bringing EN low disables the converter output (guide).

const int PIN_EN = 2;

void setup() {
  pinMode(PIN_EN, OUTPUT);
}

void loop() {
  digitalWrite(PIN_EN, HIGH);   // output on
  delay(1000);
  digitalWrite(PIN_EN, LOW);    // output off
  delay(1000);
}
"""

CH_BAT_PINS = {"BAT": ("analog", "Battery connection: the same net as the JST PH battery connector, also usable to monitor the battery (guide).", {})}

LED_NOTE = "Status LEDs: CHG orange charge, FAULT red (guide)."

if __name__ == "__main__":
    # ============================================================= 1. bq25185 breakout
    add_board(
        "adafruit-bq25185-charger", "Adafruit-bq25185-Charger-Breakout-PCB", "Adafruit bq25185 Breakout.brd",
        {"JP7": ["TH", "VS", "IS", "S1", "S2", "/CE"]}, {"/CE": "CE"},
        "bq25185 USB / DC / Solar lithium ion/polymer charger (Adafruit)", "module",
        "A TI bq25185 single-cell lithium charger with USB Type C and a 5 to 18V DC or solar input, power path management, a load output, and a 6-pad control header for thermistor, voltage, current, status and enable.",
        ["power"],
        [["Charge rate", "0.5A default; 1A or 250mA by jumper (product page, guide)"],
         ["USB input", "Type C with 5.1k CC resistors: 5V and up to 1A (guide)"],
         ["DC / solar input", "5 ~ 18V (guide)"],
         ["Battery", "1-cell LiPoly or LiIon, 3.7V nominal / 4.2V max by default; LiFePO4 3.2V / 3.65V with a jumper change (guide)"],
         ["Load output", "regulated 4.5V max (guide)"],
         ["Safety timer", "unmodifiable 6 hour timeout; pulse CE high briefly to reset it (guide)"],
         ["Board", "32.0mm x 26.3mm x 7.2mm (product page)"]],
        ["There is an unmodifiable 6 hour safety timeout: if the board charges for 6 hours without interruption, charging stops (guide).",
         "TH, VS and IS each have a cuttable jumper: cut TH to use a 10K thermistor on the TH pad, cut VS to change the voltage jumper for LiFePO4, cut IS to change the charge rate with the back jumpers (guide).",
         "S1 is tied to the red FAULT LED and S2 to the orange CHRG LED (guide). Pull /CE high to disable the chip (guide).",
         "The board's JST PH connectors are the 2mm PH type used on Adafruit's LiPoly batteries (guide).",
         "The DC / solar input pads, the secondary battery and load monitoring pads (the second 6-pad header) are drawn but not listed as pins: the guide describes them without printing a label for each pad.",
         "The Eagle file used is the revision with the VSYSOK LED; the product page notes the PCB was revised in Dec 2025."],
        srcs("6091", "Adafruit bq25185 USB / DC / Solar Lithium Ion/Polymer charger",
             "charge rate options, DC/solar input, board dimensions",
             "adafruit-bq25185-usb-dc-solar-lithium-ion-polymer-charger", "pinouts", "Adafruit bq25185 charger: pinouts",
             "TH, VS, IS, S1, S2, /CE pads, DC input, battery and load outputs, jumpers",
             "Adafruit-bq25185-Charger-Breakout-PCB", "Adafruit bq25185 Breakout.brd",
             "board outline, holes, the control header (labels from the guide and Eagle nets) and the chip, LED and connector positions"),
        {"TH": ("analog", "Thermistor pad: after cutting the TH jumper, connect a 10K thermistor to adjust the charge rate (guide).", {}),
         "VS": ("analog", "Voltage setting pad: cut the VS jumper to change the cell voltage range (guide).", {}),
         "IS": ("analog", "Current setting pad: cut the IS jumper to change the charge rate with the back jumpers (guide).", {}),
         "S1": ("io", "Status 1 pad, tied to the red FAULT LED (guide).", {}),
         "S2": ("io", "Status 2 pad, tied to the orange CHRG LED (guide).", {}),
         "CE": ("sig_in", "Chip enable pad: pull it high to disable the chip (guide). Pulse high briefly to reset the safety timer.", {})},
        [part("chip", "bq25185 charger (Eagle file IC1)", "The TI bq25185 in a 10-pin WSON (Eagle file IC1)."),
         part("chg", "Charge LED, orange (Eagle file CHG)", "The orange CHRG LED (Eagle file CHG)."),
         part("fault", "Fault LED, red (Eagle file FAULT)", "The red FAULT LED (Eagle file FAULT)."),
         part("batt", "Battery connector JST PH (Eagle file VBAT)", "The JST PH battery connector (Eagle file VBAT).")],
        {"chip": "IC1", "chg": "CHG", "fault": "FAULT", "batt": "VBAT"},
        [dict(pin="S1", to=f"{UNO}:D2"), dict(pin="S2", to=f"{UNO}:D3"), dict(pin="CE", to=f"{UNO}:D4")],
        dict(title="Read the charger status pads", fqbn="arduino:avr:uno", libraries=[]),
        "bq25185_status", STAT_SKETCH,
        note=NOTE_NETS + " The Uno has no GND wire here because the board is powered from its own USB or battery: join the grounds yourself.")

    # ============================================================= 2. bq25185 + 5V boost
    add_board(
        "adafruit-bq25185-5v-boost", "Adafruit-bq25185-with-5V-Boost-PCB", "Adafruit bq25185 with 5V Boost Breakout.brd",
        {"JP3": ["VIN", "VU", "D-", "D+", "G", "BAT", "5V", "EN"]}, {"D-": "DM", "D+": "DP", "G": "GND", "5V": "V5"},
        "bq25185 USB / DC / Solar charger with 5V boost (Adafruit)", "module",
        "A bq25185 single-cell lithium charger from USB or DC / solar with a TPS61023 boost converter that makes 5V at up to 1A from the battery, on a board with a terminal block output and an 8-pad breakout.",
        ["power", "USB"],
        [["Boost output", "5V, 1 Amp max load, TPS61023 (product page, guide)"],
         ["Charge rate", "1A default; 500mA by cutting the back jumper (guide)"],
         ["DC / solar input", "5 to 18V on VIN (guide)"],
         ["USB input", "Type C with 5.1k CC resistors: 5V and up to 1A (guide)"],
         ["Battery", "1-cell LiPoly or LiIon, 3.7V nominal / 4.2V max (guide)"]],
        ["The boost converter cannot start big loads: it stalls above 200mA at power-up, so a high-current load that draws full current instantly (like a resistive dummy load) will not start (guide).",
         "There is an unmodifiable 6 hour safety timeout on the charge chip (guide).",
         "Bring EN low to disable the 5V output (guide).",
         "VU is the USB input after the connector and VIN is the separate DC or solar input (guide).",
         "The terminal block is drawn but not listed as pins: it carries the same 5V and ground as the 5V and G pads (guide)."],
        srcs("6106", "Adafruit bq25185 USB / DC / Solar Charger with 5V Boost Board",
             "bq25185 charger plus TPS61023 boost, 1 Amp output, USB data lines on the breakout",
             "adafruit-bq25185-usb-dc-solar-charger-with-5v-boost-board", "pinouts", "Adafruit bq25185 with 5V Boost: pinouts",
             "VIN, VU, G, BAT, 5V, EN, D+, D-, charge rate jumper, LEDs",
             "Adafruit-bq25185-with-5V-Boost-PCB", "Adafruit bq25185 with 5V Boost Breakout.brd",
             "board outline, holes, the 8-pin breakout (labels from the guide and Eagle nets), terminal block and chip positions"),
        {"VIN": ("power", "DC or solar input to the bq25185: connect a 5 to 18V supply (guide).", dict(accepts=[5.0, 18.0])),
         "VU": ("power", "Power input from the USB connector side, 5V (guide).", dict(accepts=[5.0, 5.0])),
         "DM": ("io", "USB data minus, brought out from the Type C connector (guide).", {}),
         "DP": ("io", "USB data plus, brought out from the Type C connector (guide).", {}),
         "GND": GND,
         "BAT": CH_BAT_PINS["BAT"],
         "V5": ("power", "Regulated 5V output from the boost converter, 1 Amp max load (guide).", dict(volts=5.0)),
         "EN": ("sig_in", "Enable pad for the 5V boost output: bring it low to disable the output (guide).", {})},
        [part("chip", "bq25185 charger (Eagle file IC2)", "The TI bq25185 in a 10-pin WSON (Eagle file IC2)."),
         part("inductor", "Boost inductor 1uH (Eagle file L1)", "The 1uH boost inductor (Eagle file L1)."),
         part("chg", "Charge LED, orange (Eagle file CHG)", "The orange charge LED labeled C (Eagle file CHG)."),
         part("fault", "Fault LED, red (Eagle file FAULT)", "The red fault LED labeled F (Eagle file FAULT).")],
        {"chip": "IC2", "inductor": "L1", "chg": "CHG", "fault": "FAULT"},
        [dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="EN", to=f"{UNO}:D2")],
        dict(title="Switch the 5V output with EN", fqbn="arduino:avr:uno", libraries=[]),
        "bq25185_boost_enable", EN_SKETCH,
        note=NOTE_NETS)

    # ============================================================= 3. bq25185 + 3.3V buck
    add_board(
        "adafruit-bq25185-3v3-buck", "Adafruit-bq25185-with-3.3V-Buck-PCB", "Adafruit bq25185 with 3.3V Output.brd",
        {"JP3": ["VIN", "VU", "D-", "D+", "G", "BAT", "3V", "EN"], "JP2": ["4.5V", "-", "3V"]},
        {"D-": "DM", "D+": "DP", "G": "GND", "4.5V": "V45", "-": "GND_B", "3V": "V33", "3V_2": "V33_2"},
        "bq25185 USB / DC / Solar charger with 3.3V buck (Adafruit)", "module",
        "A bq25185 single-cell lithium charger from USB or DC / solar with a TLV62569 buck converter that makes a clean 3.3V at up to 1A, plus the 4.5V-max load output on a terminal block.",
        ["power", "USB"],
        [["3.3V output", "up to 1 A, dips to 3.0V when the battery is near-empty (product page)"],
         ["Load output", "3.0V (battery near-dead) to 4.5V (USB/DC/solar powering the board), about 1 Amp max (product page)"],
         ["Charge rate", "1A default; 500mA by cutting the back jumper (guide)"],
         ["DC / solar input", "5 ~ 18V on VIN (guide)"],
         ["Board", "30.2mm x 19.0mm x 10.0mm (product page)"]],
        ["There is an unmodifiable 6 hour safety timeout on the charge chip (product page, guide).",
         "Bring EN low to disable the 3.3V output (guide).",
         "VU is the USB input and VIN the separate DC or solar input; on this board the /CE pin is tied to ground (guide).",
         "The 4.5V terminal is the bq25185's load output, never above 4.5V whatever the input; the 3V terminal is the buck converter output (guide).",
         "The product page calls the buck chip a TPS62569 while the Eagle file part is a TLV62569 (product page, Eagle file)."],
        srcs("6092", "Adafruit bq25185 USB / DC / Solar Charger with 3.3V Buck Board",
             "bq25185 charger plus buck converter, 1 A output, load output range, board dimensions",
             "adafruit-bq25185-usb-dc-solar-charger-with-3-3v-buck-board", "pinouts", "Adafruit bq25185 with 3.3V Buck: pinouts",
             "VIN, VU, G, BAT, 3V, EN, D+, D-, 4.5V and 3V terminals",
             "Adafruit-bq25185-with-3.3V-Buck-PCB", "Adafruit bq25185 with 3.3V Output.brd",
             "board outline, holes, the 8-pin breakout and 3-pin terminal (labels from the guide and Eagle nets) and the chip positions"),
        {"VIN": ("power", "DC or solar input to the bq25185: connect a 5 to 18V supply (guide).", dict(accepts=[5.0, 18.0])),
         "VU": ("power", "Power input from the USB connector side, 5V (guide).", dict(accepts=[5.0, 5.0])),
         "DM": ("io", "USB data minus, brought out from the Type C connector (guide).", {}),
         "DP": ("io", "USB data plus, brought out from the Type C connector (guide).", {}),
         "GND": GND,
         "BAT": CH_BAT_PINS["BAT"],
         "V33": ("power", "Regulated 3.3V output of the buck converter, 1 A max (guide).", dict(volts=3.3)),
         "EN": ("sig_in", "Enable pad for the 3.3V buck output: bring it low to disable the output (guide).", {}),
         "V45": ("power", "Load output of the bq25185 on the terminal block: 4.5V max (guide).", dict(volts=4.5)),
         "GND_B": ("gnd", "Ground on the terminal block (guide).", {}),
         "V33_2": ("power", "3.3V output on the terminal block, the same net as the 3V pad (guide).", dict(volts=3.3))},
        [part("chip", "bq25185 charger (Eagle file IC2)", "The TI bq25185 in a 10-pin WSON (Eagle file IC2)."),
         part("buck", "Buck converter (Eagle file IC1)", "The TLV62569 buck converter that makes 3.3V (Eagle file IC1)."),
         part("inductor", "Buck inductor (Eagle file L1)", "The 2.2uH buck inductor (Eagle file L1)."),
         part("chg", "Charge LED, orange (Eagle file CHG)", "The orange charge LED (Eagle file CHG)."),
         part("fault", "Fault LED, red (Eagle file FAULT)", "The red fault LED (Eagle file FAULT).")],
        {"chip": "IC2", "buck": "IC1", "inductor": "L1", "chg": "CHG", "fault": "FAULT"},
        [dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="EN", to=f"{UNO}:D2")],
        dict(title="Switch the 3.3V output with EN", fqbn="arduino:avr:uno", libraries=[]),
        "bq25185_buck_enable", EN_SKETCH,
        note=NOTE_NETS)


def hub(cid, brd, ports, prod_id, prod_title, summary, dims, name_extra):
    labels = {"JP5": ["H5V", "HDP", "HDM", "HGND"]}
    rename = {}
    spec = {"H5V": ("power", "USB host 5V power input on the USBHOST pads at the bottom edge (guide).", dict(accepts=[5.0, 5.0])),
            "HDP": ("io", "USB host data plus on the USBHOST pads (guide).", {}),
            "HDM": ("io", "USB host data minus on the USBHOST pads (guide).", {}),
            "HGND": GND}
    jp = {1: "JP2", 2: "JP1", 3: "JP3", 4: "JP4"}
    for n in range(1, ports + 1):
        labels[jp[n]] = [f"P{n}_5V", f"P{n}_DP", f"P{n}_DM", f"P{n}_GND"]
        spec[f"P{n}_5V"] = ("power", f"Downstream port {n} 5V power output (guide).", dict(volts=5.0))
        spec[f"P{n}_DP"] = ("io", f"Downstream port {n} USB data plus (guide).", {})
        spec[f"P{n}_DM"] = ("io", f"Downstream port {n} USB data minus (guide).", {})
        spec[f"P{n}_GND"] = ("gnd", f"Downstream port {n} ground (guide).", {})
    add_board(
        cid, "Adafruit-CH334F-Breakout-PCB", brd, labels, rename,
        f"CH334F mini {ports}-port USB hub breakout (Adafruit)", "module", summary, ["USB"],
        [["Hub chip", "WCH CH334F: USB 2.0 hub with independent transaction translator (MTT) per port (product page)"],
         ["Upstream", "USB C port or the USBHOST pads on the bottom edge (guide)"],
         ["Downstream", f"{ports} ports of 4 pads each: 5V, D+, D-, GND (guide)"],
         ["Board", dims + " (product page)"]],
        [f"The board has no downstream USB sockets: solder to the pads or use Adafruit's simple USB breakout cables (product page).{name_extra}",
         "Each port, plus the upstream port, has a green status LED; cut the LEDs jumper on the back to turn them off (guide).",
         "The USBHOST pads can replace the USB C port as the host connection: do not use both at once (guide).",
         "The Eagle file ties each port's 5V to the upstream VBUS through a 5V/2A PTC fuse (Eagle file).",
         "The guide page covers both the 2-port and the 4-port boards: the pinouts are the same."],
        [__import__("batch_adafruit_6").S(f"Adafruit product {prod_id}: {prod_title}", __import__("batch_adafruit_6").PRODUCT + prod_id,
                                           "CH334 specifications, downstream ports, board dimensions"),
         __import__("batch_adafruit_6").S("Adafruit learn guide, Adafruit CH334F Mini USB Hub Breakout: pinouts",
                                           "https://learn.adafruit.com/adafruit-ch334f-mini-4-port-usb-hub-breakout/pinouts",
                                           "USBHOST pads and downstream port pins 5V, D+, D-, GND"),
         __import__("batch_adafruit_6").S(f"Adafruit Eagle file (Adafruit-CH334F-Breakout-PCB, {brd})",
                                           "https://github.com/adafruit/Adafruit-CH334F-Breakout-PCB",
                                           "board outline, holes, the port headers (net names) and the hub chip position")],
        spec,
        [part("chip", "CH334F hub (Eagle file X2)", "The WCH CH334F in a 24-pin 4mm QFN (Eagle file X2)."),
         part("usb", "USB Type C upstream connector (Eagle file X1)", "The USB Type C receptacle for the upstream host (Eagle file X1)."),
         part("xtal", "12MHz crystal (Eagle file Y1)", "The 12MHz crystal (Eagle file Y1).")],
        {"chip": "X2", "usb": "X1", "xtal": "Y1"},
        [dict(pin="P1_5V", to=f"{UNO}:A0"), dict(pin="P1_GND", to=f"{UNO}:GND_1")],
        dict(title="Read port 1's 5V", fqbn="arduino:avr:uno", libraries=[]),
        "hub_port_5v", VBUS_SKETCH.replace("VBUS", "port 1 5V").replace("breakout's port 1 5V pad. Plug the connector into a USB power source first",
                                                                        "hub's port 1 5V pad. Power the hub from a USB host first"),
        note="Header pad labels are the guide's names with a port prefix; the pad order follows the Eagle nets. The hub's own USB host must power the board.")


if __name__ == "__main__":
    hub("adafruit-ch334f-4port-hub", "Adafruit CH334F Mini 4-Port USB Hub Breakout.brd", 4, "5997", "Adafruit CH334F Mini 4-Port USB Hub Breakout",
        "A WCH CH334F USB 2.0 hub breaking one USB port out to four 4-pad downstream ports, with a USB C or pad header for the host.",
        "31.6mm x 20.4mm x 4.8mm", "")
    hub("adafruit-ch334f-2port-hub", "Adafruit CH334F Mini 2-Port USB Hub Breakout.brd", 2, "5999", "Adafruit CH334F Mini 2-Port USB Hub Breakout",
        "A WCH CH334F USB 2.0 hub breaking one USB port out to two 4-pad downstream ports, with a USB C or pad header for the host.",
        "24.0mm x 20.1mm x 5.0mm", " Only 2 of the chip's 4 ports are used on this board (product page).")
