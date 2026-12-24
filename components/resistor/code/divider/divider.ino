// Two resistors as a voltage divider, measured on A0.
// Wiring: 5V -> R1 (220 Ohm) -> A0 -> R2 (220 Ohm) -> GND
// Expected: Vout = 5 V * R2 / (R1 + R2) = 2.5 V

const float R1 = 220.0, R2 = 220.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float measured = analogRead(A0) * 5.0 / 1023.0;
  float expected = 5.0 * R2 / (R1 + R2);
  Serial.print("measured ");
  Serial.print(measured, 2);
  Serial.print(" V, expected ");
  Serial.print(expected, 2);
  Serial.println(" V");
  delay(500);
}
