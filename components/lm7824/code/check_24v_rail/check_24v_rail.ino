// Measure the output through a divider: 15 kOhm from OUT to A0, 3.3 kOhm from A0 to GND.
// Ratio 3.3 kOhm / (15 kOhm + 3.3 kOhm) = 0.1803, so a 24.0 V output reads about 4.3 V on A0.
// Wiring: input supply -> IN (pin 1), GND (pin 2) -> GND, OUT (pin 3) -> 15 kOhm -> A0, A0 -> 3.3 kOhm -> GND.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float v = adc / 0.1803;
  Serial.print("24 V rail output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
