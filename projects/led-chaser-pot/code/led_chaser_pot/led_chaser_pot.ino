// LED chaser: five LEDs run back and forth; a pot on A0 sets the speed.
// Wiring: LEDs on D2..D6 through 220 Ohm each, cathodes to GND_1
//         pot CCW -> GND_1, wiper -> A0, CW -> 5V

const int LEDS[5] = {2, 3, 4, 5, 6};
const int POT = A0;

void setup() {
  for (int i = 0; i < 5; i++) pinMode(LEDS[i], OUTPUT);
}

void loop() {
  int delayMs = map(analogRead(POT), 0, 1023, 40, 400);   // fast at one end, slow at the other
  for (int i = 0; i < 5; i++) {
    for (int j = 0; j < 5; j++) digitalWrite(LEDS[j], i == j);
    delay(delayMs);
  }
  for (int i = 3; i >= 1; i--) {
    for (int j = 0; j < 5; j++) digitalWrite(LEDS[j], i == j);
    delay(delayMs);
  }
}
