// Firefly jar: four LEDs on PWM pins each fade toward a random brightness, then pick another.
// Wiring: LED anodes through 220 Ohm to D3, D5, D6, D9; cathodes to GND_1

const int PINS[4] = {3, 5, 6, 9};
int level[4];
int target[4];
const int STEP = 2;

void setup() {
  randomSeed(analogRead(A5));
  for (int i = 0; i < 4; i++) {
    pinMode(PINS[i], OUTPUT);
    level[i] = random(0, 256);
    target[i] = random(0, 256);
  }
}

void loop() {
  for (int i = 0; i < 4; i++) {
    if (level[i] < target[i]) level[i] = min(level[i] + STEP, target[i]);
    else if (level[i] > target[i]) level[i] = max(level[i] - STEP, target[i]);
    else target[i] = random(0, 256);                // reached it: pick a new brightness
    analogWrite(PINS[i], level[i]);
  }
  delay(20);
}
