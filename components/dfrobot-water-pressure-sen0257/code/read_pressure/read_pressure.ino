// Read the SEN0257 analog pressure sensor on A0 and print the volts.
// The wiki gives 0.5 V to 4.5 V for 0 to 1.6 MPa but no formula, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("volts ");
  Serial.println(volts, 3);
  delay(500);
}
