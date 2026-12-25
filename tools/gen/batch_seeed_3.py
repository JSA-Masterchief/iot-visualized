"""Batch: Seeed Grove modules (part 3): tilt, line finder, collision, magnetic switch, IR reflective,
temperature V1.2 (NTC), MQ5 and MQ9 gas sensors, UV sensor, dust sensor (PPD42-type), digital light (TSL2561).

Facts come from the Seeed wiki pages (voltage, output level, pin use, dimensions, demo code), read before writing each entry.
The Grove socket is modelled from the standard 4-pin layout used by the other Grove parts. Board outlines are
approximate unless the wiki gives a size (the line finder gives 20 x 20 mm, the dust sensor 59 x 45 x 22 mm).

    python tools/gen/batch_seeed_3.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://wiki.seeedstudio.com/"
BT = 1.6
UNO = "arduino-uno-r3"
PCB = {"blue": (0.03, 0.14, 0.42), "green": (0.04, 0.32, 0.10), "black": (0.02, 0.02, 0.025)}
CAMERA = [16, 22, 34]


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def UNO_W(pid, to, tie=False):
    return dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))


def grove_build(doc, W, H, colour, pins4, body=()):
    y = -H / 2 + 3.0
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0. Outline approximate unless the wiki gives a size."""',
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


def src(slug, used):
    return S(f"Seeed wiki: {slug.replace('-', ' ').replace('_', ' ')}", WIKI + slug + "/", used)


def emit_part(cid, build, data, sketch_name, sketch):
    emit(cid, build, data, sketch_name, sketch)


# ---------------------------------------------------------------- 1. Grove tilt switch (digital)
TILT_SKETCH = """
// Grove tilt switch on D5. The wiki: SIG is LOW normally and goes HIGH when the module is upright.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D5 (NC not used).

const int TILT_PIN = 5;

void setup() {
  pinMode(TILT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(TILT_PIN) == HIGH) {
    Serial.println("upright");
  } else {
    Serial.println("tilted");
  }
  delay(200);
}
"""
emit_part("seeed-grove-tilt-switch",
          grove_build("Seeed Grove tilt switch (digital).", 20.0, 20.0, "blue", ["SIG", "NC", "VCC", "GND"],
                      body=['kit.box("tilt_can", 7.0, 7.0, 9.0, 0, 2.0, BT, P["steel"], 0.3)',
                            'kit.part_anchor("switch", 0, 2.0, BT + 9.0)']),
          {"name": "Grove tilt switch (digital)", "category": "sensor", "camera": CAMERA,
           "summary": "A tilt switch on a Grove module. Two balls inside touch the contacts when the module is upright, so the signal goes HIGH.",
           "interfaces": ["Digital"],
           "specs": [["Working voltage", "3 to 5.25 V, 5.0 V typical (wiki table)"],
                     ["Connecting angle", "10 to 170 degrees (wiki table)"],
                     ["Output", "LOW normally, HIGH when upright (wiki)"]],
           "pins": [P_("SIG", "SIG", "sig_out", "Digital output: LOW normally, HIGH when the module is upright (wiki). The wiki wires it to D5.", drives_v="vcc"),
                    P_("NC", "NC", "nc", "Not used, per the wiki."),
                    P_("VCC", "VCC", "power", "Supply, 3 to 5.25 V (wiki table). Use the Uno's 5V pin.", accepts=[3.0, 5.25]),
                    P_("GND", "GND", "gnd", "Ground.")],
           "parts": [part("switch", "Tilt switch", "A small sealed can holding a pair of conductive balls. The balls touch the contacts when upright and fall away when tilted.")],
           "gotchas": ["The output is HIGH when upright and LOW when tilted (wiki). Check the logic in your sketch before you act on it.",
                       "It reports only two states. It does not measure the angle: the wiki gives 10 to 170 degrees as its connecting angle.",
                       "The wiki's example reads the signal on D5 and toggles an LED, so use D5 or change the pin number in the sketch.",
                       "Wire VCC to 5 V (wiki range 3 to 5.25 V)."],
           "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The tilt can is a simplified box placed by eye; its internal balls are not modelled.",
           "sources": [src("Grove-Tilt_Switch", "tilt switch description (balls touch when upright), 3 to 5.25 V table, 10 to 170 degree connecting angle, SIG output LOW normally / HIGH when upright, D5 example")],
           "code": dict(title="Report upright or tilted on D5", fqbn="arduino:avr:uno", libraries=[]),
           "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D5")]},
          "report_tilt", TILT_SKETCH)


