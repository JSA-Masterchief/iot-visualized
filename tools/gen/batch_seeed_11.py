"""Batch: Seeed Grove modules (part 11): I2C touch, switch, ADC, display, IMU and tracking modules.

Every pin name, supply voltage, address and spec number here is quoted from a Seeed wiki page (wiki.seeedstudio.com,
read with curl) or from the Grove System page for the socket order. Where the wiki gives no board size, the outline is
marked approximate in model_notes. Where the wiki gives no I2C address, the scan sketch has no expected value.

    python tools/gen/batch_seeed_10.py      (from the repo root; writes components/<id>/)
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


def gsys():
    return S("Seeed wiki: Grove System", WIKI + "Grove_System/",
             "Grove socket order: pin 1 yellow, pin 2 white, pin 3 red VCC, pin 4 black GND; I2C modules: SCL yellow, SDA white")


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
    """A library-free I2C scan. expect is the 7-bit address as text (e.g. '0x40') or None."""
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
            P_("SDA", "SDA", "io", "I2C data (white lead in the wiki's Grove socket order). Connect to the board's SDA pin."),
            P_("SCL", "SCL", "io", "I2C clock (yellow lead in the wiki's Grove socket order). Connect to the board's SCL pin.")]


I2C_WIRING = [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SDA", "SDA"), UNO_W("SCL", "SCL")]




# ---------------------------------------------------------------- 11. Grove capacitive touch slide (CY8C4014LQI)
module_entry(
    "seeed-grove-capacitive-slide", name="Grove capacitive touch slide sensor (CY8C4014LQI)", category="sensor",
    summary="A capacitive slide strip on a Grove board. A finger's position along the strip is read over I2C at address 0x08.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki Specification table)"],
           ["Operating ambient temperature", "-40 °C to +85 °C (wiki Specification table)"],
           ["Operating junction temperature", "-40 °C to +100 °C (wiki Specification table)"],
           ["Default I2C address", "0x08 (wiki Specification table)"],
           ["Size", "L 60 mm x W 20 mm x H 6 mm (wiki Specification table)"],
           ["Weight", "8 g (wiki Specification table)"],
           ["Chip input voltage", "1.71 V to 5.5 V (wiki: CY8C4014LQI)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V / 5 V (wiki Specification table)."),
    parts_=[part("cy8c4014", "CY8C4014LQI touch controller", "CY8C4014LQI capacitive touch controller on a Grove slide board (wiki name).")],
    gotchas=["The wiki gives 0x08 as the default I2C address. Check the scan first.",
             "The chip accepts 1.71 to 5.5 V (wiki), so the module runs on 3.3 V or 5 V. Use the 5 V pin on a 5 V Uno.",
             "The slide responds to touch, not pressure. Keep the surface clean and dry, or readings drift."],
    notes="The wiki gives size L 60 mm x W 20 mm x H 6 mm, so the board outline is 60 x 20 mm. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Capacitive_Touch_Slide_Sensor-CY8C4014LQI", "operating voltage 3.3V / 5V; -40 to 85 °C; junction -40 to 100 °C; I2C default address 0x08; size 60 x 20 x 6 mm; weight 8 g; CY8C4014LQI input voltage 1.71-5.5 V"), gsys()],
    build=grove_build("Seeed Grove capacitive touch slide sensor (CY8C4014LQI).", 60.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("slide_chip", 5.0, 5.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.box("slide_strip", 44.0, 10.0, 1.0, 6, 3, BT + 1.0, P["tin"], 0.3)',
                            'kit.part_anchor("cy8c4014", 0, 4, BT + 2.0)']),
    code_title="Scan the CY8C4014 slide on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_slide_cy8c4014",
    sketch=scan_sketch("Grove capacitive touch slide sensor (CY8C4014LQI)", "0x08", "The wiki gives 0x08 default."))


# ---------------------------------------------------------------- 12. Grove 12-key capacitive touch (MPR121, V2)
module_entry(
    "seeed-grove-mpr121", name="Grove 12-key capacitive I2C touch sensor V2 (MPR121)", category="sensor",
    summary="A 12-channel capacitive touch controller on a Grove board. It detects touch and proximity over I2C, with an address set by a hardware pad.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki Specification table)"],
           ["Operating temperature", "-40 °C to +85 °C (wiki Specification table)"],
           ["Storage temperature", "-40 °C to +125 °C (wiki Specification table)"],
           ["Capacitance range", "10 pF to over 2000 pF (wiki Specification table)"],
           ["Resolution", "0.01 pF (wiki Specification table)"],
           ["Electrodes", "12 (wiki Features)"],
           ["I2C address", "hardware configurable, 0x5B to 0x5D (wiki Features)"],
           ["GPIO source / sink current per pin", "12 mA / 1.2 mA (wiki Specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V / 5 V (wiki Specification table)."),
    parts_=[part("mpr121", "MPR121 touch controller", "MPR121 capacitive touch controller on a Grove board (wiki: Freescale MPR121).")],
    gotchas=["The wiki says the I2C address is hardware configurable, from 0x5B to 0x5D. Scan to see which one your board uses.",
             "The 12 electrode inputs (CH0 to CH11) are on the wiki's pin map, not on the Grove socket. This model shows only the Grove socket.",
             "The wiki gives an IRQ output for electrode changes. It is not wired in this model."],
    notes="The wiki gives no board size, so the 20 x 40 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-12_Key_Capacitive_I2C_Touch_Sensor_V2-MPR121", "operating voltage 3.3V / 5V; -40 to 85 °C; storage -40 to 125 °C; 10 pF to over 2000 pF; 0.01 pF resolution; 12 electrodes; GPIO 12 mA source / 1.2 mA sink; I2C address hardware configurable from 0X5B to 0X5D; IRQ output; pin map CH0-CH11"), gsys()],
    build=grove_build("Seeed Grove 12-key capacitive I2C touch sensor V2 (MPR121).", 20.0, 40.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("mpr_chip", 5.0, 5.0, 1.0, 0, 8, BT, P["ic"], 0.1)',
                            'kit.box("mpr_pad_a", 3.0, 3.0, 0.4, -5, 16, BT, P["gold"], 0.1)',
                            'kit.part_anchor("mpr121", 0, 8, BT + 1.0)']),
    code_title="Scan the MPR121 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_mpr121",
    sketch=scan_sketch("Grove 12-key capacitive I2C touch sensor V2 (MPR121)", None,
                       "The wiki gives the address range 0x5B to 0x5D and no default."))


# ---------------------------------------------------------------- 13. Grove 5-way switch (I2C 0x03)
module_entry(
    "seeed-grove-5-way-switch", name="Grove 5-way switch", category="sensor",
    summary="A five-direction switch on a Grove board (four directions and a centre press). It reports its state over I2C at address 0x03.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki Specification table)"],
           ["Default I2C address", "0x03 (wiki Specification table)"],
           ["Size", "L 40 mm x W 20 mm x H 10 mm (wiki Specification table)"],
           ["Weight", "4.1 g (wiki Specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V / 5 V (wiki Specification table)."),
    parts_=[part("5way", "5-way switch", "Five-direction switch on a Grove board (wiki: 5 way individual switch).")],
    gotchas=["The wiki gives 0x03 as the default I2C address. Check the scan first.",
             "The wiki's applications list is game control and multifunction control. Each direction is a separate switch.",
             "The wiki's table gives 40 x 20 x 10 mm. The outline here is the board only, not the cap."],
    notes="The wiki gives size L 40 mm x W 20 mm x H 10 mm, so the board outline is 40 x 20 mm. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-5-Way_Switch", "5 way individual switch; operating voltage 3.3V / 5V; I2C default address 0x03; size 40 x 20 x 10 mm; weight 4.1 g"), gsys()],
    build=grove_build("Seeed Grove 5-way switch.", 40.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("5way_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.box("5way_cap", 12.0, 12.0, 4.0, 0, 4, BT + 1.0, P["plastic"], 0.8)',
                            'kit.part_anchor("5way", 0, 4, BT + 5.0)']),
    code_title="Scan the 5-way switch on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_5way",
    sketch=scan_sketch("Grove 5-way switch", "0x03", "The wiki gives 0x03 default."))


# ---------------------------------------------------------------- 14. Grove I2C ADC (ADC121C021, 12-bit)
module_entry(
    "seeed-grove-i2c-adc", name="Grove I2C ADC (12-bit, ADC121C021)", category="module",
    summary="A 12-bit I2C analog-to-digital converter on a Grove board. It improves readings from analog sensors, and its address can be changed so several can share a bus.",
    interfaces=["I2C"],
    specs=[["Working voltage", "5.0 VDC (wiki Specifications table)"],
           ["Resolution", "12 bit (wiki Specifications table)"],
           ["Sample rate", "188.9 ksps (wiki Specifications table)"],
           ["Dimension", "40 x 20 mm (wiki Specifications table)"],
           ["Chip", "ADC121C021 (wiki overview)"]],
    pins=i2c_pins(5.0, 5.0, "Working voltage 5.0 VDC (wiki Specifications table)."),
    parts_=[part("adc121c021", "ADC121C021 ADC", "ADC121C021 12-bit I2C analog-to-digital converter on a Grove board (wiki name).")],
    gotchas=["The wiki gives 5.0 VDC as the working voltage. Power it from the Uno's 5V pin.",
             "The wiki says the address can be changed, so up to nine can share one bus. Read the address table before you wire two.",
             "The wiki gives 12-bit resolution. The ADC's reference is the supply, so use the reference voltage in your math."],
    notes="The wiki gives dimension 40 x 20 mm. Pin order follows the Grove socket order on the Grove System page. The wiki gives no default I2C address, so the scan has no expected value.",
    sources=[src("Grove-I2C_ADC", "based on ADC121C021; 12-bit precision ADC; working voltage 5.0 VDC; resolution 12 bit; sample rate 188.9 ksps; dimension 40X20 mm; changeable I2C address"), gsys()],
    build=grove_build("Seeed Grove I2C ADC (ADC121C021).", 40.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("adc_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("adc121c021", 0, 4, BT + 1.0)']),
    code_title="Scan the ADC121C021 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_adc121c021",
    sketch=scan_sketch("Grove I2C ADC (ADC121C021)", None, "The wiki gives no default address (the address can be changed)."))


# ---------------------------------------------------------------- 15. Grove 0.54 inch quad alphanumeric display (HT16K33)
module_entry(
    "seeed-grove-quad-alphanumeric-054", name="Grove 0.54 inch red quad alphanumeric display", category="display",
    summary="A four-character red 14-segment display on a Grove board, driven by an HT16K33 over I2C at address 0x71 by default.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3 V / 5 V (wiki Specification table)"],
           ["Operating ambient temperature", "-30 °C to 85 °C (wiki Specification table)"],
           ["LED display", "JM-S05442ASR-001 (wiki Specification table)"],
           ["LED controller driver", "HT16K33 (wiki Specification table)"],
           ["LED height", "0.54 inch (wiki Specification table)"],
           ["LED segments", "14 (wiki Specification table)"],
           ["Brightness", "30 mcd ultra-high brightness (wiki Specification table)"],
           ["I2C address", "0x71 default, selectable (wiki Specification table)"],
           ["Size", "40 x 60 mm (wiki Specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Supply voltage 3.3 V / 5 V (wiki Specification table)."),
    parts_=[part("ht16k33", "HT16K33 display driver", "HT16K33 LED controller driver (wiki name) on the quad display board."),
            part("quad_display", "Quad 14-segment display", "Four-character red 0.54 inch alphanumeric display (wiki: JM-S05442ASR-001).")],
    gotchas=["The wiki gives 0x71 as the default I2C address, and it is selectable. Check the scan first.",
             "The wiki calls the display a cathode display. Its segments are driven by the HT16K33 on the same board.",
             "The wiki's table gives 30 mcd brightness. Dim the display in code for long runs to limit heat and power."],
    notes="The wiki gives size 40 x 60 mm, so the outline is 40 x 60 mm. The display window is drawn as an approximate block. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-0.54_inch_Red_Quad_Alphanumeric_Display", "supply 3.3V / 5V; -30 to 85 °C; JM-S05442ASR-001; HT16K33; 0.54 inch; 14 segments; 30 mcd; I2C 0x71 default; 40 * 60 mm; cathode display"), gsys()],
    build=grove_build("Seeed Grove 0.54 inch red quad alphanumeric display (HT16K33).", 40.0, 60.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("disp_window", 34.0, 16.0, 3.0, 0, 14, BT, P["ic"], 0.3)',
                            'kit.box("ht_chip", 4.0, 4.0, 1.0, 0, 6, BT, P["ic"], 0.1)',
                            'kit.part_anchor("quad_display", 0, 14, BT + 3.0)',
                            'kit.part_anchor("ht16k33", 0, 6, BT + 1.0)']),
    code_title="Scan the HT16K33 display on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_quad_054",
    sketch=scan_sketch("Grove 0.54 inch quad alphanumeric display (HT16K33)", "0x71", "The wiki gives 0x71 default."))


# ---------------------------------------------------------------- 16. Grove 0.66 inch OLED (SSD1306, 64 x 48)
module_entry(
    "seeed-grove-oled-066", name="Grove OLED display 0.66 inch (SSD1306, 64 x 48)", category="display",
    summary="A small monochrome OLED on a Grove board, 64 by 48 pixels, driven over I2C by an SSD1306.",
    interfaces=["I2C"],
    specs=[["Input voltage", "3.3 V / 5 V (wiki Specification table)"],
           ["Pixels", "64 x 48 (wiki Specification table)"],
           ["Temperature range", "-40 °C to +85 °C (wiki Specification table)"],
           ["Interface", "I2C (wiki Specification table)"],
           ["Output voltage", "0 to 2.3 V (wiki Specification table)"]],
    pins=i2c_pins(3.3, 5.0, "Input voltage 3.3 V / 5 V (wiki Specification table)."),
    parts_=[part("oled066", "0.66 inch OLED", "0.66 inch monochrome OLED, 64 x 48 pixels, SSD1306 controller (wiki name).")],
    gotchas=["The wiki gives 3.3 V / 5 V input and I2C interface. Keep SDA and SCL on the Uno's I2C pins.",
             "The screen is 64 x 48 pixels. Code written for 128 x 64 panels will not fit it; set the size in the driver.",
             "The wiki gives no I2C address, so run a scan before you write code."],
    notes="The wiki gives no board size, so the 20 x 40 mm outline is approximate. The display window is drawn as an approximate block. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-OLED-Display-0.66-SSD1306_v1.0", "input voltage 3.3V / 5V; pixels 64 x 48; -40 to 85 °C; interface I2C; output voltage 0 to 2.3 V; SSD1306 driver in the wiki name"), gsys()],
    build=grove_build("Seeed Grove OLED 0.66 inch (SSD1306, 64 x 48).", 20.0, 40.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("oled_glass", 14.0, 11.0, 1.2, 0, 12, BT, P["crystal"], 0.3)',
                            'kit.box("oled_driver", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("oled066", 0, 12, BT + 1.2)']),
    code_title="Scan the SSD1306 OLED on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_oled_066",
    sketch=scan_sketch("Grove OLED 0.66 inch (SSD1306)", None, "The wiki gives no I2C address, so the scan lists whatever answers."))


# ---------------------------------------------------------------- 17. Grove barometer (SPA06-003, 40 x 20 mm)
module_entry(
    "seeed-grove-spa06", name="Grove barometer (SPA06-003)", category="sensor",
    summary="A Grove barometer with an SPA06-003 that reads pressure and temperature over I2C. Its address is 0x77, or 0x76 on the wiki's second address.",
    interfaces=["I2C", "SPI"],
    specs=[["Supply voltage", "3.3 V (wiki specification table)"],
           ["Interface", "I2C and SPI (wiki specification table); I2C is the default solder bridge"],
           ["I2C address", "0x77 default, 0x76 (wiki specification table)"],
           ["Barometric pressure range", "300 to 1100 hPa (wiki specification table)"],
           ["Absolute accuracy", "±0.3 hPa (wiki specification table)"],
           ["Temperature range", "-40 °C to +85 °C (wiki specification table)"],
           ["Temperature accuracy", "±1 °C (wiki specification table)"],
           ["Dimensions", "40 mm x 20 mm x 6.5 mm (wiki specification table)"]],
    pins=i2c_pins(3.3, 3.3, "Supply voltage 3.3 V (wiki specification table)."),
    parts_=[part("spa06", "SPA06-003 pressure sensor", "SPA06-003 pressure and temperature sensor on a Grove board (wiki name).")],
    gotchas=["The supply is 3.3 V only (wiki). Power it from the Uno's 3V3 pin, not 5V. Its SDA and SCL are 3.3 V logic: the wiring here leaves them unconnected, because the Uno's I2C pins run at 5 V and need a level shifter.",
             "Interface is set by solder pads: the I2C bridge is closed by default, and SPI needs the bridge cut (wiki). This model is I2C.",
             "The wiki gives 0x77 as the default address and 0x76 as the other. Check the scan before you write code."],
    notes="The wiki gives dimensions 40 mm x 20 mm x 6.5 mm, so the outline is 40 x 20 mm. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("grove_barometer_sensor_spa06_003", "supply voltage 3.3V; interface I2C and SPI with solder pads, I2C default; I2C address 0x77 default, 0x76; 300~1100 hPa; ±0.3 hPa absolute accuracy; -40 to +85 °C; ±1 °C; dimensions 40mm x 20mm x 6.5mm"), gsys()],
    build=grove_build("Seeed Grove barometer (SPA06-003).", 40.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("spa_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("spa06", 0, 4, BT + 1.0)']),
    code_title="Scan the SPA06-003 on the I2C bus", libraries=[],
    wiring=[UNO_W("VCC", "3V3"), UNO_W("GND", "GND_1")],
    sketch_name="scan_spa06",
    sketch=scan_sketch("Grove barometer (SPA06-003)", "0x77", "The wiki gives 0x77 default (0x76 is the other address).").replace(
        "VCC -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL (the Uno's I2C pins).",
        "VCC -> 3V3, GND -> GND. This part is 3.3 V only: SDA and SCL need a level shifter to the Uno's 5 V I2C pins."))


# ---------------------------------------------------------------- 18. Grove 3-axis digital accelerometer (+/-400 g, H3LIS331DL)
module_entry(
    "seeed-grove-h3lis331dl", name="Grove 3-axis digital accelerometer (±400 g, H3LIS331DL)", category="sensor",
    summary="A high-g 3-axis accelerometer on a Grove board that reports acceleration over I2C. It is meant for shock and impact readings, not fine tilt.",
    interfaces=["I2C"],
    specs=[["Power supply", "DC 3.3 V to 5 V (wiki Features)"],
           ["Measurement range", "±400 g (wiki page title)"],
           ["Interface", "I2C digital output (wiki Features)"],
           ["Package", "3 x 3 x 1 mm TFLGA on the sensor (wiki Features)"],
           ["Chip", "H3LIS331DL (wiki overview)"]],
    pins=i2c_pins(3.3, 5.0, "Power supply DC 3.3 V to 5 V (wiki Features)."),
    parts_=[part("h3lis331dl", "H3LIS331DL accelerometer", "H3LIS331DL 3-axis high-g accelerometer on a Grove board (wiki name).")],
    gotchas=["The wiki includes a demo sketch that adjusts the raw data for offsets. Run that calibration before you trust the readings.",
             "At ±400 g the resolution is coarse near rest. Use a low-range accelerometer for tilt.",
             "The wiki gives no I2C address, so run a scan before you write code."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-3-Axis_Digital_Accelerometer-400g", "H3LIS331DL 3-axis linear accelerometer with I2C digital output; wide power range DC3.3V to 5V; 3x3x1mm TFLGA; digital accelerometer ±400g library; adjustment demo"), gsys()],
    build=grove_build("Seeed Grove 3-axis digital accelerometer (H3LIS331DL, ±400 g).", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("h3_chip", 3.0, 3.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("h3lis331dl", 0, 4, BT + 1.0)']),
    code_title="Scan the H3LIS331DL on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_h3lis331dl",
    sketch=scan_sketch("Grove 3-axis digital accelerometer (H3LIS331DL)", None, "The wiki gives no I2C address."))


# ---------------------------------------------------------------- 19. Grove 6-axis accelerometer and compass V2
module_entry(
    "seeed-grove-6-axis-accel-compass-v2", name="Grove 6-axis accelerometer and compass V2", category="sensor",
    summary="A 6-axis accelerometer and compass on a Grove board. It runs at 5 V and answers over I2C at 0x1E, or at 0x1D.",
    interfaces=["I2C", "SPI"],
    specs=[["Input voltage", "5 V (wiki specification table)"],
           ["I2C address", "0x1E default, or 0x1D (wiki specification table)"],
           ["Interfaces", "I2C, with a selectable SPI interface (wiki specification table)"],
           ["Interrupt generators", "2 independent programmable (wiki specification table)"]],
    pins=i2c_pins(5.0, 5.0, "Input voltage 5 V (wiki specification table)."),
    parts_=[part("accel_compass", "6-axis accelerometer and compass", "6-axis accelerometer and compass V2 on a Grove board (wiki name).")],
    gotchas=["The wiki gives 0x1E as the default I2C address and 0x1D as the other. Check the scan first.",
             "The wiki gives 5 V as the input voltage. This module is not listed for 3.3 V.",
             "The wiki gives two interrupt generators. Their pins are not on the Grove socket, so they are not modelled."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-6-Axis_AccelerometerAndCompass_V2.0", "input voltage 5V; I2C interface and selectable SPI interface; I2C address 0x1E default or 0x1D; two independent programmable interrupt generators"), gsys()],
    build=grove_build("Seeed Grove 6-axis accelerometer and compass V2.", 20.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("ac6_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("accel_compass", 0, 4, BT + 1.0)']),
    code_title="Scan the 6-axis accelerometer and compass on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_6axis_v2",
    sketch=scan_sketch("Grove 6-axis accelerometer and compass V2", "0x1E", "The wiki gives 0x1E default (0x1D the other)."))


# ---------------------------------------------------------------- 20. Grove mini track ball (I2C)
module_entry(
    "seeed-grove-mini-track-ball", name="Grove mini track ball", category="sensor",
    summary="A small track ball with a click button on a Grove board. It is an I2C input for gamepads, toys and haptic controllers.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V to 5.5 V, typical 5 V (wiki Parameter table)"],
           ["Operating current", "28 mA, maximum 40 mA (wiki Parameter table)"],
           ["Operating temperature", "-25 °C to 75 °C (wiki Parameter table)"],
           ["MCU frequency", "64 MHz (wiki Parameter table)"],
           ["MCU", "STM32F103C8T6 (wiki overview)"],
           ["Interface", "Grove, used on the I2C port (wiki Step 2)"]],
    pins=i2c_pins(3.3, 5.5, "Operating voltage 3.3 V to 5.5 V, typical 5 V (wiki Parameter table)."),
    parts_=[part("track_ball", "Track ball", "Track ball with a click button on a Grove board, driven by an STM32F103C8T6 (wiki name).")],
    gotchas=["The wiki says to connect the module to the I2C port of the board. It is not an analog or digital module.",
             "The module draws up to 40 mA (wiki). Check your Uno's 5V budget if you power several modules from it.",
             "The wiki's example code uses a register map for its I2C address. Read the wiki's code before you change the address."],
    notes="The wiki gives no board size, so the 40 x 40 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Mini_Track_Ball", "operating voltage 3.3V~5.5V (typical at 5V); operating current 28 mA, maximum 40 mA; -25 to 75 °C; MCU frequency 64 MHz; STM32F103C8T6; connect to I2C port"), gsys()],
    build=grove_build("Seeed Grove mini track ball.", 40.0, 40.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("ball_housing", 24.0, 24.0, 6.0, 0, 6, BT, P["plastic"], 0.8)',
                            'kit.box("ball_chip", 5.0, 5.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("track_ball", 0, 6, BT + 6.0)']),
    code_title="Scan the mini track ball on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_track_ball",
    sketch=scan_sketch("Grove mini track ball", None, "The wiki gives no default address in its parameter table."))
