"""Batch: Seeed Grove modules (part 14): LED stick, relays, buzzer, speaker, keycap, ADXL357, distance, I2C hub and encoder.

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




# ---------------------------------------------------------------- 1. Grove RGB LED stick (10 x WS2813 Mini)
module_entry(
    "seeed-grove-rgb-led-stick-ws2813", name="Grove RGB LED stick (10 x WS2813 Mini)", category="output",
    summary="A strip of ten addressable RGB LEDs on a Grove board. Each LED has its own WS2813 driver, and the whole stick is chained from one data line on D6 in the wiki.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki Specification table)"],
           ["Operating temperature", "-25 °C to +85 °C (wiki Specification table)"],
           ["LED driver", "WS2813B IC, 3535 LED (wiki Features)"],
           ["Gray levels", "256 per colour, 16,777,216 colours (wiki Features)"],
           ["Refresh frequency", "2 kHz (wiki Features)"],
           ["Data", "one signal line, serial cascade (wiki Features)"],
           ["Wiring (wiki table)", "GND black, 5V or 3.3V red VCC, NC white, D6 yellow SIG"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Supply 3.3 V or 5 V (wiki Specification table and wiring table).", accepts=[3.3, 5.0]),
          P_("NC", "NC", "nc", "No connection (white lead, per the wiki's wiring table)."),
          P_("SIG", "SIG", "io", "Serial data in (yellow lead). The wiki's wiring table puts it on D6.")],
    parts_=[part("ws2813_stick", "WS2813 mini LED stick", "Ten WS2813 Mini addressable RGB LEDs on a Grove stick (wiki name).")],
    gotchas=["The wiki says that on an Arduino UNO the supply should come from a DC power supply, because the ripple on VCC can exceed 100 mV. Use a DC supply for a long chain.",
             "The wiki's wiring table uses D6 for SIG. Keep the data line on D6 in the sketch, or change the pin in both places.",
             "The wiki says the reshaping circuit keeps the rest of the stick working if one LED fails, unless two or more adjacent LEDs are broken."],
    notes="The wiki gives no board size, so the outline is approximate (40 x 20 mm). The ten LEDs are drawn as an approximate row. Pin order follows the stick's own wiring table on its wiki page (GND black, VCC red, NC white, SIG yellow), not the generic Grove order.",
    sources=[src("Grove-RGB_LED_Stick-10-WS2813_Mini", "WS2813B IC; gray levels 256; refresh frequency 2KHz; serial cascade interface on one signal line; Operating Voltage 3.3V / 5V; operating temperature -25 to +85 °C; wiring table GND black, 5V or 3.3V red VCC, No connection white NC, D6 yellow SIG; UNO recommended DC power supply, ripple ≤100 mV")],
    build=grove_build("Seeed Grove RGB LED stick (10 x WS2813 Mini).", 40.0, 20.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("stick_board", 36.0, 6.0, 1.0, 0, 6, BT, P["pcb"], 0.1)',
                            'kit.box("stick_led_1", 2.0, 2.0, 1.0, -8, 6, BT + 1.0, P["white"], 0.2)',
                            'kit.box("stick_led_2", 2.0, 2.0, 1.0, -4, 6, BT + 1.0, P["white"], 0.2)',
                            'kit.box("stick_led_3", 2.0, 2.0, 1.0, 0, 6, BT + 1.0, P["white"], 0.2)',
                            'kit.box("stick_led_4", 2.0, 2.0, 1.0, 4, 6, BT + 1.0, P["white"], 0.2)',
                            'kit.box("stick_led_5", 2.0, 2.0, 1.0, 8, 6, BT + 1.0, P["white"], 0.2)',
                            'kit.part_anchor("ws2813_stick", 0, 6, BT + 2.0)']),
    code_title="Light the RGB stick on D6 with FastLED", libraries=["FastLED"],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D6")],
    sketch_name="rgb_stick_d6",
    sketch="""
// Light the Grove RGB LED stick (10 x WS2813 Mini) on D6. The wiki's wiring table puts the data line on D6.
// The wiki: serial cascade, one signal line, 256 gray levels per colour, refresh 2 kHz.
// Wiring: VCC -> 5V (or a DC supply: the wiki recommends one on an UNO), GND -> GND, SIG -> D6.
#include <FastLED.h>

const int LED_COUNT = 10;
const int DATA_PIN = 6;
CRGB leds[LED_COUNT];

void setup() {
  FastLED.addLeds<WS2812B, DATA_PIN, GRB>(leds, LED_COUNT);
  FastLED.setBrightness(40);
}

