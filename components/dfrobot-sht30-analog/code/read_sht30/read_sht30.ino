// Read the DFR0588 analog SHT30 module: RH on A0 and T on A1, printed as volts.
// The wiki gives 0.3 V to 2.7 V for both outputs and no conversion formula, so only volts are printed.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float rhVolts = analogRead(A0) * 5.0 / 1023.0;
  float tVolts = analogRead(A1) * 5.0 / 1023.0;
  Serial.print("RH volts ");
  Serial.print(rhVolts, 3);
  Serial.print("  T volts ");
  Serial.println(tVolts, 3);
  delay(1000);
}
