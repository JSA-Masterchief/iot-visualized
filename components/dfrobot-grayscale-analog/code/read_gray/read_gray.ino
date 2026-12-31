// Read the DFR0022 grayscale sensor on A0 and print the raw count and the voltage.
// The wiki gives no output voltage range, so the sketch shows the raw count as well.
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
  delay(500);
}
