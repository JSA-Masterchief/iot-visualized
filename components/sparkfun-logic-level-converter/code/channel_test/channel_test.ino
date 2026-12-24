// Level converter channel test: the Uno's D2 (5 V side, HV1) is toggled once a second.
// Watch LV1 with a meter, or with a 3.3 V device's input: it follows D2 at 3.3 V.
// Wiring: HV -> 5V, LV -> 3V3, GND -> GND, HV1 -> D2

const int TEST_PIN = 2;

void setup() {
  pinMode(TEST_PIN, OUTPUT);
}

void loop() {
  digitalWrite(TEST_PIN, HIGH);
  delay(1000);
  digitalWrite(TEST_PIN, LOW);
  delay(1000);
}