void loop() {
  for (int i = 0; i < LED_COUNT; i++) {
    leds[i] = CRGB::Black;
    leds[i].r = 255;
    FastLED.show();
    delay(150);
  }
  for (int i = 0; i < LED_COUNT; i++) {
    leds[i] = CRGB::Black;
  }
  FastLED.show();
  delay(300);
}
""")


# ---------------------------------------------------------------- 2. Grove 30 A SPDT relay (D4)
module_entry(
    "seeed-grove-spdt-relay-30a", name="Grove SPDT relay (30 A)", category="output",
    summary="A single-pole double-throw relay on a Grove board with a 30 A contact rating, switched by a digital line on D4 in the wiki.",
    interfaces=["Digital"],
    specs=[["Working voltage", "4.75 to 5.25 VDC, 5.0 V typical (wiki Specification table)"],
           ["Current", "185 mA typical (wiki Specification table)"],
           ["Pull-in voltage (max)", "3.75 V (wiki Specification table)"],
           ["Operation time (max)", "15 ms (wiki Specification table)"],
           ["Release time (max)", "10 ms (wiki Specification table)"],
           ["Operating ambient temperature", "-25 °C to 70 °C (wiki Specification table)"],
           ["Contacts", "COM, NC and NO terminals; normally closed (wiki overview)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Working voltage 4.75 to 5.25 VDC (wiki Specification table).", accepts=[4.75, 5.25]),
          P_("NC_W", "NC (white)", "nc", "Not connected (white lead, not used by the wiki's wiring)."),
          P_("SIG", "SIG", "io", "Coil control (yellow lead), connected to digital port D4 in the wiki."),
          P_("COM", "COM", "lead", "Common contact terminal (screw terminal)."),
          P_("NC", "NC", "lead", "Normally closed contact terminal (screw terminal). Continuous with COM when the coil is at rest."),
          P_("NO", "NO", "lead", "Normally open contact terminal (screw terminal). Continuous with COM when the coil is energised.")],
    parts_=[part("spdt_30a", "30 A SPDT relay", "Single-pole double-throw relay with a 30 A rating on a Grove board (wiki name).")],
    gotchas=["The wiki says connect it to digital port D4. The relay coil draws 185 mA (typical), so drive it through the Grove port, not from a pin with a weak output.",
             "The wiki's contact rating is 30 A. Mains voltage on the screw terminals must be wired by someone who knows mains safety.",
             "At rest COM is connected to NC; when the coil is energised COM connects to NO (wiki). Pick the terminal that matches the fail-safe you want."],
    notes="The wiki gives no board size, so the 40 x 40 mm outline is approximate. The relay body and terminals are drawn as approximate blocks. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-SPDT_Relay_30A", "SPDT relay 30A: coil, 1 common terminal, 1 normally closed and 1 normally open terminal; working voltage 4.75 / 5.0 / 5.25 VDC; current 185 mA; pull-in 3.75 V max; operation 15 ms max; release 10 ms max; operating -25 to 70 °C; connect the Grove SPDT Relay to digital port D4"), gsys()],
    build=grove_build("Seeed Grove SPDT relay (30 A).", 40.0, 40.0, "blue", ["GND", "VCC", "NC_W", "SIG"],
                      body=['kit.box("relay30_body", 24.0, 20.0, 18.0, 0, 6, BT, P["red"], 0.6)',
                            'kit.box("relay30_cap", 24.0, 20.0, 3.0, 0, 6, BT + 18.0, P["plastic"], 0.6)',
                            'kit.pin_anchor("COM", -10, 18, BT + 2.0)',
                            'kit.pin_anchor("NC", 0, 18, BT + 2.0)',
                            'kit.pin_anchor("NO", 10, 18, BT + 2.0)',
                            'kit.part_anchor("spdt_30a", 0, 6, BT + 21.0)']),
    code_title="Switch the 30 A relay on D4", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D4")],
    sketch_name="switch_spdt_30a_d4",
    sketch="""
