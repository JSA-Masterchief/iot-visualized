// Read the SEN0287 AC current converter on A0 and print the volts.
// The wiki gives 0.2 V to 2.8 V for the output and no formula to amps, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("volts ");
  Serial.println(volts, 3);
  delay(500);
}
