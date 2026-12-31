// Read the SEN0175 ML8511 UV sensor on A0 and print the volts.
// The wiki gives a 1.0 V to 2.8 V output and no UV conversion, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("UV volts ");
  Serial.println(volts, 3);
  delay(500);
}
