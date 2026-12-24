"""Batch: Seeed Grove modules (part 2): water sensor, buzzer, touch sensor, chainable RGB LED.

Facts come from the Seeed wiki pages (pin, voltage, output and wiring notes), read before writing each entry.
Board outlines are approximate unless the wiki gives a size (none of these four gives one). The chainable LED
uses the Arduino library "Grove - Chainable RGB LED" (exact Library Manager name, found with arduino-cli lib search).

    python tools/gen/batch_seeed_2.py      (from the repo root; writes components/<id>/)
"""
from common import S, pin, part, emit

WIKI = "https://wiki.seeedstudio.com/"
BT = 1.6
UNO = "arduino-uno-r3"
PCB = {"blue": (0.03, 0.14, 0.42), "green": (0.04, 0.32, 0.10), "black": (0.02, 0.02, 0.025)}


def P_(pid, name, kind, text, tags=(), **kw):
    return pin(pid, name, kind, text, list(tags), **kw)


def UNO_W(pid, to, tie=False):
    return dict(pin=pid, to=f"{UNO}:{to}", **({"tie": True} if tie else {}))


def grove_build(doc, W, H, colour, pins4, body=()):
    y = -H / 2 + 3.0
    L = [f'"""{doc} Units: mm. Z up, board bottom at z=0. Outline approximate: the wiki gives no size for this module."""',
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


def entry(cid, build_text, data, sketch_name, sketch):
    emit(cid, build_text, data, sketch_name, sketch)


# ---------------------------------------------------------------- 1. Grove water sensor (digital)
WATER_SKETCH = """
// Grove water sensor on D2. The wiki: the signal reads LOW when there is water on the bare wires, HIGH otherwise.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int WATER_PIN = 2;

void setup() {
  pinMode(WATER_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(WATER_PIN) == LOW) {
    Serial.println("water detected");
  } else {
    Serial.println("dry");
  }
  delay(500);
}
"""
entry("seeed-grove-water-sensor",
      grove_build("Seeed Grove water sensor (digital).", 20.0, 20.0, "blue", ["SIG", "NC", "VCC", "GND"],
                  body=['kit.box("comb_a", 0.6, 12.0, 0.1, -2.0, 4.0, BT, kit.mat("comb_gold", (0.85, 0.7, 0.35), 1, .3), 0.0)',
                        'kit.box("comb_b", 0.6, 12.0, 0.1, 2.0, 4.0, BT, kit.mat("comb_gold", (0.85, 0.7, 0.35), 1, .3), 0.0)',
                        'kit.part_anchor("wires", 0, 4.0, BT + 1.0)']),
      {"name": "Grove water sensor (digital)", "category": "sensor",
       "summary": "Two bare conducting wires that tell you whether they are dry or under water. The output is a plain digital LOW/HIGH.",
       "interfaces": ["Digital"], "camera": [16, 22, 34],
       "specs": [["Working voltage", "4.75 to 5.25 V, 5 V typical (wiki)"], ["Current", "under 20 mA (wiki)"],
                 ["Output", "LOW when water is on the bare wires, HIGH otherwise (wiki)"]],
       "pins": [P_("SIG", "SIG", "sig_out", "Digital output: LOW when water bridges the bare wires, HIGH when they are dry (wiki). The wiki wires it to D2.", drives_v="vcc"),
                P_("NC", "NC", "nc", "Not used, per the wiki's wiring table."),
                P_("VCC", "VCC", "power", "Supply, 4.75 to 5.25 V (wiki). Use the Uno's 5V pin.", accepts=[4.75, 5.25]),
                P_("GND", "GND", "gnd", "Ground.")],
       "parts": [part("wires", "Bare conducting wires", "Two traces with a weak 1 MOhm pull-up on the sensor traces (wiki). Water between them pulls the signal LOW.")],
       "gotchas": ["The wiki says it reads LOW in water: invert your logic if you expect HIGH to mean wet.",
                   "It reports wet or dry only, not how much water. The wiki lists dry, damp and immersed as the states the module indicates.",
                   "Keep the wires bare of insulation: the wiki's design uses the exposed conductors.",
                   "Wire it to 5 V (wiki's 4.75 to 5.25 V range)."],
       "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The two wire traces are simplified strips placed by eye.",
       "sources": [S("Seeed wiki: Grove - Water Sensor", WIKI + "Grove-Water_Sensor/", "LOW-when-wet output, voltage and current table, D2 wiring, 1 MOhm pull-up note")],
       "code": dict(title="Report water on D2", fqbn="arduino:avr:uno", libraries=[]),
       "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")]},
      "report_water", WATER_SKETCH)