// Switch the Grove SPDT relay (30 A) on D4. The wiki: connect the relay to digital port D4.
// At rest COM connects to NC; when the coil is energised COM connects to NO (wiki).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D4. Mains on the screw terminals needs a qualified electrician.
const int RELAY_PIN = 4;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH);
  delay(2000);
  digitalWrite(RELAY_PIN, LOW);
  delay(2000);
}
""")


# ---------------------------------------------------------------- 3. Grove 2-channel SPDT relay (SIG1 and SIG2)
module_entry(
    "seeed-grove-2-channel-spdt-relay", name="Grove 2-channel SPDT relay", category="output",
    summary="Two independent SPDT relays on one Grove board. Each channel has its own control line, SIG1 and SIG2, and its own COM, NO and NC screw terminals.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "5 V (wiki Specification table)"],
           ["Nominal coil current", "89.3 mA (wiki Specification table)"],
           ["TUV load", "10 A 250 VAC / 10 A 30 VDC (wiki Specification table)"],
           ["UL load", "10 A 125 VAC / 10 A 28 VDC (wiki Specification table)"],
           ["Maximum allowable voltage", "250 VAC / 110 VDC (wiki Specification table)"],
           ["Power consumption", "about 0.45 W (wiki Specification table)"],
           ["Contact resistance", "100 mΩ maximum (wiki Specification table)"],
           ["Input interface", "digital, SIG1 and SIG2 (wiki Specification table)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Operating voltage 5 V (wiki Specification table).", accepts=[5.0, 5.0]),
          P_("SIG2", "SIG2 (white)", "io", "Control line for channel 2 (white lead)."),
          P_("SIG1", "SIG1 (yellow)", "io", "Control line for channel 1 (yellow lead)."),
          P_("COM1", "COM1", "lead", "Channel 1 common screw terminal."),
          P_("NO1", "NO1", "lead", "Channel 1 normally open screw terminal."),
          P_("NC1", "NC1", "lead", "Channel 1 normally closed screw terminal."),
          P_("COM2", "COM2", "lead", "Channel 2 common screw terminal."),
          P_("NO2", "NO2", "lead", "Channel 2 normally open screw terminal."),
          P_("NC2", "NC2", "lead", "Channel 2 normally closed screw terminal.")],
    parts_=[part("spdt2", "2-channel SPDT relay", "Two SPDT relays on a Grove board with SIG1 and SIG2 control lines (wiki name).")],
    gotchas=["The wiki says each channel is controlled by its own SIG line. Channel 1 is SIG1; channel 2 is SIG2.",
             "The wiki's load ratings are for mains-level loads (250 VAC). Do not switch mains without a qualified person.",
             "The wiki gives the coil current as 89.3 mA. Two coils together draw about 180 mA on the 5 V supply."],
    notes="The wiki gives no board size, so the 60 x 40 mm outline is approximate. The screw terminals and relay bodies are drawn as approximate blocks. Pin order follows the Grove socket order on the Grove System page (yellow SIG1, white SIG2).",
    sources=[src("Grove-2-Channel_SPDT_Relay", "two SPDT switches controlled separately by SIG1 and SIG2; operating voltage 5V; nominal coil current 89.3mA; TUV load 10A 250VAC / 10A 30VDC; UL 10A 125VAC / 10A 28VDC; max allowable 250VAC/110VDC; power about 0.45W; contact resistance 100mΩ max; COM1 to NO1 when the coil is closed; output port screw terminal"), gsys()],
    build=grove_build("Seeed Grove 2-channel SPDT relay.", 60.0, 40.0, "green", ["GND", "VCC", "SIG2", "SIG1"],
                      body=['kit.box("relay2_body_a", 18.0, 18.0, 16.0, -12, 8, BT, P["red"], 0.6)',
                            'kit.box("relay2_body_b", 18.0, 18.0, 16.0, 12, 8, BT, P["red"], 0.6)',
                            'kit.pin_anchor("COM1", -16, 22, BT + 2.0)',
                            'kit.pin_anchor("NO1", -12, 22, BT + 2.0)',
                            'kit.pin_anchor("NC1", -8, 22, BT + 2.0)',
                            'kit.pin_anchor("COM2", 8, 22, BT + 2.0)',
                            'kit.pin_anchor("NO2", 12, 22, BT + 2.0)',
                            'kit.pin_anchor("NC2", 16, 22, BT + 2.0)',
                            'kit.part_anchor("spdt2", 0, 8, BT + 17.0)']),
    code_title="Toggle both relay channels on D2 and D3", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG1", "D2"), UNO_W("SIG2", "D3")],
    sketch_name="toggle_2ch_relay",
    sketch="""
// Toggle the two channels of the Grove 2-channel SPDT relay. SIG1 is on D2 (yellow), SIG2 on D3 (white).
// The wiki: each channel is controlled separately by its own SIG line; the coil draws about 89 mA per channel.
// Wiring: VCC -> 5V, GND -> GND, SIG1 -> D2, SIG2 -> D3. Mains on the screw terminals needs a qualified electrician.
const int SIG1_PIN = 2;
const int SIG2_PIN = 3;

