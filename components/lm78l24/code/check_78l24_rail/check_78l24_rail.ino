// Measure the 24 V output through a divider: 22 kOhm from OUT to A0, 4.7 kOhm from A0 to GND.
// Ratio 4700 / (22000 + 4700) = 0.1760, so a 24 V output reads about 4.22 V on A0.
// Wiring: input supply -> IN (pin 3), GND (pin 2) -> GND, OUT (pin 1) -> 22 kOhm -> A0, A0 -> 4.7 kOhm -> GND.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float v = adc / 0.1760;
  Serial.print("24 V rail output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