# ---------------------------------------------------------------- 2. Grove line finder (digital, reflective)
LINE_SKETCH = """
// Grove line finder on D3. The wiki: HIGH when a black line is under the sensor, LOW when the surface is white.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D3 (NC not used).

const int LINE_PIN = 3;

void setup() {
  pinMode(LINE_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(LINE_PIN) == HIGH) {
    Serial.println("black line");
  } else {
    Serial.println("white surface");
  }
  delay(200);
}
"""
emit_part("seeed-grove-line-finder",
          grove_build("Seeed Grove line finder (digital).", 20.0, 20.0, "green", ["SIG", "NC", "VCC", "GND"],
                      body=['kit.box("ir_emitter", 3.0, 3.0, 2.0, -4.0, 5.0, BT, P["red"], 0.1)',
                            'kit.box("phototransistor", 3.0, 3.0, 2.0, 4.0, 5.0, BT, P["plastic"], 0.1)',
                            'kit.box("comparator", 3.5, 3.5, 1.0, 0, 0, BT, P["ic"], 0.05)',
                            'kit.part_anchor("ir_emitter", -4.0, 5.0, BT + 2.0)',
                            'kit.part_anchor("phototransistor", 4.0, 5.0, BT + 2.0)',
                            'kit.part_anchor("sensor_pair", 0, 5.0, BT + 2.0)']),
          {"name": "Grove line finder (digital)", "category": "sensor", "camera": CAMERA,
           "summary": "An infrared sensor for line-following robots. It outputs a digital signal that says whether a black line or a white surface is under it.",
           "interfaces": ["Digital"],
           "specs": [["Power supply", "5 V (wiki table)"],
                     ["Digital output", "TTL: HIGH on black, LOW on white (wiki table)"],
                     ["Photo reflective diode", "RS-06WD (wiki table)"],
                     ["Comparator", "MV358 (wiki table)"],
                     ["Dimension", "20 mm x 20 mm (wiki table)"]],
           "pins": [P_("SIG", "SIG", "sig_out", "Digital output: HIGH over a black line, LOW over white (wiki). The wiki wires it to D3.", drives_v="vcc"),
                    P_("NC", "NC", "nc", "Not connected, per the wiki's direct-wiring table."),
                    P_("VCC", "VCC", "power", "Supply, 5 V (wiki table). Use the Uno's 5V pin.", accepts=[4.5, 5.5]),
                    P_("GND", "GND", "gnd", "Ground.")],
           "parts": [part("ir_emitter", "IR emitter", "An infrared LED that lights the surface below the module."),
                     part("phototransistor", "Phototransistor", "A photo reflective diode (RS-06WD per the wiki) that picks up the light coming back from the surface."),
                     part("sensor_pair", "Sensor pair", "The emitter and receiver sit side by side on the underside, pointed down at the surface.")],
           "gotchas": ["It reads black as HIGH and white as LOW (wiki). A robot that expects the opposite will steer the wrong way.",
                       "The wiki's demo uses D3 on the Base Shield. Change the pin number in the sketch if you wire it elsewhere.",
                       "It is a 5 V part (wiki table), so wire VCC to the Uno's 5V pin and not 3.3 V.",
                       "The output is a single bit, so the sensor cannot tell how far the line is from its centre."],
           "model_notes": "The wiki gives the 20 mm x 20 mm size, so the board outline is from the wiki. The emitter, receiver and comparator positions are simplified and placed by eye.",
           "sources": [src("Grove-Line_Finder", "5 V power supply, TTL digital output (HIGH black / LOW white), RS-06WD and MV358 parts, 20 mm x 20 mm dimension, D3 wiring, direct-wiring table")],
           "code": dict(title="Report black line or white on D3", fqbn="arduino:avr:uno", libraries=[]),
           "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D3")]},
          "read_line", LINE_SKETCH)


# ---------------------------------------------------------------- 3. Grove collision sensor (digital, low pulse)
COLL_SKETCH = """
// Grove collision sensor on D2. The wiki: the output sends a LOW pulse when a collision or vibration is detected.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). The LED on pin 13 shows each hit.

const int COLLISION_PIN = 2;
const int LED_PIN = 13;

void setup() {
  pinMode(COLLISION_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(COLLISION_PIN) == LOW) {
    digitalWrite(LED_PIN, HIGH);
    Serial.println("collision");
    delay(500);
  } else {
    digitalWrite(LED_PIN, LOW);
  }
  delay(10);
}
"""
emit_part("seeed-grove-collision-sensor",
          grove_build("Seeed Grove collision sensor.", 20.0, 20.0, "blue", ["SIG", "NC", "VCC", "GND"],
                      body=['kit.cyl("vibration_element", 5.0, 1.5, 0, 2.0, BT, P["ceramic"], 32)',
                            'kit.part_anchor("element", 0, 2.0, BT + 1.5)']),
          {"name": "Grove collision sensor", "category": "sensor", "camera": CAMERA,
           "summary": "A vibration and collision sensor on a Grove module. It pulls its output LOW for a moment each time it senses a bump or shake.",
           "interfaces": ["Digital"],
           "specs": [["Voltage", "3.3 V or 5 V (wiki)"],
                     ["Output", "LOW pulse when a collision or vibration is detected (wiki)"]],
           "pins": [P_("SIG", "SIG", "sig_out", "Digital output: a LOW pulse when a collision or vibration is detected (wiki). The wiki wires it to D2.", drives_v="vcc"),
                    P_("NC", "NC", "nc", "Not used, per the wiki."),
                    P_("VCC", "VCC", "power", "Supply, 3.3 V or 5 V (wiki).", accepts=[3.3, 5.0]),
                    P_("GND", "GND", "gnd", "Ground.")],
           "parts": [part("element", "Vibration element", "A sensing element and a comparator on the module. The wiki adds an external circuit to cut noise from ordinary shaking.")],
           "gotchas": ["The output is a short LOW pulse, so a slow loop can miss it. The sketch checks the pin often and holds the LED for 500 ms.",
                       "The wiki says the sensitivity can be changed in code by the delay value in its demo. Read the wiki's note before you change it.",
                       "The output idles HIGH and goes LOW on a hit. Do not treat a LOW as a constant state.",
                       "It is wired to D2 in the wiki's demo. Change the pin number in the sketch if you use another pin."],
           "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The vibration element is a simplified disc placed by eye, and its internal circuit is not modelled.",
           "sources": [src("Grove-Collision_Sensor", "LOW pulse on collision or vibration, 3.3 V / 5 V voltage, D2 demo wiring, LED on pin 13 demo")],
           "code": dict(title="Light LED on each collision", fqbn="arduino:avr:uno", libraries=[]),
           "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")]},
          "report_collision", COLL_SKETCH)


