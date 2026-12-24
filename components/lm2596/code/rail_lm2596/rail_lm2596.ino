// Measure a regulator's output on A0 (through a divider if above 5 V).
// Wiring: OUT -> 10 kOhm -> A0 -> 10 kOhm -> GND (halves the voltage); regulator GND -> Arduino GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0 * 2.0;
  Serial.print(v, 2); Serial.println(" V");
  delay(500);
}
