// Blink the Grove red LED on D2 (yellow lead). The wiki: digitalWrite(2, HIGH) turns the LED on.
// The module's pin table gives 3.3 V on the red lead, so it is wired to the Uno's 3V3 pin here.
// Wiring: VCC -> 3V3, GND -> GND, SIG -> D2 (NC not used).
const int LED_PIN = 2;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
}