# ---------------------------------------------------------------- 4. Grove magnetic switch (reed, digital)
MAG_SKETCH = """
// Grove magnetic switch (reed switch) on D2. The wiki: SIG is LOW normally and goes HIGH when a magnet is close.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). The on-board LED on pin 13 follows the switch.

const int MAGNET_PIN = 2;

void setup() {
  pinMode(MAGNET_PIN, INPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int state = digitalRead(MAGNET_PIN);
  digitalWrite(LED_BUILTIN, state);
  if (state == HIGH) {
    Serial.println("magnet near");
  } else {
    Serial.println("no magnet");
  }
  delay(200);
}
"""
emit_part("seeed-grove-magnetic-switch",
          grove_build("Seeed Grove magnetic switch (reed switch).", 20.0, 20.0, "blue", ["SIG", "NC", "VCC", "GND"],
                      body=['kit.cyl("reed_capsule", 1.2, 8.0, 0, 2.0, BT + 1.0, P["ceramic"], 24)',
                            'kit.part_anchor("reed", 0, 2.0, BT + 2.5)']),
          {"name": "Grove magnetic switch (reed)", "category": "sensor", "camera": CAMERA,
           "summary": "A reed switch on a Grove module. Its output goes HIGH when a magnet comes close, and LOW again when the magnet moves away.",
           "interfaces": ["Digital"],
           "specs": [["Working voltage", "3.3 to 5.25 V, 5.0 V typical (wiki table)"],
                     ["Switched power", "10 W (wiki table)"],
                     ["Switched voltage", "AC RMS up to 140 V (wiki table)"],
                     ["Switched current", "DC up to 500 mA (wiki table)"],
                     ["Carry current", "DC up to 0.5 A (wiki table)"],
                     ["Contact resistance", "under 200 mOhm (wiki table)"]],
           "pins": [P_("SIG", "SIG", "sig_out", "Digital output: LOW normally, HIGH when a magnet is near (wiki). The wiki wires it to D2.", drives_v="vcc"),
                    P_("NC", "NC", "nc", "Not used, per the wiki."),
                    P_("VCC", "VCC", "power", "Supply, 3.3 to 5.25 V (wiki table). Use the Uno's 5V pin.", accepts=[3.3, 5.25]),
                    P_("GND", "GND", "gnd", "Ground.")],
           "parts": [part("reed", "Reed switch CT10", "A sealed glass reed switch, single pole single throw, normally open (wiki). A magnet closes its contacts.")],
           "gotchas": ["The contacts are rated only for small loads (the wiki gives 500 mA DC). Do not switch a motor or a mains load with it.",
                       "The output goes HIGH with a magnet near (wiki). The wiki says a permanent magnet, an electromagnet or both can close the switch.",
                       "The reed switch is a mechanical contact. It can bounce when the magnet moves, so add a short delay if you count events.",
                       "Wire VCC to 3.3 V or 5 V as the wiki table allows; the wiki's demo uses 5 V on D2."],
           "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The reed capsule is a simplified cylinder placed by eye.",
           "sources": [src("Grove-Magnetic_Switch", "CT10 normally open reed switch, 3.3 to 5.25 V table, switched power, voltage and current table, LOW-normally / HIGH-with-magnet behaviour, D2 demo wiring")],
           "code": dict(title="Show magnet on the built-in LED", fqbn="arduino:avr:uno", libraries=[]),
           "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")]},
          "read_magnet", MAG_SKETCH)


