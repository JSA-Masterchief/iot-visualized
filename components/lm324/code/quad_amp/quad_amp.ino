// Read the four LM324 outputs on A0-A3.
// Wiring: 1OUT..4OUT -> A0..A3, VCC -> 5V, GND -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 4; i++) { Serial.print(analogRead(A0 + i)); Serial.print(i < 3 ? '\t' : '\n'); }
  delay(250);
}
