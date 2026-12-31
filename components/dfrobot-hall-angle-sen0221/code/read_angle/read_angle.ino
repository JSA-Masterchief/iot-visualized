// Read the SEN0221 Hall angle sensor on A0 and print the raw count and the voltage.
// The output is a 0 to 5 V ratio over 0 to 360 degrees and wraps around, so the sketch does not count turns.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(200);
}
