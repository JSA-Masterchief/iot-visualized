"""Batch: Adafruit Infrared IR Remote Receiver (adafruit5 group, second run, round 15, batch 15).

Same method as batch_adafruit_6.py (whose helpers it imports): geometry from Adafruit's Eagle .brd file, pin labels
from the guide and the Eagle net names, pin texts from the adafruit.com product page and the learn.adafruit.com guide.

    python batch_adafruit_15.py <folder with <repo>/<file>.brd>
"""
from batch_adafruit_6 import (add_board, srcs, part, GND, UNO)

IR_SKETCH = """
// Print the length of each demodulated pulse from the IR remote receiver (a remote's button press shows as a burst).
// Wiring: V+ -> 5V, GND -> GND, Sig -> D2. A decoder library such as IRremote turns these pulses into button codes.

const int PIN_SIG = 2;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_SIG, INPUT);
}

void loop() {
  unsigned long low = pulseIn(PIN_SIG, LOW, 100000UL);   // the receiver idles high and pulls low while a carrier is received
  if (low) {
    Serial.print("pulse low for ");
    Serial.print(low);
    Serial.println(" us");
  }
}
"""

if __name__ == "__main__":
    add_board(
        "adafruit-ir-remote-receiver", "Adafruit-Infrared-IR-Remote-Receiver-PCB", "Adafruit Infrared IR Remote Receiver.brd",
        {"JP3": ["IRH", "IRV", "Sig", "V+", "GND"]}, {"Sig": "SIG", "V+": "VPLUS"},
        "Infrared IR remote receiver, vertical and horizontal (Adafruit, STEMMA JST PH)", "sensor",
        "Two 38KHz IR receiver chips, one vertical and one horizontal, with a slide switch to pick which one drives the signal pin, on a STEMMA JST PH board.",
        ["GPIO"],
        [["Carrier", "38KHz IR remote control signals (guide, product page)"],
         ["Receivers", "two: one vertical, one horizontal, picked with the V / H slide switch (guide)"],
         ["Board", "25.3mm x 17.7mm x 7.1mm (product page)"]],
        ["The board is for 38KHz IR remote control signals only: it will not work for proximity or distance sensing or other frequencies (guide).",
         "The slide switch labeled V and H picks the vertical or horizontal receiver for the Sig pin. IRH and IRV are breakout pads for reading each receiver on its own (guide).",
         "The Sig pin carries the demodulated envelope: your microcontroller still has to decode it (guide).",
         "The JST PH port carries GND (black), V+ (red) and Sig (white) (guide)."],
        srcs("5939", "Adafruit Infrared IR Remote Receiver - STEMMA JST PH 2mm",
             "two selectable IR receiver chips, 38KHz, vertical and horizontal, board dimensions",
             "adafruit-infrared-ir-remote-receiver", "pinouts", "Adafruit Infrared IR Remote Receiver: pinouts",
             "V+, GND, Sig output, V/H selection switch, IRH and IRV pads, JST PH wire colors, signal and power LEDs",
             "Adafruit-Infrared-IR-Remote-Receiver-PCB", "Adafruit Infrared IR Remote Receiver.brd",
             "board outline, holes, the 5-pin header (labels from the guide and Eagle nets) and the switch position"),
        {"IRH": ("sig_out", "Breakout pad for the horizontal infrared receiver's output (guide).", {}),
         "IRV": ("sig_out", "Breakout pad for the vertical infrared receiver's output (guide).", {}),
         "SIG": ("sig_out", "Output signal from the selected receiver: the demodulated IR envelope when a 38KHz signal is received (guide).", {}),
         "VPLUS": ("power", "Power in (V+): give it the same power as your microcontroller's logic level, 5V for an Arduino (guide).", dict(accepts=[3.0, 5.0])),
         "GND": GND},
        [part("switch", "V / H select switch (Eagle file SW1)", "The slide switch that routes the vertical or horizontal receiver to Sig (guide).")],
        {"switch": "SW1"},
        [dict(pin="VPLUS", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SIG", to=f"{UNO}:D2")],
        dict(title="Print IR remote pulse lengths", fqbn="arduino:avr:uno", libraries=[]),
        "print_ir_pulses", IR_SKETCH,
        note="Header pads are named from the guide and the Eagle net names (OUTH, OUTV, SIGNAL, VIN, GND). The two receiver chips are through-hole parts and are drawn as pads, not as bodies.")
