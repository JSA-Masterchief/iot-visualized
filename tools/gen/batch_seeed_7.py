"""Batch: Seeed Grove modules (part 7): a moisture probe, ADC, current sensor, I2C displays and I2C sensors.

Every pin name, voltage, current and address here comes from a Seeed wiki page (read with WebFetch and quoted
verbatim, or from scratchpad/agents/seeed3). Where a page gives no colour-to-pin map, the Grove socket order is the
standard one (black GND, red VCC, white SDA or NC, yellow SCL or SIG) and model_notes say so. Where the wiki gives no
size, the outline is marked approximate.

    python tools/gen/batch_seeed_7.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://wiki.seeedstudio.com/"
BT = 1.6
UNO = "arduino-uno-r3"
PCB = {"blue": (0.03, 0.14, 0.42), "green": (0.04, 0.32, 0.10), "black": (0.02, 0.02, 0.025)}
CAMERA = [16, 22, 34]
FQBN = "arduino:avr:uno"


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def UNO_W(pid, to, tie=False):
    return dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))


def src(slug, used):
    return S("Seeed wiki: " + slug.replace("_", " ").replace("-", " "), WIKI + slug + "/", used)


def grove_build(doc, W, H, colour, pins4, body=()):
    """Board W x H with a 4-pin Grove socket on the bottom edge. pins4 is in socket order: GND, VCC, white, yellow."""
    y = -H / 2 + 3.0
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0."""',
         "import kit, fam", "kit.start()", "P = kit.palette()", f"BT = {BT}",
         f'kit.box("pcb", {W}, {H}, BT, 0, 0, 0, kit.mat("pcb_grove_{colour}", {PCB[colour]}, 0, .5), 0.0)',
         f'kit.box("grove_housing", 8.4, 4.4, 4.2, 0, {y}, BT, P["white"], 0.2)']
    for i, pid in enumerate(pins4):
        x = -3.0 + 2.0 * i
        L.append(f'kit.box("grove_pin", 0.5, 0.5, 4.0, {x}, {y}, BT + 0.2, P["gold"], 0.05)')
        L.append(f'kit.pin_anchor("{pid}", {x}, {y - 3.6}, BT + 1.0)')
    L += list(body)
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def scan_sketch(title, expect, note):
    """A library-free I2C scan. expect is the 7-bit address as text (e.g. '0x44') or None."""
    head = [f"// I2C scan for the {title}. {note}",
            "// Wiring: VCC -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL (the Uno's I2C pins).", "#include <Wire.h>", ""]
    if expect:
        head.append(f"const uint8_t WIKI_ADDR = {expect};   // the address the wiki gives")
        head.append("")
    body = """void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("found a device at 0x");
      if (addr < 16) Serial.print('0');
      Serial.print(addr, HEX);
      if (ADDR_MATCH) Serial.print("  (the address the wiki gives)");
      Serial.println();
      found++;
    }
  }
  if (found == 0) Serial.println("no devices: check VCC, GND, SDA and SCL");
  Serial.println("---");
  delay(3000);
}
"""
    body = body.replace("ADDR_MATCH", "addr == WIKI_ADDR" if expect else "false")
    return "\n".join(head) + "\n" + body


def module_entry(cid, *, name, category, summary, interfaces, specs, pins, parts_, gotchas, notes, sources,
                 build, code_title, libraries, wiring, sketch_name, sketch):
    # keep the model and the data in step: the Grove socket always has 4 pins (an unused white lead is NC),
    # and every listed part needs an anchor (placed at the board centre when the body list did not place one)
    if 'pin_anchor("NC"' in build and not any(p["id"] == "NC" for p in pins):
        pins = list(pins) + [P_("NC", "NC", "nc", "Not connected (the white lead of the Grove socket).")]
    for p in parts_:
        if f'part_anchor("{p["id"]}"' not in build:
            build = build.replace("kit.export()", f'kit.part_anchor("{p["id"]}", 0, 0, BT + 2.0)\nkit.export()')
    data = dict(name=name, category=category, summary=summary, interfaces=interfaces, camera=CAMERA,
                specs=specs, pins=pins, parts=parts_, gotchas=gotchas, model_notes=notes, sources=sources,
                code=dict(title=code_title, fqbn=FQBN, libraries=libraries), wiring=wiring)
    emit(cid, build, data, sketch_name, sketch)


