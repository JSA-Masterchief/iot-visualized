// Read the SEN0169 industrial pH signal board on A0 and print the volts.
// The wiki gives no pH-to-voltage formula, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("pH signal volts ");
  Serial.println(volts, 3);
  delay(1000);
}