# ---------------------------------------------------------------- 5. Grove infrared reflective sensor (digital)
IRREF_SKETCH = """
// Grove infrared reflective sensor on D2 (the wiki's demo pin).
// The wiki: SIG goes LOW when light reflects back from a surface close in front of the sensor, HIGH otherwise.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int IR_PIN = 2;

void setup() {
  pinMode(IR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(IR_PIN) == LOW) {
    Serial.println("object detected");
  } else {
    Serial.println("nothing close");
  }
  delay(100);
}
"""
emit_part("seeed-grove-infrared-reflective-sensor",
          grove_build("Seeed Grove infrared reflective sensor (digital).", 20.0, 20.0, "blue", ["SIG", "NC", "VCC", "GND"],
                      body=['kit.cyl("ir_emitter", 1.5, 2.5, -3.0, 4.0, BT, P["red"], 24)',
                            'kit.cyl("phototransistor", 1.5, 2.5, 3.0, 4.0, BT, P["plastic"], 24)',
                            'kit.part_anchor("emitter", -3.0, 4.0, BT + 2.5)',
                            'kit.part_anchor("receiver", 3.0, 4.0, BT + 2.5)']),
          {"name": "Grove infrared reflective sensor", "category": "sensor", "camera": CAMERA,
           "summary": "An IR emitter and a phototransistor side by side. The output goes LOW when a surface a few millimetres away reflects the light back.",
           "interfaces": ["Digital"],
           "specs": [["Operating voltage", "3.3 to 5 V (wiki table)"],
                     ["Operating current", "14.69 to 15.35 mA (wiki table)"],
                     ["Effective detectable distance", "4 to 15 mm (wiki table)"],
                     ["Response time", "10 us (wiki table)"],
                     ["IR LED peak wavelength", "940 nm (wiki table)"],
                     ["Phototransistor peak sensitivity", "800 nm (wiki table)"]],
           "pins": [P_("SIG", "SIG", "sig_out", "Digital output: LOW when reflected light is seen, HIGH otherwise (wiki). The wiki's demo wires it to D2.", drives_v="vcc"),
                    P_("NC", "NC", "nc", "Not used, per the wiki's direct-wiring table."),
                    P_("VCC", "VCC", "power", "Supply, 3.3 to 5 V (wiki table).", accepts=[3.3, 5.0]),
                    P_("GND", "GND", "gnd", "Ground.")],
           "parts": [part("emitter", "IR LED", "An infrared LED with a 940 nm peak (wiki table)."),
                     part("receiver", "Phototransistor", "A phototransistor with its peak sensitivity at 800 nm (wiki table). It turns on when it sees the reflected IR.")],
           "gotchas": ["The output goes LOW with an object close, the reverse of what many people expect. Test with your own surface.",
                       "The wiki table gives 4 to 15 mm as the effective distance, while its text says 4 to 16 mm. Use the table figure and test your own setup.",
                       "The on-board LED lights when reflected light is detected (wiki). It is a useful visual check.",
                       "The wiki's placement advice uses white or other bright paper, about 12 mm below the sensor."],
           "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The IR emitter and phototransistor are simplified cylinders placed by eye.",
           "sources": [src("Grove-Infrared_Reflective_Sensor", "LOW on reflection and HIGH otherwise, 3.3 to 5 V and 14.69 to 15.35 mA table, 4 to 15 mm distance table, 940 nm / 800 nm wavelengths, D2 demo wiring, 12 mm placement advice")],
           "code": dict(title="Report object close on D2", fqbn="arduino:avr:uno", libraries=[]),
           "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")]},
          "read_reflective", IRREF_SKETCH)


