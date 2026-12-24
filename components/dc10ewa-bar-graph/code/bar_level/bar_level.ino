// Light the bar graph from left to right, one bar at a time.
// Bar n is driven from pin D(n+1): D2 = bar 1 ... D11 = bar 10. All cathodes are on GND.

const int BARS = 10;

void setup() {
  for (int i = 0; i < BARS; i++) {
    pinMode(i + 2, OUTPUT);
    digitalWrite(i + 2, LOW);
  }
}

void loop() {
  for (int i = 0; i < BARS; i++) {
    digitalWrite(i + 2, HIGH);
    delay(120);
  }
  for (int i = BARS - 1; i >= 0; i--) {
    digitalWrite(i + 2, LOW);
    delay(120);
  }
}
