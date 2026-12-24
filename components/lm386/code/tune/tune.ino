// Play a short tune into an LM386.
// Wiring: D8 -> 10 kOhm -> 10 kOhm pot -> +INPUT; -INPUT, GND -> GND; VS -> 5-9 V;
//         VOUT -> 250 uF -> speaker -> GND

const int NOTES[] = {262, 294, 330, 349, 392, 440, 494, 523};

void setup() {}

void loop() {
  for (int i = 0; i < 8; i++) { tone(8, NOTES[i], 180); delay(220); }
  noTone(8);
  delay(1000);
}
