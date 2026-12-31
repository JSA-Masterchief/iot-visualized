"""Batch: Adafruit analog accelerometers (ADXL335, ADXL326, ADXL377) and USB connector breakouts (Type C plug, sunken Type C,
reversible Type A plug, switchable A to C) (adafruit5 group, third run, round 15, batch 18).

Same method as batch_adafruit_6.py (whose helpers it imports): geometry from Adafruit's Eagle .brd files, pin labels from the
silkscreen text and Eagle net names, pin texts from the adafruit.com product page named in each part's sources.

    python batch_adafruit_18.py <folder with <repo>/<file>.brd>
"""
from batch_adafruit_6 import (add_board, part, GND, UNO, S, PRODUCT, GH)

ACC_SKETCH = """
// Read the three analog outputs of the accelerometer board and print them as volts.
// Wiring: Vin -> 5V, GND -> GND, Xout -> A0, Yout -> A1, Zout -> A2. The outputs are ratiometric to the board's 3.3V
// (0g is at half of it, 1.65V), so the Arduino's 5V reading is scaled by 5.0 / 1023.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float x = analogRead(A0) * 5.0 / 1023.0;
  float y = analogRead(A1) * 5.0 / 1023.0;
  float z = analogRead(A2) * 5.0 / 1023.0;
  Serial.print("X ");
  Serial.print(x, 3);
  Serial.print(" V   Y ");
  Serial.print(y, 3);
  Serial.print(" V   Z ");
  Serial.print(z, 3);
  Serial.println(" V");
  delay(200);
}
"""

VBUS_SKETCH = """
// Print the voltage on the breakout's VBUS pad. Plug the connector into a USB power source first.
// Wiring: VBUS -> A0, GND -> GND. VBUS is 5V from the USB port, which an Arduino analog pin can read directly.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("VBUS: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
"""


def acc(cid, brd, labels, rename, name, summary, specs, gotchas, prod_id, prod_title, prod_used, ics, ic_text, regtext, mount):
    add_board(
        cid, "Adafruit-Analog-Accelerometers-PCBs", brd,
        {"JP2": labels}, rename, name, "sensor", summary, ["analog"], specs, gotchas,
        [S(f"Adafruit product {prod_id}: {prod_title}", PRODUCT + prod_id, prod_used),
         S(f"Adafruit Eagle file (Adafruit-Analog-Accelerometers-PCBs, {brd})", GH + "Adafruit-Analog-Accelerometers-PCBs",
           "board outline, holes, the 7-pin header (labels are the board's silkscreen text) and the chip and regulator positions")],
        {"VIN": ("power", "Power in, up to 5V: the on-board regulator makes the 3.3V the chip needs (product page).", dict(accepts=[3.0, 5.0])),
         "V3O": ("power", "3.3V output of the on-board regulator (product page). Do not feed power into it.", dict(volts=3.3)),
         "GND": GND,
         "ZOUT": ("analog", "Z axis analog output, ratiometric to the 3.3V (product page).", {}),
         "YOUT": ("analog", "Y axis analog output, ratiometric to the 3.3V (product page).", {}),
         "XOUT": ("analog", "X axis analog output, ratiometric to the 3.3V (product page).", {}),
         "ST": ("sig_in", "Self test input of the accelerometer chip (silkscreen: Test) (Eagle net ST).", {})},
        [part("chip", ic_text, f"The accelerometer chip (Eagle file {ics[0]})."),
         part("regulator", regtext, f"The 3.3V regulator (Eagle file {ics[1]}).")],
        {"chip": ics[0], "regulator": ics[1]},
        [dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="XOUT", to=f"{UNO}:A0"),
         dict(pin="YOUT", to=f"{UNO}:A1"), dict(pin="ZOUT", to=f"{UNO}:A2")],
        dict(title="Print the three axis voltages", fqbn="arduino:avr:uno", libraries=[]),
        "analog_accel_read", ACC_SKETCH,
        note="Header pad labels are the silkscreen text in the Eagle file. " + mount)


