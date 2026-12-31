// Read the analog output on A0 and print the voltage (5 V reference on the Uno).
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.println(volts, 3);
  delay(200);
}
