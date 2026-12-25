// Read the capacitive soil sensor on A0 and print the raw count and the voltage.
// The wiki says the output stays between 0 and 3.0 V, so the top of the range is about 3 V.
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
  delay(1000);
}