if __name__ == "__main__":
    # ============================================================= 1. ADXL335
    acc("adafruit-adxl335", "Adafruit ADXL335.brd", ["Vin", "3Vo", "GND", "Zout", "Yout", "Xout", "Test"], {"3Vo": "V3O", "Vin": "VIN", "Zout": "ZOUT", "Yout": "YOUT", "Xout": "XOUT", "Test": "ST"},
        "ADXL335 5V ready triple-axis accelerometer, +-3g analog (Adafruit)",
        "An Analog Devices ADXL335 3-axis analog accelerometer with an on-board 3.3V regulator, so it works with 5V logic, and three analog outputs on a 19mm square board.",
        [["Range", "+-3g, 3 analog outputs (product title and page)"],
         ["Output", "ratiometric to 3.3V: 0g at half of it (1.65V), -3g at 0V and 3g at 3.3V (product page)"],
         ["Bandwidth", "XYZ filter capacitors 0.1uF give a 50 Hz bandwidth (product page)"],
         ["Board", "19mm x 19mm x 3.14mm without header (product page)"]],
        ["The VCC takes up to 5V in and the regulator makes 3.3V for the chip, with an output pin for the 3.3V (product page).",
         "Because the outputs are ratiometric to the 3.3V, use 3.3V as the ADC reference or scale the readings accordingly (product page).",
         "Newer boards have the Adafruit Pinguin silkscreen; older ones have vector fonts: both are identical otherwise (product page).",
         "The board has two 2mm mounting holes (product page)."],
        "163", "ADXL335 - 5V ready triple-axis accelerometer (+-3g analog out)",
        "ratiometric output, 50 Hz filter, regulator, board dimensions", ["IC1", "IC2"], "ADXL335 accelerometer (Eagle file IC1)", "3.3V regulator (Eagle file IC2)", "")

    # ============================================================= 2. ADXL326
    acc("adafruit-adxl326", "Adafruit ADXL326.brd", ["Vin", "3Vo", "GND", "Zout", "Yout", "Xout", "Test"], {"3Vo": "V3O", "Vin": "VIN", "Zout": "ZOUT", "Yout": "YOUT", "Xout": "XOUT", "Test": "ST"},
        "ADXL326 5V ready triple-axis accelerometer, +-16g analog (Adafruit)",
        "An Analog Devices ADXL326 3-axis analog accelerometer with an on-board 3.3V regulator, so it works with 5V logic, and three analog outputs on a 19mm square board.",
        [["Range", "+-16g, 3 analog outputs (product title and page)"],
         ["Output", "ratiometric to 3.3V: 0g at half of it (1.65V), -16g at 0V and 16g at 3.3V (product page)"],
         ["Bandwidth", "XYZ filter capacitors 0.1uF give a 50 Hz bandwidth (product page)"],
         ["Board", "19mm x 19mm x 3.14mm without header (product page)"]],
        ["The VCC takes up to 5V in and the regulator makes 3.3V for the chip, with an output pin for the 3.3V (product page).",
         "Because the outputs are ratiometric to the 3.3V, use 3.3V as the ADC reference or scale the readings accordingly (product page).",
         "Newer boards have the Adafruit Pinguin silkscreen; older ones have vector fonts: both are identical otherwise (product page).",
         "The Eagle file names the chip ADXL33X: the same layout as the ADXL335 board (Eagle file)."],
        "1018", "ADXL326 - 5V ready triple-axis accelerometer (+-16g analog out)",
        "ratiometric output, 50 Hz filter, regulator, board dimensions", ["IC1", "IC2"], "ADXL326 accelerometer (Eagle file IC1)", "3.3V regulator (Eagle file IC2)", "")

    # ============================================================= 3. ADXL377
    acc("adafruit-adxl377", "Adafruit ADXL377.brd", ["VIN", "3V", "GND", "T", "Z", "Y", "X"],
        {"VIN": "VIN", "3V": "V3O", "T": "ST", "Z": "ZOUT", "Y": "YOUT", "X": "XOUT"},
        "ADXL377 high-G triple-axis accelerometer, +-200g analog (Adafruit)",
        "An Analog Devices ADXL377 3-axis analog accelerometer that senses up to 200g, with an on-board 3.3V regulator and four mounting holes (end of life; replaced by the ADXL375).",
        [["Range", "+-200g, 3 analog outputs (product title and page)"],
         ["Output", "ratiometric to 3.3V: 0g at half of it (1.65V), -200g at 0V and 200g at 3.3V (product page)"],
         ["Bandwidth", "0.01uF filter caps give a 500 Hz bandwidth (product page)"],
         ["Board", "19mm x 19mm x 3.14mm without header (product page)"]],
        ["The product page says this board is end of life: Adafruit recommends the digital ADXL375 instead (product page).",
         "The 3.3V regulator lets you use it with 5V logic such as an Arduino (product page).",
         "The silkscreen labels the pads VIN, 3V, GND, T (self test), Z, Y and X (Eagle file); in this model the outputs are ZOUT, YOUT and XOUT.",
         "The board has four mounting holes, because it is meant for strong accelerations (product page)."],
        "1413", "ADXL377 - High-G Triple-Axis Accelerometer (+-200g Analog Out)",
        "ratiometric output, 500 Hz filter, end of life notice, board dimensions", ["U1", "U2"], "ADXL377 accelerometer (Eagle file U1)", "3.3V regulator (Eagle file U2)",
        "")


