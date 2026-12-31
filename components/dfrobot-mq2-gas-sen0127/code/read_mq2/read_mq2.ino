// Read the MQ-2 gas sensor on A0 and print the output voltage.
// The output is analog: a higher gas level gives a higher reading. Calibrate against clean air before you trust it.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("output volts ");
  Serial.println(volts, 3);
  delay(1000);
}
