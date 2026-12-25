// Read the EC signal board output on A0 and print the voltage.
// The wiki gives no formula from voltage to conductivity, so this sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("EC signal volts ");
  Serial.println(volts, 3);
  delay(1000);
}
