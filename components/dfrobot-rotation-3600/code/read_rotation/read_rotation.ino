// Read the DFR0058 multi-turn analog sensor on A0 and print the raw count and the voltage.
// The analog voltage covers 3600 degrees, so turn counting is left to the reader.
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
  delay(300);
}
