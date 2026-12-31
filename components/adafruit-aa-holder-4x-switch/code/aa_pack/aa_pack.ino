// Measure the pack voltage on A0 through a 1:2 divider (two 10 kOhm resistors) so up to 6.4 V stays under 5 V.
// Wiring: pack + -> 10 kOhm -> A0 -> 10 kOhm -> GND; pack - -> GND.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0 * 2.0;
  Serial.print(v, 2);
  Serial.println(" V");
  delay(1000);
}