def usb(cid, repo, brd, labels, rename, name, summary, specs, gotchas, prod_id, prod_title, prod_used, pin_spec, parts, parts_at, mount,
        wiring=None, code_title="Read the VBUS voltage"):
    add_board(
        cid, repo, brd, labels, rename, name, "module", summary, ["USB"], specs, gotchas,
        [S(f"Adafruit product {prod_id}: {prod_title}", PRODUCT + prod_id, prod_used),
         S(f"Adafruit Eagle file ({repo}, {brd})", GH + repo, "board outline, holes, header pads (labels from the Eagle net names) and the connector position")],
        pin_spec, parts, parts_at, wiring if wiring is not None else
        [dict(pin=wiring_pin[0], to=f"{UNO}:{wiring_pin[1]}") for wiring_pin in (("VBUS", "A0"), ("GND", "GND_1"))],
        dict(title=code_title, fqbn="arduino:avr:uno", libraries=[]), "usb_vbus_read", VBUS_SKETCH,
        note="Header pad labels are the Eagle net names. " + mount)


VBUS = ("power", "5V from the USB port (product page). An output of the breakout when the plug is in a powered port: do not feed another supply into it.", dict(volts=5.0))
DP = ("io", "USB data plus (Eagle net D+).", {})
DM = ("io", "USB data minus (Eagle net D-).", {})

