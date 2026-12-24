// Measure the voltage after a series Schottky (reverse-polarity protection).
// Wiring: supply + -> 1N5819 anode; cathode -> load and -> A0 (keep it at 5 V or less)

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("after the diode: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