void setup() {
  pinMode(SIG1_PIN, OUTPUT);
  pinMode(SIG2_PIN, OUTPUT);
  digitalWrite(SIG1_PIN, LOW);
  digitalWrite(SIG2_PIN, LOW);
}

void loop() {
  digitalWrite(SIG1_PIN, HIGH);
  delay(1000);
  digitalWrite(SIG2_PIN, HIGH);
  delay(1000);
  digitalWrite(SIG1_PIN, LOW);
  delay(1000);
  digitalWrite(SIG2_PIN, LOW);
  delay(1000);
}
""")


# ---------------------------------------------------------------- 4. Grove passive buzzer (PWM tone, D5)
module_entry(
    "seeed-grove-passive-buzzer", name="Grove passive buzzer", category="output",
    summary="A passive piezo buzzer on a Grove module. It needs a tone signal rather than a DC level, so the Uno makes its sound with tone() or PWM on D5 in the wiki's sketch.",
    interfaces=["Digital", "PWM"],
    specs=[["Voltage range", "3 V to 5 V (wiki Specification table)"],
           ["Resonant frequency", "2700 Hz (wiki Specification table)"],
           ["Sound output", "more than 80 dB (wiki Specification table)"],
           ["Working temperature", "-20 °C to 70 °C (wiki Specification table)"],
           ["Dimensions", "20 mm x 20 mm x 10 mm (wiki Specification table)"],
           ["Weight", "3 g (wiki Specification table)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Voltage 3 V to 5 V (wiki Specification table).", accepts=[3.0, 5.0]),
          P_("NC", "NC", "nc", "Not connected (white lead)."),
          P_("SIG", "SIG", "io", "Tone input (yellow lead). The wiki's sketch uses pin 5 for the buzzer.")],
    parts_=[part("passive_buzzer", "Passive buzzer", "Passive piezo buzzer on a Grove module, tuned to 2700 Hz (wiki name).")],
    gotchas=["A passive buzzer needs a tone. A steady HIGH makes no sound; use tone() or a PWM signal, as the wiki's sketch does.",
             "The resonant frequency is 2700 Hz (wiki). Other pitches sound quieter.",
             "The wiki's sketch connects the buzzer to pin 5, so D5 is used here."],
    notes="The wiki gives dimensions 20 mm x 20 mm x 10 mm, so the outline is 20 x 20 mm. The passive buzzer is distinct from the piezo buzzer module on the site. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Passive-Buzzer", "passive tunable buzzer; voltage range 3V–5V; resonant frequency 2700 Hz; sound output > 80dB; working temperature -20 to 70 °C; dimensions 20mm 20mm 10mm; weight 3g; buzzer connect with pin 5 in the sketch"), gsys()],
    build=grove_build("Seeed Grove passive buzzer.", 20.0, 20.0, "blue", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("buzz_body", 12.0, 12.0, 6.0, 0, 6, BT, P["steel"], 0.8)',
                            'kit.box("buzz_hole", 6.0, 6.0, 0.6, 0, 6, BT + 6.0, P["mesh"], 0.2)',
                            'kit.part_anchor("passive_buzzer", 0, 6, BT + 6.6)']),
    code_title="Play a 2700 Hz tone on D5", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D5")],
    sketch_name="tone_passive_buzzer_d5",
    sketch="""
// Play a tone on the Grove passive buzzer connected to D5 (the wiki's sketch uses pin 5).
// The wiki: passive buzzer, resonant frequency 2700 Hz, supply 3 V to 5 V. A passive buzzer needs a tone signal.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D5.
const int BUZZER_PIN = 5;

void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
}

