// Read the DFR0504 isolated analog output on A0 and print the volts.
// The sensor side is powered from the module's isolation output, so it is not wired here.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("isolated volts ");
  Serial.println(volts, 3);
  delay(500);
}
