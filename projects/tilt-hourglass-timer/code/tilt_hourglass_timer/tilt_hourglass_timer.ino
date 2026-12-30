// Tilt hourglass: each flip of the tilt switch starts a 20-second countdown shown by four LEDs.
// Wiring: tilt SIG -> D2, VCC -> 5V, GND -> GND_1
//         LEDs on D3, D4, D5, D6 through 220 Ohm, cathodes to GND_2
//         buzzer SIG -> D8, VCC -> 5V, GND -> GND_3

const int FLIP = 2;
const int LEDS[4] = {3, 4, 5, 6};
const int BEEP = 8;
const unsigned long SECONDS_PER_LED = 5;
int lastState;
bool running = false;
unsigned long startedAt = 0;

void setAll(bool on) {
  for (int i = 0; i < 4; i++) digitalWrite(LEDS[i], on);
}

void setup() {
  pinMode(FLIP, INPUT);
  for (int i = 0; i < 4; i++) pinMode(LEDS[i], OUTPUT);
  lastState = digitalRead(FLIP);
}

void loop() {
  int state = digitalRead(FLIP);
  if (state != lastState) {          // a flip starts it again
    lastState = state;
    running = true;
    startedAt = millis();
    setAll(true);
    delay(200);
  }

  if (running) {
    unsigned long elapsed = (millis() - startedAt) / 1000;
    unsigned long total = 4 * SECONDS_PER_LED;
    if (elapsed >= total) {
      setAll(false);
      tone(BEEP, 2300, 1000);
      running = false;
    } else {
      int lit = 4 - (elapsed / SECONDS_PER_LED);
      for (int i = 0; i < 4; i++) digitalWrite(LEDS[i], i < lit);
    }
  }
  delay(50);
}
