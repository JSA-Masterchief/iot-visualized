// Drive the four B-side channels of the KY-051 level shifter from an Uno (5 V on VCCb).
// Joy-IT's example wiring is Uno pins 3, 4, 5, 6 to B1..B4; the A side (3.3 V) shows the same pattern.
const int PINS[4] = {3, 4, 5, 6};

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(PINS[i], OUTPUT);
  }
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(PINS[i], HIGH);
    delay(250);
    digitalWrite(PINS[i], LOW);
  }
}