# ---------------------------------------------------------------- 6. Grove temperature sensor V1.2 (NTC, analog)
TEMP_SKETCH = """
// Grove temperature sensor V1.1/1.2 (NTC thermistor) on A0.
// Constants from the wiki's Python demo: B = 4275 K, R0 = 100 kOhm (the zero power resistance).
// The wiki's C demo writes B as 4275000, which makes the equation read about 25 C for every reading.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

#include <math.h>

const float B = 4275.0;
const float R0 = 100000.0;
const int TEMP_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int a = analogRead(TEMP_PIN);
  float R = 1023.0 / a - 1.0;
  R = R0 * R;
  float temperature = 1.0 / (log(R / R0) / B + 1 / 298.15) - 273.15;
  Serial.print("temperature = ");
  Serial.println(temperature);
  delay(100);
}
"""
emit_part("seeed-grove-temperature-v1-2",
          grove_build("Seeed Grove temperature sensor V1.2 (NTC).", 20.0, 20.0, "blue", ["SIG", "NC", "VCC", "GND"],
                      body=['kit.cyl("ntc_bead", 1.0, 3.0, 0, 4.0, BT, P["ceramic"], 20)',
                            'kit.cyl("ntc_leads", 0.3, 6.0, 0, 4.0, BT + 3.0, P["steel"], 8)',
                            'kit.part_anchor("thermistor", 0, 4.0, BT + 3.0)']),
          {"name": "Grove temperature sensor V1.2 (NTC)", "category": "sensor", "camera": CAMERA,
           "summary": "An NTC thermistor on a Grove module. Its resistance falls as the temperature rises, so the analog voltage on A0 tracks the temperature.",
           "interfaces": ["Analog"],
           "specs": [["Working voltage", "3.3 to 5 V (wiki)"],
                     ["Thermistor", "100 kOhm zero power resistance, +/-1% (wiki)"],
                     ["Operating temperature range", "-40 to +125 C (wiki)"],
                     ["Output", "analog voltage on SIG (wiki)"]],
           "pins": [P_("SIG", "SIG", "sig_out", "Analog output: the divider voltage from the NTC thermistor (wiki). The wiki wires it to A0.", drives_v="vcc"),
                    P_("NC", "NC", "nc", "Not used, per the wiki's direct-wiring table."),
                    P_("VCC", "VCC", "power", "Supply, 3.3 to 5 V (wiki).", accepts=[3.3, 5.0]),
                    P_("GND", "GND", "gnd", "Ground.")],
           "parts": [part("thermistor", "NTC thermistor", "A negative temperature coefficient bead: its resistance falls as the temperature rises (wiki description).")],
           "gotchas": ["The wiki's C demo writes B as 4275000. With that value the equation reads about 25 C for any resistance, so this sketch uses the wiki's Python value, B = 4275.",
                       "The wiki gives a nominal B of 4250 to 4299 K for this thermistor. Other modules' B values can differ, so check the datasheet before you trust the number.",
                       "Wire VCC to 3.3 V or 5 V (wiki). The formula treats the ADC's 1023 as the full supply voltage, so the ADC reference must equal the sensor's supply (5 V on an Uno).",
                       "The wiki's sketch reads the module's own thermistor. Keep the sensor away from heat sources to read room temperature."],
           "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The thermistor bead and its leads are simplified and placed by eye.",
           "sources": [src("Grove-Temperature_Sensor_V1.2", "NTC thermistor, 100 kOhm zero power resistance, +/-1%, -40 to +125 C, 3.3 to 5 V, the B = 4275 (Python demo; the C demo's 4275000 is a typo) and R0 = 100 kOhm constants, the nominal B of 4250 to 4299 K, A0 wiring")],
           "code": dict(title="Print temperature from A0", fqbn="arduino:avr:uno", libraries=[]),
           "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "A0")]},
          "print_temperature", TEMP_SKETCH)


# ---------------------------------------------------------------- 7. Grove gas sensor MQ5 (analog)
MQ5_SKETCH = """
// Grove gas sensor (MQ5) on A0. The output voltage follows gas concentration as a trend only (wiki).
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used). Let the heater warm up for at least 24 hours before you trust the trend.

const int GAS_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(GAS_PIN);
  Serial.println(raw);
  delay(1000);
}
"""
emit_part("seeed-grove-gas-mq5",
          grove_build("Seeed Grove gas sensor (MQ5).", 20.0, 20.0, "blue", ["SIG", "NC", "VCC", "GND"],
                      body=['kit.cyl("mq_can", 7.5, 12.0, 0, 3.0, BT, P["steel"], 32)',
                            'kit.cyl("mq_mesh", 7.5, 0.3, 0, 3.0, BT + 12.0, P["mesh"], 32)',
                            'kit.part_anchor("sensing_element", 0, 3.0, BT + 12.0)']),
          {"name": "Grove gas sensor (MQ5)", "category": "sensor", "camera": CAMERA,
           "summary": "A metal-oxide gas sensor that detects LPG, natural gas and town gas. Its analog output rises as the gas concentration goes up.",
           "interfaces": ["Analog"],
           "specs": [["VCC working voltage", "4.9 to 5.1 V, 5 V typical (wiki table)"],
                     ["Heater resistance", "31 Ohm +/-10% (wiki table)"],
                     ["Detecting concentration", "200 to 10000 ppm (wiki table)"],
                     ["Gas types", "LPG, natural gas, town gas (wiki)"],
                     ["Output", "analog voltage on SIG, read on A0 (wiki)"]],
           "pins": [P_("SIG", "SIG", "sig_out", "Analog output: the sensor voltage, rising with gas concentration (wiki). The wiki wires it to A0.", drives_v="vcc"),
                    P_("NC", "NC", "nc", "Not used, per the wiki's direct-wiring table."),
                    P_("VCC", "VCC", "power", "Heater supply, 4.9 to 5.1 V (wiki table). Use the Uno's 5V pin.", accepts=[4.9, 5.1]),
                    P_("GND", "GND", "gnd", "Ground.")],
           "parts": [part("sensing_element", "Metal-oxide sensing element", "A tin-oxide type element that changes its resistance in gas. A heater warms it, so the sensor needs power before it reads.")],
           "gotchas": ["The wiki says the reading only shows the approximate trend, not an exact concentration. Calibrate against a known source before you call a number a ppm value.",
                       "The wiki says the best preheat time is above 24 hours. Readings taken soon after power-up drift.",
                       "The heater is powered all the time. The wiki's table lists its heating consumption, so budget that power for a battery build.",
                       "The wiki says sensitivity is set by the on-board potentiometer. Adjust it only with a known gas source."],
           "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The metal can and mesh cap are simplified cylinders placed by eye.",
           "sources": [src("Grove-Gas_Sensor-MQ5", "4.9 to 5.1 V VCC table, 31 Ohm heater resistance, 200 to 10000 ppm detecting range, LPG / natural gas / town gas, trend-only warning, 24 hour preheat, A0 wiring")],
           "code": dict(title="Print the gas reading on A0", fqbn="arduino:avr:uno", libraries=[]),
           "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "A0")]},
          "read_gas", MQ5_SKETCH)


# ---------------------------------------------------------------- 8. Grove gas sensor MQ9 (analog)
MQ9_SKETCH = """
// Grove gas sensor (MQ9) on A0. The output voltage follows gas concentration as a trend only (wiki).
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used). Let the heater warm up for at least 24 hours before you trust the trend.

const int GAS_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(GAS_PIN);
  Serial.println(raw);
  delay(1000);
}
"""
emit_part("seeed-grove-gas-mq9",
          grove_build("Seeed Grove gas sensor (MQ9).", 20.0, 20.0, "blue", ["SIG", "NC", "VCC", "GND"],
                      body=['kit.cyl("mq_can", 7.5, 12.0, 0, 3.0, BT, P["steel"], 32)',
                            'kit.cyl("mq_mesh", 7.5, 0.3, 0, 3.0, BT + 12.0, P["mesh"], 32)',
                            'kit.part_anchor("sensing_element", 0, 3.0, BT + 12.0)']),
          {"name": "Grove gas sensor (MQ9)", "category": "sensor", "camera": CAMERA,
           "summary": "A metal-oxide gas sensor that detects carbon monoxide, coal gas and liquefied gas. Its analog output rises as the gas concentration goes up.",
           "interfaces": ["Analog"],
           "specs": [["VCC working voltage", "4.9 to 5.1 V, 5 V typical (wiki table)"],
                     ["Heater resistance", "33 Ohm +/-5% (wiki table)"],
                     ["Gas types", "carbon monoxide, coal gas, liquefied gas (wiki)"],
                     ["Output", "analog voltage on SIG, read on A0 (wiki)"]],
           "pins": [P_("SIG", "SIG", "sig_out", "Analog output: the sensor voltage, rising with gas concentration (wiki). The wiki wires it to A0.", drives_v="vcc"),
                    P_("NC", "NC", "nc", "Not used, per the wiki's direct-wiring table."),
                    P_("VCC", "VCC", "power", "Heater supply, 4.9 to 5.1 V (wiki table). Use the Uno's 5V pin.", accepts=[4.9, 5.1]),
                    P_("GND", "GND", "gnd", "Ground.")],
           "parts": [part("sensing_element", "Metal-oxide sensing element", "A tin-oxide type element that changes its resistance in gas. A heater warms it, so the sensor needs power before it reads.")],
           "gotchas": ["The wiki says the reading only shows the approximate trend, not an exact concentration. Calibrate against a known source before you quote a ppm value.",
                       "The wiki says the best preheat time is above 24 hours. Readings taken soon after power-up drift.",
                       "The heater is powered all the time. The wiki's table lists its heating consumption, so budget that power for a battery build.",
                       "The wiki presents it as a trend sensor, not a calibrated gas meter. Do not use it as the only carbon monoxide alarm."],
           "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The metal can and mesh cap are simplified cylinders placed by eye.",
           "sources": [src("Grove-Gas_Sensor-MQ9", "4.9 to 5.1 V VCC table, 33 Ohm heater resistance, CO / coal gas / liquefied gas types, trend-only warning, 24 hour preheat, A0 wiring")],
           "code": dict(title="Print the gas reading on A0", fqbn="arduino:avr:uno", libraries=[]),
           "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "A0")]},
          "read_gas", MQ9_SKETCH)


# ---------------------------------------------------------------- 9. Grove UV sensor (analog)
UV_SKETCH = """
// Grove UV sensor on A0. The wiki's formula: illumination intensity = 307 * Vsig, with Vsig in volts from the SIG pin.
// The Uno's ADC is referenced to 5 V here. Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int UV_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(UV_PIN);
  float vsig = raw * 5.0 / 1023.0;
  float intensity = 307.0 * vsig;
  Serial.print("Vsig = ");
  Serial.print(vsig);
  Serial.print(" V, intensity = ");
  Serial.println(intensity);
  delay(500);
}
"""
emit_part("seeed-grove-uv-sensor",
          grove_build("Seeed Grove UV sensor (analog).", 20.0, 20.0, "blue", ["SIG", "NC", "VCC", "GND"],
                      body=['kit.box("uv_window", 8.0, 6.0, 1.5, 0, 4.0, BT, P["plastic"], 0.4)',
                            'kit.part_anchor("uv_window", 0, 4.0, BT + 1.5)']),
          {"name": "Grove UV sensor (analog)", "category": "sensor", "camera": CAMERA,
           "summary": "A UV photodetector on a Grove module. The analog output rises with UV light, and the wiki gives a formula to turn it into an intensity.",
           "interfaces": ["Analog"],
           "specs": [["Operating voltage", "3.0 to 5.1 V, 5.0 V typical (wiki table)"],
                     ["Current", "0.31 mA (wiki table)"],
                     ["Response wavelength", "240 to 370 nm (wiki table)"],
                     ["Output", "analog voltage on SIG, read on A0 (wiki)"]],
           "pins": [P_("SIG", "SIG", "sig_out", "Analog output: a voltage that rises with UV intensity (wiki). The wiki reads it on A0.", drives_v="vcc"),
                    P_("NC", "NC", "nc", "Not used, per the wiki's direct-wiring table."),
                    P_("VCC", "VCC", "power", "Supply, 3.0 to 5.1 V (wiki table). Use the Uno's 5V pin.", accepts=[3.0, 5.1]),
                    P_("GND", "GND", "gnd", "Ground.")],
           "parts": [part("uv_window", "UV window", "The optical window over the UV photodetector. It passes 240 to 370 nm (wiki table).")],
           "gotchas": ["The wiki's formula is 307 times Vsig, and it gives mW/m2 (the wiki also divides it by 200 for a UV index). Quote the number as the wiki's value, not as a calibrated reading.",
                       "The sketch assumes a 5 V ADC reference. On a 3.3 V board the same formula needs a different reference voltage.",
                       "The response covers 240 to 370 nm only (wiki table). Light outside that band is outside the sensor's stated range.",
                       "The wiki gives 3.0 to 5.1 V as the operating range, so wire VCC to the Uno's 5V pin."],
           "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The UV window is a simplified box placed by eye.",
           "sources": [src("Grove-UV_Sensor", "3.0 to 5.1 V operating voltage, 0.31 mA current, 240 to 370 nm response, analog SIG output, the 307 * Vsig formula, A0 wiring")],
           "code": dict(title="Print UV intensity from A0", fqbn="arduino:avr:uno", libraries=[]),
           "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "A0")]},
          "read_uv", UV_SKETCH)


# ---------------------------------------------------------------- 10. Grove dust sensor (digital, low pulse occupancy)
DUST_SKETCH = """
// Grove dust sensor on D8. The wiki's method: add up the LOW time of the output over 30 seconds and turn it into a ratio.
// The concentration curve is the wiki's own fit to the datasheet curve (its unit is the one the wiki gives).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D8 (NC not used).

const int DUST_PIN = 8;
const unsigned long SAMPLE_MS = 30000;

unsigned long lowPulseTime = 0;
unsigned long startTime = 0;

void setup() {
  pinMode(DUST_PIN, INPUT);
  Serial.begin(9600);
  startTime = millis();
}

void loop() {
  unsigned long duration = pulseIn(DUST_PIN, LOW);
  lowPulseTime += duration;

  if (millis() - startTime > SAMPLE_MS) {
    float ratio = lowPulseTime / (SAMPLE_MS * 10.0);   // percent of the 30 s window spent LOW
    float concentration = 1.1 * pow(ratio, 3) - 3.8 * pow(ratio, 2) + 520 * ratio + 0.62;
    Serial.print(lowPulseTime);
    Serial.print(",");
    Serial.print(ratio);
    Serial.print(",");
    Serial.println(concentration);
    lowPulseTime = 0;
    startTime = millis();
  }
}
"""
emit_part("seeed-grove-dust-sensor",
          grove_build("Seeed Grove dust sensor (digital, low pulse occupancy).", 59.0, 45.0, "blue", ["SIG", "NC", "VCC", "GND"],
                      body=['kit.box("chamber", 40.0, 36.0, 20.0, 0, 0, BT, P["white"], 0.5)',
                            'kit.box("vent", 22.0, 12.0, 1.0, 0, 0, BT + 20.0, P["mesh"], 0.2)',
                            'kit.part_anchor("chamber", 0, 0, BT + 10.0)',
                            'kit.part_anchor("vent", 0, 0, BT + 20.0)']),
          {"name": "Grove dust sensor (digital)", "category": "sensor", "camera": CAMERA,
           "summary": "A particle counter that measures how long its digital output stays LOW over 30 seconds. More dust means more LOW time.",
           "interfaces": ["Digital"],
           "specs": [["VCC", "4.75 to 5.75 V (wiki table)"],
                     ["Standby current supply", "90 mA (wiki table)"],
                     ["Detectable range", "0 to 28,000 pcs/liter, or 0 to 8000 pcs/0.01 cf (wiki table)"],
                     ["Output", "negative logic digital: HIGH over 4.0 V (Rev.2) or 4.5 V in the later revision, LOW under 0.7 V (wiki)"],
                     ["Particle size", "detects particles larger than 1 um (wiki table)"],
                     ["Dimensions", "59 x 45 x 22 mm (wiki table)"],
                     ["Operating temperature", "0 to 45 C (wiki table)"]],
           "pins": [P_("SIG", "SIG", "sig_out", "Digital output: a negative-logic pulse train, with the LOW time showing dust density (wiki). The wiki wires it to D8.", drives_v="vcc"),
                    P_("NC", "NC", "nc", "Not used, per the wiki's direct-wiring table."),
                    P_("VCC", "VCC", "power", "Supply, 4.75 to 5.75 V (wiki table). Use the Uno's 5V pin.", accepts=[4.75, 5.75]),
                    P_("GND", "GND", "gnd", "Ground.")],
           "parts": [part("chamber", "Sensing chamber", "A chamber where air is drawn through by a built-in heater (wiki: self-aspirated airflow). The output's LOW time reflects the particle count."),
                     part("vent", "Air vent", "The inlet grille on the top of the chamber.")],
           "gotchas": ["The output is not a concentration. It is a pulse train, and the wiki's demo turns the LOW time over 30 seconds into a ratio.",
                       "It is wired to D8 in the wiki's demo, and the sketch uses pulseIn on that pin. Use the same pin in the sketch.",
                       "The wiki's operating temperature is 0 to 45 C, and it uses a built-in heater. Do not expect good readings in very hot or cold rooms.",
                       "The wiki says the factory default configuration must not be changed. Leave the on-board settings alone."],
           "model_notes": "The wiki gives 59 x 45 x 22 mm as the overall size. The board is the 59 x 45 mm footprint, and the chamber is a simplified box and vent placed by eye.",
           "sources": [src("Grove-Dust_Sensor", "VCC 4.75 to 5.75 V, 90 mA standby table, negative-logic output thresholds, 0 to 45 C, 59 x 45 x 22 mm dimensions, D8 wiring, LOW-time over 30 s method and the wiki's concentration curve")],
           "code": dict(title="Read the dust ratio on D8", fqbn="arduino:avr:uno", libraries=[]),
           "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D8")]},
          "read_dust", DUST_SKETCH)


# ---------------------------------------------------------------- 11. Grove digital light sensor (TSL2561, I2C)
LIGHT_SKETCH = """
// Grove digital light sensor (TSL2561) on the I2C bus. The wiki gives its I2C address as 0x29.
// This sketch uses only the Wire library: it scans the bus and reports every address that answers.
// Wiring: VCC -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL.

#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  bool found = false;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("device at 0x");
      if (addr < 16) {
        Serial.print("0");
      }
      Serial.println(addr, HEX);
      found = true;
    }
  }
  if (!found) {
    Serial.println("no devices");
  }
  delay(2000);
}
"""
emit_part("seeed-grove-digital-light-sensor",
          grove_build("Seeed Grove digital light sensor (TSL2561, I2C).", 20.0, 20.0, "blue", ["SDA", "SCL", "VCC", "GND"],
                      body=['kit.box("tsl2561", 3.5, 3.5, 1.0, 0, -1.0, BT, P["ic"], 0.05)',
                            'kit.box("sensor_window", 4.0, 2.0, 0.6, 0, 2.5, BT + 1.0, P["plastic"], 0.1)',
                            'kit.part_anchor("tsl2561", 0, -1.0, BT + 1.0)',
                            'kit.part_anchor("sensor_window", 0, 2.5, BT + 1.0)']),
          {"name": "Grove digital light sensor (TSL2561, I2C)", "category": "sensor", "camera": CAMERA,
           "summary": "A digital light sensor with a TSL2561 chip. It reports light level over I2C, so it needs no analog pin.",
           "interfaces": ["I2C"],
           "specs": [["Supply voltage", "3.3 to 5.1 V (wiki table)"],
                     ["I2C address", "0x29 (wiki)"],
                     ["I2C speed", "up to 400 kHz, Fast-Mode (wiki)"],
                     ["Resolution", "16-bit digital output (wiki)"],
                     ["Operating temperature", "-30 to 70 C (wiki table)"]],
           "pins": [P_("SDA", "SDA", "io", "I2C data line (wiki). Connect to the Uno's SDA pin (A4 on the classic Uno)."),
                    P_("SCL", "SCL", "io", "I2C clock line (wiki). Connect to the Uno's SCL pin (A5 on the classic Uno)."),
                    P_("VCC", "VCC", "power", "Supply, 3.3 to 5.1 V (wiki table). Use the Uno's 5V pin.", accepts=[3.3, 5.1]),
                    P_("GND", "GND", "gnd", "Ground.")],
           "parts": [part("tsl2561", "TSL2561 light-to-digital converter", "A light-to-digital converter with two light channels, controlled over I2C (wiki: sixteen registers and a command register)."),
                     part("sensor_window", "Light window", "The window over the photodiodes. It passes the light the sensor reads.")],
           "gotchas": ["The wiki gives I2C address 0x29. If the bus scan finds nothing, check SDA and SCL before you check the chip.",
                       "The wiki's table gives a 3.3 V to 5.1 V supply, and the module has its own regulator (XC6206 per the wiki). Wire it to the Uno's 5V pin.",
                       "The sketch only scans the bus. Reading light levels needs the TSL2561 register map, which is not in this module's wiki page."],
           "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The chip and light window are simplified boxes placed by eye.",
           "sources": [src("Grove-Digital_Light_Sensor", "TSL2561 chip, I2C address 0x29, Fast-Mode 400 kHz, 16-bit output, 3.3 to 5.1 V supply table, -30 to 70 C range, two I2C lines")],
           "code": dict(title="Scan the I2C bus for the sensor", fqbn="arduino:avr:uno", libraries=[]),
           "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SDA", "SDA"), UNO_W("SCL", "SCL")]},
          "scan_i2c", LIGHT_SKETCH)
