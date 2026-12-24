// Protect A0 from an over-voltage signal with a 5.1 V Zener.
// Wiring: signal -> 1 kOhm -> A0; 1N4733A cathode (band) -> A0, anode -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print(v, 2);
  Serial.println(" V (clamped near 5.1 V)");
  delay(300);
}