void loop() {
  tone(BUZZER_PIN, 2700, 300);
  delay(600);
  tone(BUZZER_PIN, 1800, 300);
  delay(600);
}
""")


# ---------------------------------------------------------------- 5. Grove speaker (PWM tone input)
module_entry(
    "seeed-grove-speaker", name="Grove speaker (tone input)", category="output",
    summary="A small speaker on a Grove board with an amplifier. It makes sound from a tone signal on the Grove signal line, and its volume is adjustable.",
    interfaces=["PWM", "Digital"],
    specs=[["Working voltage", "4.0 V min, 5.0 V typical, 5.5 V max (wiki Specification table)"],
           ["Voltage gain", "46 dB max (wiki Specification table)"],
           ["Band width", "20 kHz max (wiki Specification table)"],
           ["Volume", "adjustable (wiki Features)"],
           ["Input", "frequency signal from a PWM or digital output (wiki example)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Working voltage 4.0 to 5.5 V, 5.0 V typical (wiki Specification table).", accepts=[4.0, 5.5]),
          P_("NC", "NC", "nc", "Not connected (white lead)."),
          P_("SIG", "SIG", "io", "Tone input (yellow lead). The wiki drives it with a frequency signal from PWM or digitalWrite.")],
    parts_=[part("speaker", "Speaker and amplifier", "Speaker with a driver amplifier on a Grove board (wiki name).")],
    gotchas=["The wiki says the frequency of the input sets the sound, so it works as a tone generator. A fixed DC level is silent.",
             "The wiki gives 4.0 to 5.5 V for the working voltage. Power it from the Uno's 5V pin.",
             "The wiki's example does not give the exact pin number for the speaker in the text we read. The sketch uses D5 here."],
    notes="The wiki gives no board size, so the outline is approximate (30 x 30 mm). The speaker cone is drawn as an approximate block. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-Speaker", "volume adjustable; Grove interface; working voltage 4.0 / 5.0 / 5.5 VDC; voltage gain 46 db; band width 20 KHz; the speaker produces sounds based on the frequency of the input signal; PWM or digital write and delay"), gsys()],
    build=grove_build("Seeed Grove speaker.", 30.0, 30.0, "black", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("spk_cone", 18.0, 18.0, 3.0, 0, 10, BT, P["plastic"], 0.6)',
                            'kit.box("spk_pot", 4.0, 4.0, 3.0, 10, 10, BT, P["tin"], 0.2)',
                            'kit.part_anchor("speaker", 0, 10, BT + 3.0)']),
    code_title="Play a tone on the speaker on D5", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D5")],
    sketch_name="tone_speaker_d5",
    sketch="""
// Play a rising and falling tone on the Grove speaker on D5.
// The wiki: the sound follows the frequency of the input signal (PWM or digital write).
// The wiki's text does not name the pin for this example, so D5 is used here.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D5.
const int SPEAKER_PIN = 5;

void setup() {
  pinMode(SPEAKER_PIN, OUTPUT);
}

void loop() {
  for (int f = 400; f <= 1200; f += 100) {
    tone(SPEAKER_PIN, f, 120);
    delay(130);
  }
  noTone(SPEAKER_PIN);
  delay(500);
}
""")


# ---------------------------------------------------------------- 6. Grove mech keycap (button and RGB LED)
module_entry(
    "seeed-grove-mech-keycap", name="Grove mech keycap (switch and RGB LED)", category="module",
    summary="A mechanical keyboard keycap on a Grove module, with a switch on signal 1 and a programmable RGB LED on signal 2.",
    interfaces=["Digital"],
    specs=[["Working voltage", "3 V to 5 V (wiki Specification table)"],
           ["Insulation resistance", "100 MΩ minimum (wiki Specification table)"],
           ["Contact resistance", "200 mΩ maximum (wiki Specification table)"],
           ["Operating life without load", "20,000,000 presses (wiki Specification table)"],
           ["LED", "255-colour RGB LED, programmable (wiki Features)"],
           ["Signals", "SIG1 for the switch; SIG2 for the LED data (wiki usage)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Working voltage 3 V to 5 V (wiki Specification table).", accepts=[3.0, 5.0]),
          P_("SIG2", "SIG2 (white)", "io", "LED data line (white lead). The wiki's example uses it as pixel data."),
          P_("SIG1", "SIG1 (yellow)", "io", "Switch line (yellow lead). It goes HIGH when the key is pressed, because the switch connects it to VCC (wiki).")],
    parts_=[part("mech_keycap", "Mechanical keycap with RGB LED", "Mechanical switch keycap with a built-in RGB LED on a Grove module (wiki name).")],
    gotchas=["The wiki says SIG1 goes HIGH when the key is pressed, because the switch connects it to VCC. Read it as active-high.",
             "The LED needs a pixel protocol on SIG2. The sketch here reads only the switch; add a pixel library to drive the LED.",
             "The wiki's example wires S1 to D1 and S2 to D2 on a XIAO base. This model uses D2 for the switch on an Uno."],
    notes="The wiki gives the working voltage and life figures; its pin map is an image. Yellow is SIG1 (switch) and white is SIG2 (LED data), following the Grove socket order on the Grove System page. The keycap is drawn as an approximate block.",
    sources=[src("Grove-Mech_Keycap", "mechanical switch with a built-in RGB LED; 255 colour RGB LED; working voltage 3v-5v; insulation resistance 100 MΩ min; contact resistance 200 mΩ max; operating life 20,000,000 without load; Signal pins S1 -> D1 (button) and S2 -> D2 (pixel data); SIG1 connected to VCC when pressed"), gsys()],
    build=grove_build("Seeed Grove mech keycap (switch and RGB LED).", 20.0, 20.0, "blue", ["GND", "VCC", "SIG2", "SIG1"],
                      body=['kit.box("keycap_cap", 12.0, 12.0, 5.0, 0, 8, BT, P["plastic"], 0.8)',
                            'kit.box("keycap_switch", 6.0, 6.0, 3.0, 0, 8, BT + 5.0, P["steel"], 0.2)',
                            'kit.part_anchor("mech_keycap", 0, 8, BT + 8.0)']),
    code_title="Read the keycap switch on D2", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG1", "D2")],
    sketch_name="read_mech_keycap_d2",
    sketch="""
