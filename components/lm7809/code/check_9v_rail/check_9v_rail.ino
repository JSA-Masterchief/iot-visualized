// Measure the output through a divider: 10 kOhm from OUT to A0, 4.7 kOhm from A0 to GND.
// Ratio 4.7 kOhm / (10 kOhm + 4.7 kOhm) = 0.3197, so a 9.0 V output reads about 2.9 V on A0.
// Wiring: input supply -> IN (pin 1), GND (pin 2) -> GND, OUT (pin 3) -> 10 kOhm -> A0, A0 -> 4.7 kOhm -> GND.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float v = adc / 0.3197;
  Serial.print("9 V rail output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
