// Read the SEN-Pressure10 thin-film pressure sensor on A0.
// The strip changes resistance with force; the board's 510 kOhm resistor turns that into a voltage on S.
// The datasheet says to test actual values after installation, so this sketch only prints the raw voltage.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("S = ");
  Serial.print(raw * 5.0 / 1023.0, 3);
  Serial.println(" V");
  delay(100);
}