# ---------------------------------------------------------------- 2. Grove buzzer (piezo, digital)
BUZZ_SKETCH = """
// Grove buzzer on D6. The wiki: a HIGH output makes the piezo sound; the module has a 2300 +/- 300 Hz resonance.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D6 (NC not used).

const int BUZZER_PIN = 6;

void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
}

void loop() {
  digitalWrite(BUZZER_PIN, HIGH);   // sound on
  delay(500);
  digitalWrite(BUZZER_PIN, LOW);    // sound off
  delay(500);
}
"""
entry("seeed-grove-buzzer",
      grove_build("Seeed Grove buzzer (piezo, digital).", 20.0, 20.0, "blue", ["SIG", "NC", "VCC", "GND"],
                  body=['kit.cyl("piezo", 6.0, 1.2, 0, 2.0, BT, P["steel"], 48)',
                        'kit.part_anchor("piezo", 0, 2.0, BT + 1.2)']),
      {"name": "Grove buzzer (piezo, digital)", "category": "output",
       "summary": "A piezo buzzer on a Grove module. Drive its signal HIGH and it sounds; LOW and it stops.",
       "interfaces": ["Digital"], "camera": [16, 22, 34],
       "specs": [["Operating voltage", "3.3 V or 5 V (wiki)"], ["Sound output", "85 dB or more (wiki)"],
                 ["Resonant frequency", "2300 +/- 300 Hz (wiki)"]],
       "pins": [P_("SIG", "SIG", "sig_in", "Signal: HIGH makes the piezo sound (wiki). The wiki wires it to D6. It needs a driven digital output."),
                P_("NC", "NC", "nc", "Not used, per the wiki's wiring table."),
                P_("VCC", "VCC", "power", "Supply, 3.3 V or 5 V (wiki).", accepts=[3.3, 5.0]),
                P_("GND", "GND", "gnd", "Ground.")],
       "parts": [part("piezo", "Piezo element", "A metal disc on a ceramic element. It makes sound when driven at its resonance, which the wiki gives as 2300 +/- 300 Hz.")],
       "gotchas": ["The wiki says a HIGH output sounds the piezo. A steady HIGH gives a steady tone only if the module's circuit oscillates; the sketch toggles it to make a beep.",
                   "Its 2300 Hz resonance is the loudest frequency. For other tones, use the tone() function on the same pin.",
                   "It is a piezo, not a magnetic coil: it draws little current and needs no transistor.",
                   "The wiki's example wires it to D6."],
       "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The piezo disc is simplified and placed by eye.",
       "sources": [S("Seeed wiki: Grove - Buzzer", WIKI + "Grove-Buzzer/", "piezo description, 3.3 V / 5 V operating voltage, 85 dB sound output, 2300 Hz resonance, D6 wiring")],
       "code": dict(title="Beep on D6", fqbn="arduino:avr:uno", libraries=[]),
       "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D6")]},
      "beep", BUZZ_SKETCH)