def i2c_pins(vmin, vmax, vtext):
    return [P_("GND", "GND", "gnd", "Ground (black lead)."),
            P_("VCC", "VCC", "power", vtext, accepts=[vmin, vmax]),
            P_("SDA", "SDA", "io", "I2C data (white lead in the wiki's wiring table). Connect to the board's SDA pin."),
            P_("SCL", "SCL", "io", "I2C clock (yellow lead in the wiki's wiring table). Connect to the board's SCL pin.")]


I2C_WIRING = [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SDA", "SDA"), UNO_W("SCL", "SCL")]
ANALOG_WIRING = [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "A0")]


# ---------------------------------------------------------------- 1. Grove capacitive moisture sensor (corrosion resistant)
module_entry(
    "seeed-grove-capacitive-moisture-corrosion", name="Grove capacitive moisture sensor (corrosion resistant)", category="sensor",
    summary="A capacitive soil moisture probe on a Grove board (the wiki's corrosion-resistant version). It gives an analog voltage that changes with the moisture around the probe.",
    interfaces=["Analog"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Output interface", "analog (wiki specification table)"],
           ["Wiring (wiki table)", "GND black, VCC red (5 V or 3.3 V), NC white, SIG yellow on A0"],
           ["Dimension (probe, wiki table)", "40 x 20 x 13 mm (wiki 'size' row; the wiki does not name the part)"],
           ["Package size", "150 x 100 x 15 mm (wiki)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 3.3 V or 5 V (wiki specification table).", accepts=[3.3, 5.0]),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's wiring table)."),
          P_("SIG", "SIG", "analog", "Analog output on the yellow lead, read on A0 (wiki wiring table). The voltage changes with soil moisture.")],
    parts_=[part("probe", "Capacitive moisture probe", "A capacitive probe, the corrosion-resistant version named in the wiki.")],
    gotchas=["The wiki gives no current and no output range. Calibrate the dry and wet readings in your own soil before you use a percentage.",
             "This is an analog probe: it reads the voltage, not a moisture percentage.",
             "The wiki's wiring table uses 5V or 3.3V for the red lead. Match it to the reference voltage the Uno reads with."],
    notes="The wiki's 'size' row (40 x 20 x 13 mm) is taken as the probe's size, not the board's. The board outline is therefore approximate. The socket follows the wiki's colour map.",
    sources=[src("Grove-Capacitive_Moisture_Sensor-Corrosion-Resistant", "operating voltage 3.3/5 V, analog output, wiring table GND black, 5V or 3.3V red, NC white, A0 yellow, size 40x20x13 mm, package 150x100x15 mm")],
    build=grove_build("Seeed Grove capacitive moisture sensor (corrosion resistant).", 40.0, 20.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("probe_stem", 12.0, 3.0, 13.0, 0, 16, BT, P["plastic"], 0.2)',
                            'kit.part_anchor("probe", 0, 16, BT + 6.0)']),
    code_title="Read the moisture probe on A0", libraries=[],
    wiring=ANALOG_WIRING,
    sketch_name="read_moisture_a0",
    sketch="""
// Read the Grove capacitive moisture sensor (corrosion resistant) on A0 and print the raw count.
// The wiki gives no range, so note the count in dry air and in a wet cup, then map between them yourself.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int MOIST_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(MOIST_PIN);
  Serial.print("moisture raw ");
  Serial.println(raw);
  delay(1000);
}
""")