// Read the switch of the Grove mech keycap on D2 (SIG1, yellow lead) and print when it is pressed.
// The wiki: SIG1 goes HIGH when the key is pressed. The RGB LED is on SIG2 and needs a pixel library: not used here.
// Wiring: VCC -> 5V, GND -> GND, SIG1 -> D2 (SIG2 not connected in this sketch).
const int KEY_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(KEY_PIN, INPUT);
}

void loop() {
  if (digitalRead(KEY_PIN) == HIGH) {
    Serial.println("key pressed");
    delay(200);
  }
  delay(20);
}
""")


# ---------------------------------------------------------------- 7. Grove vibration sensor (ADXL357, I2C)
module_entry(
    "seeed-grove-adxl357", name="Grove 3-axis digital accelerometer (±40 g, ADXL357)", category="sensor",
    summary="A precision 3-axis accelerometer with a 20-bit ADC on a Grove board. It sends its data over the Grove I2C port, at a selectable address.",
    interfaces=["I2C"],
    specs=[["Supply voltage", "3.3 V / 5 V (wiki Specification table)"],
           ["Operating ambient temperature", "-40 °C to 125 °C (wiki Specification table)"],
           ["Measurement range", "±10 g, ±20 g, ±40 g (wiki Specification table; ADXL357 40 g version)"],
           ["Built-in ADC", "20-bit (wiki Features)"],
           ["Interrupts", "two channel interrupt output (wiki Features)"],
           ["Output", "all data over the Grove I2C port, address selectable (wiki)"]],
    pins=i2c_pins(3.3, 5.0, "Supply voltage 3.3 V / 5 V (wiki Specification table)."),
    parts_=[part("adxl357", "ADXL357 accelerometer", "ADXL357 precision 3-axis accelerometer on a Grove board (wiki name).")],
    gotchas=["The wiki gives the I2C address as selectable, with no default. Scan the bus first.",
             "The wiki's two interrupt outputs are not on the Grove socket, so they are not modelled here.",
             "The ±40 g range is coarse for tilt. Use a lower-range model for tilt."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-3-Axis_Digital_Accelerometer_40g-ADXL357", "ADXL357 40g; supply voltage 3.3V / 5V; operating -40 to 125 °C; built-in 20-bit ADC; two channel interrupt output; all data via grove I2C port; I2C address selectable"), gsys()],
    build=grove_build("Seeed Grove 3-axis digital accelerometer (ADXL357, ±40 g).", 20.0, 20.0, "green", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("adxl357_chip", 4.0, 4.0, 1.0, 0, 4, BT, P["ic"], 0.1)',
                            'kit.part_anchor("adxl357", 0, 4, BT + 1.0)']),
    code_title="Scan the ADXL357 on the I2C bus", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_adxl357",
    sketch=scan_sketch("Grove 3-axis digital accelerometer (ADXL357)", None, "The wiki gives a selectable address and no default."))


# ---------------------------------------------------------------- 8. Grove digital distance interrupter (GP2Y0D805Z0F, 0.5 to 5 cm)
module_entry(
    "seeed-grove-digital-distance-interrupter", name="Grove digital distance interrupter (0.5 to 5 cm)", category="sensor",
    summary="A short-range touch-less switch on a Grove board. Its digital output goes active when an object is within 0.5 to 5 cm, and an indicator LED shows the state.",
    interfaces=["Digital"],
    specs=[["Working voltage", "3.3 V / 5 V (wiki Specification table)"],
           ["Trigger range", "0.5 cm to 5 cm (wiki Specification table)"],
           ["Working temperature", "-10 °C to 60 °C (wiki Specification table)"],
           ["Output", "digital (wiki Features)"],
           ["Indicator", "integrated indicator LED (wiki Features)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Working voltage 3.3 V / 5 V (wiki Specification table).", accepts=[3.3, 5.0]),
          P_("NC", "NC", "nc", "Not connected (white lead)."),
          P_("SIG", "SIG", "io", "Digital output (yellow lead). The wiki gives no output swing; read it as a logic input.")],
    parts_=[part("gp2y0d805z0f", "GP2Y0D805Z0F distance sensor", "GP2Y0D805Z0F distance interrupter on a Grove board, 0.5 to 5 cm (wiki name).")],
    gotchas=["The trigger range is 0.5 to 5 cm (wiki). Objects further away do not trigger it, so it is for touch-less switches, not range finding.",
             "The wiki's applications include a sanitary-equipment switch and a robot cleaner. Use it for a short-range switch.",
             "This is a different product from the wider-range IR distance interrupter (7.5 to 40 cm) already on the site."],
    notes="The wiki gives no board size, so the 20 x 40 mm outline is approximate. Pin order follows the Grove socket order on the Grove System page. The output swing is not given on the wiki, so the pin is not marked as driven to VCC.",
    sources=[src("Grove-Digital_Distance_Interrupter_0.5_to_5cm-GP2Y0D805Z0F", "working voltage 3.3v/5v; trigger range 0.5cm - 5cm; working temperature -10 to 60 ℃; digital output; integrated indicator LED; touch-less switch applications"), gsys()],
    build=grove_build("Seeed Grove digital distance interrupter (0.5 to 5 cm).", 20.0, 40.0, "green", ["GND", "VCC", "NC", "SIG"],
                      body=['kit.box("gp_sensor", 8.0, 6.0, 5.0, 0, 8, BT, P["ic"], 0.2)',
                            'kit.box("gp_ir_eye", 3.0, 3.0, 1.5, -2, 8, BT + 5.0, P["crystal"], 0.2)',
                            'kit.part_anchor("gp2y0d805z0f", 0, 8, BT + 6.5)']),
    code_title="Read the distance interrupter on D2", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")],
    sketch_name="read_gp2y_d2",
    sketch="""
