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