# ---------------------------------------------------------------- 2. Grove ADS1115 (16-bit ADC, I2C)
module_entry(
    "seeed-grove-ads1115", name="Grove 16-bit ADC (ADS1115)", category="module",
    summary="A four-channel 16-bit analog-to-digital converter on a Grove board. It reads voltages the Uno's own 10-bit ADC cannot resolve, over I2C.",
    interfaces=["I2C"],
    specs=[["ADC resolution", "16 bit (wiki specification table)"],
           ["Supply voltage", "3.3 V / 5 V (wiki table); 2.0 V to 5.5 V wide range (wiki features)"],
           ["Default I2C address", "0x48 (wiki table)"],
           ["Alternative addresses", "0x49, 0x4A, 0x4B (wiki example code: ads.begin(0x49) etc.)"],
           ["Interface", "I2C (wiki table)"]],
    pins=i2c_pins(2.0, 5.5, "Supply, 2.0 V to 5.5 V (wiki features: 'Wide supply range: 2.0V ~ 5.5V, support 3.3 or 5V system')."),
    parts_=[part("ads1115", "ADS1115 ADC chip", "ADS1115 16-bit I2C analog-to-digital converter (wiki: ADC resolution 16 bit).")],
    gotchas=["The wiki's table gives a default address of 0x48, and its example code calls begin() with 0x49, 0x4A or 0x4B. Check the scan before you change the address.",
             "The wiki's text does not name the Grove pins, so the socket order here uses the standard Grove I2C layout (white SDA, yellow SCL).",
             "The wiki gives no current figure and no board size. The outline is approximate."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The socket order is the standard Grove I2C layout: the wiki says 'I2C port' only.",
    sources=[src("Grove-16-bit-ADC-ADS1115", "16-bit ADC resolution, supply 3.3/5 V and 2.0-5.5 V wide range, I2C default address 0x48, example addresses 0x49/0x4A/0x4B")],
    build=grove_build("Seeed Grove 16-bit ADC (ADS1115).", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("ads_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("ads1115", 0, 4, BT + 1.0)']),
    code_title="Scan the ADS1115 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_ads1115",
    sketch=scan_sketch("Grove 16-bit ADC (ADS1115)", "0x48",
                       "The wiki gives the default address 0x48 (alternatives 0x49, 0x4A, 0x4B)."))


# ---------------------------------------------------------------- 3. Grove 10 A DC current sensor (ACS725)
module_entry(
    "seeed-grove-current-sensor-acs725", name="Grove 10 A DC current sensor (ACS725)", category="sensor",
    summary="An ACS725 current sensor on a Grove board. It measures up to 10 A DC through screw terminals and gives an analog voltage that follows the current.",
    interfaces=["Analog"],
    specs=[["Supply voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Current sensing range", "0 to 10 A (wiki specification table)"],
           ["Sensitivity", "264 mV/A typical (wiki specification table)"],
           ["Working voltage (isolation)", "less than 400 V (wiki specification table)"],
           ["Operating temperature", "-40 °C to 150 °C (wiki specification table)"],
           ["Output interface", "analog (wiki specification table)"],
           ["Input interface", "screw terminal (wiki specification table)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 3.3 V or 5 V (wiki specification table).", accepts=[3.3, 5.0]),
          P_("NC", "NC", "nc", "Not connected (standard Grove socket; the wiki gives no colour map)."),
          P_("SIG", "SIG", "analog", "Analog output read on A0 (wiki: 'Connect the Grove - 10A DC Current Sensor(ACS725) to the A0 port'). Sensitivity 264 mV/A typical.")],
    parts_=[part("acs725", "ACS725 current sensor", "The ACS725 current sensor chip on the Grove board (wiki: 0 to 10 A, 264 mV/A typical).")],
    gotchas=["The wiki rates it to 10 A and 264 mV/A typical (wiki). Above 10 A the output is outside the spec, so do not run it past its range.",
             "The current conductor goes through the screw terminals, not the Grove socket: wire the measured circuit to the screw terminals (wiki step 2).",
             "The wiki gives 264 mV/A typical but no zero-current offset. Measure the output at 0 A yourself before you convert readings to amps."],
    notes="The wiki gives no board size and no colour map. The screw-terminal pins are not modelled (the wiki's pinout is an image). The socket order is the standard Grove order, so the NC lead is an assumption.",
    sources=[src("Grove-10A_DC_Current_Sensor-ACS725", "supply 3.3/5 V, 0-10 A, 264 mV/A typical, working voltage <400 V, -40 to 150 C, analog output, screw terminal input, A0 port step")],
    build=grove_build("Seeed Grove 10 A DC current sensor (ACS725).", 30.0, 30.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("acs725_chip", 6.0, 6.0, 1.2, 0, 6, BT, P["ic"], 0.1)',
                            'kit.box("screw_terminal_a", 8.0, 6.0, 5.0, -8, 6, BT, P["tin"], 0.1)',
                            'kit.box("screw_terminal_b", 8.0, 6.0, 5.0, 8, 6, BT, P["tin"], 0.1)',
                            'kit.part_anchor("acs725", 0, 6, BT + 1.2)']),
    code_title="Read the ACS725 output on A0", libraries=[],
    wiring=ANALOG_WIRING,
    sketch_name="read_acs725_a0",
    sketch="""
// Read the Grove 10 A DC current sensor (ACS725) on A0 and print the volts.
// The wiki: 264 mV/A typical, 0 to 10 A range. Measure the output at 0 A first to find the zero offset.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0. The measured circuit goes through the screw terminals.

const int CURRENT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(CURRENT_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(500);
}
""")


# ---------------------------------------------------------------- 4. Grove LCD RGB backlight (16x2 LCD, I2C)
module_entry(
    "seeed-grove-lcd-rgb-backlight", name="Grove LCD RGB backlight (16x2)", category="display",
    summary="A 16 x 2 character LCD with a backlight whose red, green and blue levels are set over I2C. The text and the colour use two I2C addresses.",
    interfaces=["I2C"],
    specs=[["Input voltage", "5 V (wiki specification table)"],
           ["Working current", "less than 60 mA (wiki specification table)"],
           ["LCD I2C address", "0x3E (wiki specification table)"],
           ["RGB backlight I2C address", "0x62 in the table; V5.0 changed it to 0x30 (wiki changelog)"],
           ["CGROM", "10880 bit (wiki specification table)"],
           ["CGRAM", "64 x 8 bit (wiki specification table)"],
           ["Display", "16 x 2 characters (wiki features)"]],
    pins=i2c_pins(5.0, 5.0, "Input voltage 5 V (wiki specification table). The wiki wires it to the Uno's 5 V pin."),
    parts_=[part("lcd", "16 x 2 character LCD", "A 16 by 2 character LCD module with a backlight that changes colour over I2C."),
            part("rgb", "RGB backlight controller", "The backlight driver that sets the red, green and blue levels over its own I2C address.")],
    gotchas=["The text controller and the RGB backlight have different I2C addresses: 0x3E for the text, and 0x62 (or 0x30 on V5.0) for the colour (wiki).",
             "The wiki's changelog moves the RGB address from 0x62 to 0x30 in V5.0. Check the scan result against the board version.",
             "The wiki gives 5 V as the input voltage. Feeding it 3.3 V is not in the wiki's table, so do not assume it works."],
    notes="The wiki gives no physical size, so the 80 x 36 mm outline is approximate (a common 16 x 2 module size). The socket order follows the wiki's colour map (5V red, GND black, SDA white, SCL yellow).",
    sources=[src("Grove-LCD_RGB_Backlight", "input 5 V, current under 60 mA, LCD I2C 0x3E, RGB I2C 0x62 (V5.0 changed to 0x30), CGROM 10880 bit, CGRAM 64x8 bit, 16x2 display, wiring table 5V red, GND black, SDA white, SCL yellow")],
    build=grove_build("Seeed Grove LCD RGB backlight (16 x 2).", 80.0, 36.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("lcd_panel", 70.0, 24.0, 4.0, 0, 6, BT, P["ic"], 0.2)',
                            'kit.box("lcd_window", 58.0, 14.0, 0.8, 0, 6, BT + 4.0, P["plastic"], 0.2)',
                            'kit.part_anchor("lcd", 0, 6, BT + 4.0)',
                            'kit.part_anchor("rgb", 20, 6, BT + 1.0)']),
    code_title="Scan the LCD and RGB backlight on I2C", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_lcd_rgb",
    sketch=scan_sketch("Grove LCD RGB backlight (16 x 2)", "0x3E",
                       "The wiki gives the LCD address 0x3E. The RGB backlight is 0x62 (or 0x30 on V5.0): you should see both in the scan."))


# ---------------------------------------------------------------- 5. Grove Switch(P) (momentary push switch)
module_entry(
    "seeed-grove-switch-p", name="Grove switch (P)", category="basic",
    summary="A 20 x 20 mm momentary push switch on a Grove board. It gives a digital HIGH or LOW on SIG as you press it.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Electrical life", "10,000 cycles (wiki specification table)"],
           ["Operation force", "200 ± 50 gf (wiki specification table)"],
           ["Operation temperature", "-20 °C to +80 °C (wiki specification table)"],
           ["Size", "20 x 20 mm (wiki specification table)"],
           ["Wiring (wiki table)", "5V red, GND black, NC white, D2 yellow"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply, 3.3 V or 5 V (wiki specification table).", accepts=[3.3, 5.0]),
          P_("NC", "NC", "nc", "Not connected (white lead, per the wiki's wiring table)."),
          P_("SIG", "SIG", "sig_out", "Switch output on the yellow lead, wired to D2 in the wiki. Reads HIGH or LOW with the button state.", drives_v="vcc")],
    parts_=[part("switch", "Momentary push switch", "A momentary push switch rated for 10,000 cycles and 200 ± 50 gf (wiki).")],
    gotchas=["The wiki rates the switch at 10,000 cycles (wiki). Expect it to wear out in a heavily used project.",
             "The wiki's table does not label SIG. Its GrovePi example comments the socket as 'SIG, NC, VCC, GND', so the yellow lead is the signal.",
             "The operation force is 200 ± 50 gf (wiki). Very light touches may not register."],
    notes="Outline is the wiki's size (20 x 20 mm). The cap is a simplified cylinder. The socket follows the wiki's colour map (5V red, GND black, NC white, D2 yellow).",
    sources=[src("Grove-Switch-P", "operating voltage 3.3/5 V, electrical life 10,000 cycles, operation force 200 +/- 50 gf, -20 to 80 C, 20x20 mm, wiring table 5V red GND black NC white D2 yellow, GrovePi comment SIG,NC,VCC,GND")],
    build=grove_build("Seeed Grove switch (P).", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.cyl("switch_cap", 6.0, 4.0, 0, 3, BT, P["red"], 32)',
                            'kit.part_anchor("switch", 0, 3, BT + 4.0)']),
    code_title="Print the switch state on D2", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")],
    sketch_name="switch_d2",
    sketch="""
// Print the Grove switch (P) state on D2 when it changes.
// The wiki wires the switch's yellow lead to D2 and gives 3.3 V / 5 V as the operating voltage.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int SWITCH_PIN = 2;
int last = -1;

void setup() {
  pinMode(SWITCH_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int now = digitalRead(SWITCH_PIN);
  if (now != last) {
    Serial.println(now == HIGH ? "HIGH" : "LOW");
    last = now;
  }
  delay(20);
}
""")