if __name__ == "__main__":
    # ============================================================= 4. USB C plug
    usb("adafruit-usb-c-plug-breakout", "Adafruit-USB-Type-C-Plug-Breakout-PCB", "Adafruit USB Type C Plug Breakout.brd",
        {"JP2": ["GND", "D-", "D+", "CC1", "VBUS"]}, {"D-": "DM", "D+": "DP"},
        "USB Type C plug breakout (Adafruit)",
        "A USB Type C plug on a 5-pin breakout with a 5.1K resistor on CC1 so a host or power supply provides 5V and up to 1.5A.",
        [["CC1 resistor", "one 5.1K on CC1: the upstream port provides 5V and up to 1.5A, if it can (product page)"],
         ["Board", "24.1mm x 14.3mm x 3.1mm (product page)"]],
        ["A Type C plug does not use both sets of D+/D-/CC pins: the pads are the 'A' side, and the socket on the other end ties the data lines together (product page).",
         "The plug is mounted semi-through-hole: it is fairly stable but will not survive purposeful bending the way a Type A would (product page).",
         "For most uses connect VBUS to your 5V input, GND to ground, and D+ and D- as you expect (product page)."],
        "5978", "Adafruit USB Type C Plug Breakout", "5.1K CC1 resistor, A side pads, board dimensions",
        {"GND": GND, "DM": DM, "DP": DP, "CC1": ("io", "Configuration channel 1, with a 5.1K resistor so the upstream port provides 5V and up to 1.5A (product page).", {}), "VBUS": VBUS},
        [part("plug", "USB Type C plug (Eagle file X1)", "The USB Type C plug soldered to the board edge (Eagle file X1).")],
        {"plug": "X1"}, "The plug connector is a simplified box.")

    # ============================================================= 5. Sunken USB C
    usb("adafruit-sunken-usb-c-breakout", "Adafruit-Sunken-USB-Type-C-Breakout-PCB", "Adafruit Sunken USB Type C Breakout.brd",
        {"JP1": ["GND", "VBUS", "SBU2", "CC1", "D-", "D+", "SBU1", "CC2"]}, {"D-": "DM", "D+": "DP"},
        "Sunken USB Type C breakout, downstream connection (Adafruit)",
        "A sunken USB Type C socket that straddles the PCB for a slim build, with two 5.1K CC resistors that mimic a classic USB 2.0 downstream connection, on an 8-pin breakout.",
        [["CC resistors", "two 5.1K on the CC pins: the upstream port provides 5V and up to 1.5A, if it can (product page)"],
         ["Board", "20.4mm x 14.7mm x 3.3mm (product page)"]],
        ["The sunken connector sits lower than the classic horizontal USB C breakout and the vertical version (product page).",
         "For most uses connect VBUS to your 5V input, GND to ground, and D+ and D- as you expect; CC and SBU pins can be used to find the cable polarity or for side-band data, or left disconnected (product page).",
         "The pad order here follows the Eagle net names (Eagle file); the product page does not print a pin table."],
        "6050", "Adafruit Sunken USB Type C Breakout Board - Downstream Connection", "5.1K CC resistors, sunken connector, board dimensions",
        {"GND": GND, "VBUS": VBUS, "SBU2": ("io", "Sideband use pin 2 (product page, Eagle net SBU2).", {}),
         "CC1": ("io", "Configuration channel 1, with a 5.1K pulldown (product page).", {}), "DM": DM, "DP": DP,
         "SBU1": ("io", "Sideband use pin 1 (product page, Eagle net SBU1).", {}),
         "CC2": ("io", "Configuration channel 2, with a 5.1K pulldown (product page).", {})},
        [part("usb", "USB Type C sunken socket (Eagle file X1)", "The sunken USB Type C receptacle (Eagle file X1).")],
        {"usb": "X1"}, "The socket is a simplified box.")

    # ============================================================= 6. Reversible USB A plug
    usb("adafruit-reversible-usb-a-plug-breakout", "Adafruit-Reversible-USB-Type-A-Plug-Connector-Breakout-PCB",
        "Adafruit Reversible USB Type A Plug Connector Breakout.brd",
        {"JP2": ["SHIELD", "GND", "D+", "D-", "VBUS"]}, {"D-": "DM", "D+": "DP"},
        "Reversible USB Type A plug connector breakout (Adafruit)",
        "A USB Type A plug with a thin contact piece in the middle, so it fits either way up with the same pinout, on a 5-pin breakout with the shield contact.",
        [["Contacts", "5V, ground, D+, D- plus the shield (product page)"],
         ["Board", "28.8mm x 15.2mm x 4.6mm (product page)"]],
        ["The connector is half through-hole and half SMT, so the mounting tabs hold it firmly to the PCB (product page).",
         "The plug is reversible: the pinout is the same either way it is inserted (product page).",
         "The pad order here follows the Eagle net names (Eagle file)."],
        "6001", "Adafruit Reversible USB Type A Plug Connector Breakout", "reversible plug, 4 contacts plus shield, board dimensions",
        {"SHIELD": ("io", "Shield contact for the metal body of the plug (product page).", {}), "GND": GND, "DP": DP, "DM": DM, "VBUS": VBUS},
        [part("plug", "Reversible USB Type A plug (Eagle file X1)", "The reversible USB Type A plug (Eagle file X1).")],
        {"plug": "X1"}, "The plug is a simplified box.")

    # ============================================================= 7. Switchable A to C
    usb("adafruit-switchable-usb-a-to-c", "Adafruit-Switchable-USB-Type-A-to-C-Breakout-Board-PCB",
        "Adafruit Switchable USB Type A to C Breakout Board.brd",
        {"JP1": ["V_M", "N_M", "P_M", "G_M"], "JP2": ["V_F", "N_F", "P_F", "G_F"]},
        {"V_M": "VM", "N_M": "DM_M", "P_M": "DP_M", "G_M": "GM", "V_F": "VF", "N_F": "DM_F", "P_F": "DP_F", "G_F": "GF"},
        "Switchable USB Type A to C breakout board (Adafruit)",
        "A USB Type A socket and a USB Type C socket joined through a 4-way DIP switch that cuts the 5V, D+, D- and GND lines one by one, with probe pads on both sides.",
        [["Switches", "4: VBUS, D+, D- and GND, each on or off (product page)"],
         ["Switch rating", "C&K SDA04H1SBD, rated 5V 100mA (product page)"],
         ["Board", "39.7mm x 19.0mm x 9.5mm (product page)"]],
        ["Switch D+ and D- off for a charge-only cable; disable the V+ line for high-side power monitoring or the GND line for low-side monitoring (product page).",
         "Keep all switches on and probe the labelled pads on either side to watch the USB signal or the power voltage (product page).",
         "The switches are rated for 5V 100mA, so this is for low-current microcontroller project hacking, not for charging a phone (product page).",
         "The pad names come from the Eagle nets: V_M, N_M, P_M, G_M on one 4-pin header and V_F, N_F, P_F, G_F on the other (V = VBUS, N = D-, P = D+, G = GND). Which side is which socket is not stated in the product page."],
        "5972", "Adafruit Switchable USB Type A to C Breakout Board", "4-way switch, probe pads, switch rating, board dimensions",
        {"VM": ("power", "VBUS probe pad on one side of the switches (Eagle net V_M) (product page).", dict(volts=5.0)),
         "DM_M": ("io", "D- probe pad on the same side (Eagle net N_M).", {}),
         "DP_M": ("io", "D+ probe pad on the same side (Eagle net P_M).", {}),
         "GM": ("gnd", "Ground probe pad on the same side (Eagle net G_M).", {}),
         "VF": ("power", "VBUS probe pad on the other side of the switches (Eagle net V_F) (product page).", dict(volts=5.0)),
         "DM_F": ("io", "D- probe pad on the other side (Eagle net N_F).", {}),
         "DP_F": ("io", "D+ probe pad on the other side (Eagle net P_F).", {}),
         "GF": ("gnd", "Ground probe pad on the other side (Eagle net G_F).", {})},
        [part("usb_c", "USB Type C socket (Eagle file X1)", "The USB Type C receptacle (Eagle file X1)."),
         part("dip", "4-way switch (Eagle file SW1)", "The C&K SDA04H1SBD DIP switch for the four USB lines (product page)."),
         part("usb_a", "USB Type A host socket (through-hole) (Eagle file X2)", "The USB Type A socket (Eagle file X2).")][:2],
        {"usb_c": "X1", "dip": "SW1"}, "The USB A socket is a through-hole part and is drawn as pads.",
        wiring=[dict(pin="VM", to=f"{UNO}:A0"), dict(pin="GM", to=f"{UNO}:GND_1")])