// Read the Grove digital distance interrupter (GP2Y0D805Z0F, trigger 0.5 to 5 cm) on D2.
// The wiki: digital output, trigger range 0.5 cm to 5 cm, working voltage 3.3 V / 5 V.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
const int GP_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(GP_PIN, INPUT);
}

void loop() {
  Serial.println(digitalRead(GP_PIN) == HIGH ? "object in range" : "clear");
  delay(200);
}
""")


# ---------------------------------------------------------------- 9. Grove I2C hub (6 port)
module_entry(
    "seeed-grove-i2c-hub-6port", name="Grove I2C hub (6 port)", category="module",
    summary="An I2C hub on a Grove board with six downstream ports. Its upstream Grove socket joins the Uno's I2C bus, and up to five I2C devices can hang off it.",
    interfaces=["I2C"],
    specs=[["Operating voltage", "3.3 V / 5 V (wiki specification table)"],
           ["Operation temperature", "-25 °C to 85 °C (wiki specification table)"],
           ["Size", "40 mm x 20 mm x 15 mm (wiki specification table)"],
           ["Devices", "up to 5 I2C devices (wiki)"]],
    pins=i2c_pins(3.3, 5.0, "Operating voltage 3.3 V / 5 V (wiki specification table)."),
    parts_=[part("i2c_hub6", "I2C hub (6 port)", "Six-port I2C hub on a Grove board (wiki name). The downstream ports are not modelled.")],
    gotchas=["The downstream ports are not part of this model. Use the Grove socket to reach the Uno's I2C bus.",
             "The wiki says it does not conflict when devices share a socket, because each device has its own address. Scan before you add more.",
             "The wiki says up to five I2C devices can be added. Check each device's address so they do not clash."],
    notes="The wiki gives size 40 mm x 20 mm x 15 mm, so the board outline is 40 x 20 mm. The six ports are not drawn. Pin order follows the Grove socket order on the Grove System page.",
    sources=[src("Grove-I2C-Hub-6Port", "operating voltage 3.3v/5v; operation temperature -25 to +85 ℃; size 40mm x 20mm x 15mm; add up to 5 I2C devices; devices do not conflict on the same socket because each has its own address"), gsys()],
    build=grove_build("Seeed Grove I2C hub (6 port).", 40.0, 20.0, "blue", ["GND", "VCC", "SDA", "SCL"],
                      body=['kit.box("hub6_chip", 5.0, 5.0, 2.0, 0, 6, BT, P["ic"], 0.1)',
                            'kit.part_anchor("i2c_hub6", 0, 6, BT + 2.0)']),
    code_title="Scan the I2C bus behind the hub", libraries=[],
    wiring=I2C_WIRING,
    sketch_name="scan_i2c_hub6",
    sketch=scan_sketch("Grove I2C hub (6 port)", None, "Every device behind the hub should answer its own address."))


# ---------------------------------------------------------------- 10. Grove mouse encoder (A and B channels, D3 and D4)
module_entry(
    "seeed-grove-mouse-encoder", name="Grove mouse encoder (rotary, A and B)", category="sensor",
    summary="A mechanical incremental rotary encoder on a Grove module. Its two channels, A and B, show the direction and speed of rotation.",
    interfaces=["Digital"],
    specs=[["Operating voltage", "3.3 V and 5.5 V (wiki Item table)"],
           ["Operating current", "10 and 13 mA (wiki Item table)"],
           ["Duty at constant speed", "50 % (wiki Item table)"],
           ["Outputs", "two channels, A and B, for direction and speed (wiki overview)"]],
    pins=[P_("GND", "GND", "gnd", "Ground (black lead)."),
          P_("VCC", "VCC", "power", "Operating voltage 3.3 V and 5.5 V (wiki Item table).", accepts=[3.3, 5.5]),
          P_("B", "B", "io", "Channel B (white lead). The wiki's example reads B on D4."),
          P_("A", "A", "io", "Channel A (yellow lead). The wiki's example reads A on D3.")],
    parts_=[part("mouse_encoder", "Mouse encoder", "Mechanical incremental rotary encoder on a Grove module (wiki name).")],
    gotchas=["The wiki's table gives 3.3 V and 5.5 V as the operating voltage, and does not say which column each belongs to. Power it from the Uno's 5V pin.",
             "The wiki's example reads channel A on D3 and channel B on D4. Use interrupt-capable D3 for A.",
             "The wiki says the output can be uncertain when the encoder is not turning. Read the state after a rotation, not at rest."],
    notes="The wiki gives no board size, so the 20 x 20 mm outline is approximate. The yellow and white lead to A and B are the usual Grove order, but the wiki does not map them in its table, so check with a meter before you rely on direction.",
    sources=[src("Grove-Mouse_Encoder", "operating voltage 3.3 / 5.5 V; operating current 10 / 13 mA; duty 50% at constant speed; mechanical incremental rotary encoder with direction and speed; the example connects encoder0PinA to pin 3, encoder0PinB to pin 4 and +5V"), gsys()],
    build=grove_build("Seeed Grove mouse encoder (rotary).", 20.0, 20.0, "black", ["GND", "VCC", "B", "A"],
                      body=['kit.box("enc_body", 12.0, 12.0, 6.0, 0, 6, BT, P["steel"], 0.6)',
                            'kit.box("enc_knob", 6.0, 6.0, 4.0, 0, 6, BT + 6.0, P["plastic"], 0.6)',
                            'kit.part_anchor("mouse_encoder", 0, 6, BT + 10.0)']),
    code_title="Read the encoder channels A on D3 and B on D4", libraries=[],
    wiring=[UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("A", "D3"), UNO_W("B", "D4")],
    sketch_name="read_mouse_encoder",
    sketch="""
// Read the Grove mouse encoder: channel A on D3 (interrupt pin), channel B on D4.
// The wiki's example uses encoder0PinA = 3 and encoder0PinB = 4 with +5V.
// On a rising edge of A, B tells the direction. The wiki does not map the yellow and white leads to A and B.
// Wiring: VCC -> 5V, GND -> GND, A -> D3, B -> D4.
const int PIN_A = 3;
const int PIN_B = 4;
volatile long position = 0;

void onA() {
  if (digitalRead(PIN_B) == HIGH) {
    position++;
  } else {
    position--;
  }
}

void setup() {
  Serial.begin(9600);
  pinMode(PIN_A, INPUT);
  pinMode(PIN_B, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_A), onA, RISING);
}

void loop() {
  noInterrupts();
  long p = position;
  interrupts();
  Serial.println(p);
  delay(200);
}
""")