# ---------------------------------------------------------------- 6. Grove OLED 1.12 SH1107 V3.0 (I2C or SPI)
module_entry(
    "seeed-grove-oled-112-sh1107-v3", name="Grove OLED 1.12 (SH1107 V3.0)", category="display",
    summary="A 128 x 128 monochrome OLED on a Grove board, driven by an SH1107 over I2C or SPI. Its address is changeable.",
    interfaces=["I2C", "SPI"],
    specs=[["Resolution", "128 x 128 monochrome, SH1107 (wiki)"],
           ["Supply voltage", "3.3 V and 5 V (wiki)"],
           ["Interface", "I2C or SPI (wiki)"],
           ["I2C address", "changeable (wiki features); the wiki gives no default value"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki: 'The display works on both 3.3V and 5V supply voltage')."),
    parts_=[part("oled", "1.12 in OLED panel with SH1107 driver", "A 128 x 128 monochrome OLED panel with an SH1107 controller.")],
    gotchas=["The wiki's pin table is SCL (yellow), SDA (white), VCC (red), GND (black). Match the wiring to the colours, not the Grove socket's position.",
             "The wiki gives no default I2C address and no current figure. Use the scan to find the address.",
             "The wiki's text says SPI works too: the SPI pins are not modelled here."],
    notes="The wiki gives no board size, so the 40 x 40 mm outline is approximate. The socket order is the wiki's pin table order (SCL yellow, SDA white, VCC red, GND black), mapped to the standard socket positions.",
    sources=[src("Grove-OLED-Display-1.12-SH1107_V3.0", "128 x 128 monochrome SH1107, 3.3 V and 5 V supply, I2C or SPI, changeable I2C address, pin table SCL yellow, SDA white, VCC red, GND black")],
    build=grove_build("Seeed Grove OLED 1.12 (SH1107 V3.0).", 40.0, 40.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("oled_panel", 32.0, 26.0, 2.0, 0, 6, BT, P["ic"], 0.2)',
                            'kit.box("oled_glass", 28.0, 22.0, 0.6, 0, 6, BT + 2.0, P["plastic"], 0.1)',
                            'kit.part_anchor("oled", 0, 6, BT + 2.6)']),
    code_title="Scan the SH1107 OLED on I2C", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_sh1107",
    sketch=scan_sketch("Grove OLED 1.12 (SH1107 V3.0)", None,
                       "The wiki gives no default address (it is changeable). This sketch lists whatever it finds."))


