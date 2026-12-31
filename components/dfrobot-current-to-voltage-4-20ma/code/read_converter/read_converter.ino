// Read the SEN0262 4-20 mA converter on A0 and print the volts.
// The wiki says 0 to 25 mA becomes 0 to 3 V, linearly. The sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("volts ");
  Serial.println(volts, 3);
  delay(500);
}
