// Read the DFR1132 linear Hall sensor on A0 and print the volts.
// The wiki gives no volt-to-gauss formula, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("Hall volts ");
  Serial.println(volts, 3);
  delay(200);
}
