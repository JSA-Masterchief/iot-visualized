// Read the SEN0213 analog output on A0 and print the voltage. The wiki gives 0 to 3.3 V on this output.
// Counting the peaks over time gives a rate; the wiki gives no formula, so this sketch prints the raw voltage.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.println(volts, 3);
  delay(20);
}
