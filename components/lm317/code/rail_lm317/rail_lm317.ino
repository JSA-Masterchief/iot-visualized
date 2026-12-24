// Measure a regulator's output on A0 (keep it at or below 5 V).
// Wiring: regulator OUT -> A0; regulator GND -> Arduino GND

const float EXPECTED = 5.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("output ");
  Serial.print(v, 2);
  Serial.print(" V (expected ");
  Serial.print(EXPECTED, 2);
  Serial.println(" V)");
  delay(500);
}
