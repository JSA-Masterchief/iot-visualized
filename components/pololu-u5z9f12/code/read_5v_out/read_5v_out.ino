// Read the isolated 5 V (out) pin of the Pololu U5Z isolated step-up regulator and print it.
// Wiring: Uno GND -> GNDO (the OUTPUT ground; GNDI stays on the input supply, separate from the Uno), 5V (out) -> A0.
// The regulator input VIN (4.5 V to 5.5 V) comes from its own 5 V supply: that keeps the isolation barrier intact.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("5V (out) = ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