# ---------------------------------------------------------------- 7. Grove RGB LED matrix (8 x 8, MY9221, I2C 0x65)
module_entry(
    "seeed-grove-rgb-led-matrix", name="Grove RGB LED matrix (8 x 8)", category="display",
    summary="An 8 x 8 full-colour LED matrix on a Grove board. A MY9221 driver sets each dot's red, green and blue over I2C.",
    interfaces=["I2C"],
    specs=[["Matrix", "8 x 8 dots, RGB, 255 colours (wiki features)"],
           ["LED driver", "MY9221 12-channel constant-current driver (wiki)"],
           ["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["I2C address", "0x65 (wiki specification table)"],
           ["Interface", "I2C (wiki specification table)"],
           ["Operating temperature", "-40 °C to +85 °C (wiki specification table)"],
           ["Size", "40 x 40 x 21 mm (wiki specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki: 'VCC: you can use 5V for this module' and the spec table: 3.3 V / 5 V)."),
    parts_=[part("matrix", "8 x 8 RGB LED matrix", "An 8 by 8 matrix of RGB LEDs driven by a MY9221 constant-current driver."),
            part("my9221", "MY9221 LED driver", "A 12-channel constant-current LED driver (wiki) that sets each colour channel.")],
    gotchas=["The wiki's pin list is GND, VCC, SDA, SCL. The colour map is not given, so check the socket order against your board.",
             "The I2C address is 0x65 (wiki). Two matrices on one bus need different addresses.",
             "The wiki gives no supply current figure. Check the supply budget before you light many dots at once."],
    notes="Size from the wiki's specification table (40 x 40 x 21 mm). The socket order is the wiki's pin list (GND, VCC, SDA, SCL) on the standard Grove positions.",
    sources=[src("Grove-RGB_LED_Matrix_w-Driver", "8x8 RGB, 255 colours, MY9221 driver, I2C 0x65, 3.3/5 V, -40 to 85 C, 40x40x21 mm, pin list GND/VCC/SDA/SCL")],
    build=grove_build("Seeed Grove RGB LED matrix (8 x 8).", 40.0, 40.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("matrix_panel", 32.0, 32.0, 1.5, 0, 6, BT, P["ic"], 0.2)',
                            'kit.box("matrix_leds", 28.0, 28.0, 0.6, 0, 6, BT + 1.5, P["plastic"], 0.1)',
                            'kit.part_anchor("matrix", 0, 6, BT + 2.0)']),
    code_title="Scan the RGB matrix on I2C", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_rgb_matrix",
    sketch=scan_sketch("Grove RGB LED matrix (8 x 8)", "0x65",
                       "The wiki gives I2C address 0x65."))


# ---------------------------------------------------------------- 8. Grove red LED matrix (8 x 8, HT16K33, I2C)
module_entry(
    "seeed-grove-red-led-matrix", name="Grove red LED matrix (8 x 8, HT16K33)", category="display",
    summary="An 8 x 8 red LED matrix on a Grove board, driven by an HT16K33 controller over I2C.",
    interfaces=["I2C"],
    specs=[["Matrix", "8 x 8 dots, red (wiki specification table: 'LED Matrix Dot NO.: 8 * 8')"],
           ["Driver chip", "HT16K33 memory-mapped LED controller (wiki)"],
           ["Supply voltage", "3.3 V / 5 V (wiki specification table)"],
           ["I2C address", "0x70 default, 0x71 to 0x77 configurable (wiki table); the wiki's note says 0x77 (see gotchas)"],
           ["Interface", "I2C (wiki specification table)"],
           ["Operating temperature", "-40 °C to +85 °C (wiki specification table)"],
           ["Size", "40 x 40 x 21 mm (wiki specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply, 3.3 V or 5 V (wiki specification table)."),
    parts_=[part("matrix", "8 x 8 red LED matrix", "An 8 by 8 red LED matrix on a Grove board."),
            part("ht16k33", "HT16K33 LED controller", "HT16K33 memory-mapped LED controller driving the matrix over I2C (wiki).")],
    gotchas=["The wiki's table gives the default I2C address as 0x70, but its note says 0x77. Check the scan before you write code that depends on it.",
             "The wiki's text does not name the Grove pins, so the socket order here uses the standard Grove I2C layout (white SDA, yellow SCL).",
             "The wiki gives no supply current. Keep the number of lit dots low on a 5 V supply."],
    notes="Size from the wiki's specification table (40 x 40 x 21 mm). The socket order is the standard Grove I2C layout because the wiki gives only 'I2C port'.",
    sources=[src("Grove-Red_LED_Matrix_w_Driver", "8x8 dot matrix, HT16K33 driver, 3.3/5 V, I2C 0x70 default and 0x71-0x77 configurable (note says 0x77), -40 to 85 C, 40x40x21 mm")],
    build=grove_build("Seeed Grove red LED matrix (8 x 8, HT16K33).", 40.0, 40.0, "black", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("matrix_panel", 32.0, 32.0, 1.5, 0, 6, BT, P["ic"], 0.2)',
                            'kit.box("matrix_dots", 28.0, 28.0, 0.6, 0, 6, BT + 1.5, P["red"], 0.1)',
                            'kit.part_anchor("matrix", 0, 6, BT + 2.0)']),
    code_title="Scan the HT16K33 matrix on I2C", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_ht16k33",
    sketch=scan_sketch("Grove red LED matrix (8 x 8, HT16K33)", "0x70",
                       "The wiki's table gives 0x70 as default; its note says 0x77. The scan shows which one this board uses."))


# ---------------------------------------------------------------- 9. Grove temperature & humidity sensor (SHT31)
module_entry(
    "seeed-grove-sht31", name="Grove temperature and humidity sensor (SHT31)", category="sensor",
    summary="A Grove board with a Sensirion SHT31 that reads temperature and relative humidity over I2C at address 0x44.",
    interfaces=["I2C"],
    specs=[["Input voltage", "3.3 V or 5 V (wiki specification table)"],
           ["Operating current", "100 µA (wiki specification table)"],
           ["I2C address", "0x44 (wiki features)"],
           ["Size", "40 x 20 mm (wiki specification table)"],
           ["Interface", "I2C (wiki)"]],
    pins=i2c_pins(3.3, 5.0, "Input voltage 3.3 V or 5 V (wiki specification table: VCC 3.3 or 5 volts)."),
    parts_=[part("sht31", "SHT31 sensor", "SHT31 temperature and humidity sensor on a Grove board (wiki name: SHT31).")],
    gotchas=["The wiki gives the I2C address as 0x44. Check the scan before you rely on it.",
             "The wiki gives 100 µA operating current. Use the Grove 3.3 V or 5 V pin as the wiki's table does.",
             "The wiki gives no library name in its table. This sketch only scans the bus."],
    notes="Size from the wiki (40 x 20 mm). The socket order follows the wiki's colour map (5V red, GND black, SDA white, SCL yellow).",
    sources=[src("Grove-TempAndHumi_Sensor-SHT31", "input 3.3/5 V, operating current 100 uA, I2C address 0x44, 40x20 mm, wiring table 5V red GND black SDA white SCL yellow")],
    build=grove_build("Seeed Grove temperature and humidity sensor (SHT31).", 40.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("sht31_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("sht31", 0, 4, BT + 1.0)']),
    code_title="Scan the SHT31 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_sht31",
    sketch=scan_sketch("Grove temperature and humidity sensor (SHT31)", "0x44",
                       "The wiki gives I2C address 0x44."))


# ---------------------------------------------------------------- 10. Grove BME680 (temperature, humidity, pressure, gas)
module_entry(
    "seeed-grove-bme680", name="Grove BME680 environment sensor", category="sensor",
    summary="A Grove board with a BME680 that reads temperature, humidity, pressure and gas over I2C, at address 0x76 by default.",
    interfaces=["I2C", "SPI"],
    specs=[["Working voltage", "3.3 V / 5 V (wiki table)"],
           ["Operating range", "-40 °C to +85 °C; 0 to 100 % RH; 300 to 1100 hPa (wiki table)"],
           ["Digital interface", "I2C up to 3.4 MHz, or SPI (3 and 4 wire) up to 10 MHz (wiki table)"],
           ["I2C address", "0x76 default, 0x77 optional (wiki table)"],
           ["Wiring (wiki table)", "5V red, GND black, SDA white, SCL yellow"]],
    pins=i2c_pins(3.3, 5.0, "Working voltage 3.3 V or 5 V (wiki table). The wiki wires it to the Uno's 5 V pin (red lead)."),
    parts_=[part("bme680", "BME680 sensor", "BME680 environmental sensor with temperature, humidity, pressure and gas sensing (wiki name).")],
    gotchas=["The wiki gives 0x76 as default and 0x77 as optional. Check the scan result before you change the address.",
             "The wiki also lists an SPI mode (wiki table). This model uses the I2C Grove socket only.",
             "The wiki gives no supply current figure. Check the supply budget of your board."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The socket order follows the wiki's colour map (5V red, GND black, SDA white, SCL yellow).",
    sources=[src("Grove-Temperature_Humidity_Pressure_Gas_Sensor_BME680", "working voltage 3.3/5 V, -40 to 85 C, 0-100 %RH, 300-1100 hPa, I2C up to 3.4 MHz and SPI up to 10 MHz, I2C 0x76 default / 0x77 optional, wiring table 5V red GND black SDA white SCL yellow")],
    build=grove_build("Seeed Grove BME680 environment sensor.", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("bme680_chip", 3.0, 3.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("bme680", 0, 4, BT + 1.0)']),
    code_title="Scan the BME680 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_bme680",
    sketch=scan_sketch("Grove BME680 environment sensor", "0x76",
                       "The wiki gives 0x76 as the default address (0x77 optional)."))