# ---------------------------------------------------------------- 3. Grove touch sensor (capacitive, digital)
TOUCH_SKETCH = """
// Grove touch sensor on D2. The output goes HIGH while a finger is on or close to the pad (wiki).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int TOUCH_PIN = 2;

void setup() {
  pinMode(TOUCH_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(TOUCH_PIN) == HIGH) {
    Serial.println("touched");
  } else {
    Serial.println("not touched");
  }
  delay(100);
}
"""
entry("seeed-grove-touch",
      grove_build("Seeed Grove touch sensor (capacitive, digital).", 20.0, 20.0, "blue", ["SIG", "NC", "VCC", "GND"],
                  body=['kit.cyl("pad", 6.0, 0.2, 0, 2.0, BT, P["gold"], 40)',
                        'kit.part_anchor("pad", 0, 2.0, BT + 0.4)']),
      {"name": "Grove touch sensor (capacitive, digital)", "category": "sensor",
       "summary": "A capacitive touch pad on a Grove module. It goes HIGH when a finger touches the pad or stays close to it.",
       "interfaces": ["Digital"], "camera": [16, 22, 34],
       "specs": [["Operating voltage", "2.0 to 5.5 V (wiki)"], ["Current", "about 1.5 to 3 uA at VCC 3 V (wiki)"],
                 ["Response time", "60 to 220 ms (wiki)"], ["Output", "HIGH while touched (wiki)"]],
       "pins": [P_("SIG", "SIG", "sig_out", "Digital output: HIGH while the pad is touched or a finger is near (wiki). The wiki wires it to D2.", drives_v="vcc"),
                P_("NC", "NC", "nc", "Not used, per the wiki's wiring table."),
                P_("VCC", "VCC", "power", "Supply, 2.0 to 5.5 V (wiki).", accepts=[2.0, 5.5]),
                P_("GND", "GND", "gnd", "Ground.")],
       "parts": [part("pad", "Touch pad", "A copper pad. The chip senses the change in capacitance a finger makes, even without direct contact (wiki).")],
       "gotchas": ["It senses a finger close to the pad, not only touch. Expect a short delay (60 to 220 ms) between touch and output.",
                   "The output is HIGH while touched, so an active-high check is correct.",
                   "The wiki lists the output as active high with a CMOS output in its mode table.",
                   "Its supply current is only microamps, so it can stay powered for long periods."],
       "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The pad is a simplified disc placed by eye.",
       "sources": [S("Seeed wiki: Grove - Touch Sensor", WIKI + "Grove-Touch_Sensor/", "capacitive sensing, voltage and current, response time, HIGH-when-touched output, D2 example")],
       "code": dict(title="Touch on D2", fqbn="arduino:avr:uno", libraries=[]),
       "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("SIG", "D2")]},
      "read_touch", TOUCH_SKETCH)


# ---------------------------------------------------------------- 4. Grove chainable RGB LED (P9813), library "Grove - Chainable RGB LED"
CHAIN_SKETCH = """
// Grove chainable RGB LED (P9813) with the library "Grove - Chainable RGB LED" (Library Manager name).
// Wiring: IN connector: VCC -> 5V, GND -> GND, CLK -> D7, DATA -> D8 (the wiki's pins: D7 and D8).
// The OUT connector chains to the next module's IN connector.
#include <ChainableLED.h>

const int CLK_PIN = 7;
const int DATA_PIN = 8;
const int NUM_LEDS = 1;

ChainableLED leds(CLK_PIN, DATA_PIN, NUM_LEDS);

void setup() {
}

void loop() {
  leds.setColorRGB(0, 255, 0, 0);     // red
  delay(500);
  leds.setColorRGB(0, 0, 255, 0);     // green
  delay(500);
  leds.setColorRGB(0, 0, 0, 255);     // blue
  delay(500);
}
"""
entry("seeed-grove-chainable-rgb-led",
      grove_build("Seeed Grove chainable RGB LED (P9813).", 20.0, 20.0, "black", ["GND", "VCC", "CLK", "DATA"],
                  body=['kit.cyl("rgb_led", 2.5, 2.0, 0, 3.0, BT, kit.mat("rgb_dome", (0.85, 0.85, 0.85), 0, .2), 32)',
                        'kit.box("p9813", 3.5, 3.5, 1.0, 0, -4.0, BT, P["ic"], 0.05)',
                        'kit.part_anchor("led", 0, 3.0, BT + 3.0)',
                        'kit.part_anchor("driver", 0, -4.0, BT + 2.0)']),
      {"name": "Grove chainable RGB LED (P9813)", "category": "output",
       "summary": "A full-colour LED with a P9813 driver. Several can be chained, and two wires (clock and data) set every colour.",
       "interfaces": ["two-wire serial (P9813)"], "camera": [16, 22, 34],
       "specs": [["Operating voltage", "5 V (wiki)"], ["Driver", "P9813, three constant-current drivers, 256 levels per colour (wiki)"],
                 ["Interface", "two wires: data and clock (wiki)"], ["Connectors", "IN and OUT, for chaining (wiki)"]],
       "pins": [P_("GND", "GND", "gnd", "Ground."),
                P_("VCC", "VCC", "power", "Supply, 5 V (wiki operating voltage).", accepts=[4.5, 5.5]),
                P_("CLK", "CLK", "sig_in", "Clock line of the two-wire interface. The wiki's demo wires the IN connector to D7 and D8."),
                P_("DATA", "DATA", "sig_in", "Data line. The wiki's demo wires it to D8 (the library takes the clock and data pins as arguments).")],
       "parts": [part("led", "RGB LED", "A full-colour LED. Its red, green and blue channels are driven from the P9813."),
                 part("driver", "P9813 driver", "The chip that stores the colour data and drives the LED's three channels, passing the data on to the next module.")],
       "gotchas": ["The library's example and the wiki's demo use clock on pin 7 and data on pin 8, in that argument order: ChainableLED(clk, data, count).",
                   "The IN connector receives data, and the OUT connector passes it on to the next module (wiki). Connect the chain in that direction.",
                   "The wiki's demo uses the library 'Grove - Chainable RGB LED'. Install it from Library Manager by that name.",
                   "The P9813 is driven from 5 V (wiki), so use the Uno's 5V pin."],
       "model_notes": "The wiki gives no board size, so the 20 x 20 mm outline is approximate. The LED dome and the driver chip are simplified and placed by eye.",
       "sources": [S("Seeed wiki: Grove - Chainable RGB LED", WIKI + "Grove-Chainable_RGB_LED/", "P9813 driver, 5 V operating voltage, two-wire interface, IN/OUT chaining, D7/D8 demo wiring, ChainableLED(clk, data, count) call"),
                   S("Arduino library: Grove - Chainable RGB LED (Library Manager name, Seeed Studio)", "https://github.com/Seeed-Studio/Grove_Chainable_RGB_LED", "library name and the setColorRGB call used in the sketch")],
       "code": dict(title="Cycle red, green and blue", fqbn="arduino:avr:uno", libraries=["Grove - Chainable RGB LED"]),
       "wiring": [UNO_W("VCC", "5V"), UNO_W("GND", "GND_1"), UNO_W("CLK", "D7"), UNO_W("DATA", "D8")]},
      "cycle_colours", CHAIN_SKETCH)
