// Read amplifier 1 output (1OUT, pin 5) on A0 and print it in volts.
// Wiring: 1OUT -> A0, VCC (pin 14) -> 5V, GND (pin 7) -> GND.
// The inputs are current inputs: build the input network from the datasheet so that the input carries a current.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("1OUT = ");
  Serial.print(raw * 5.0 / 1023.0, 3);
  Serial.println(" V");
  delay(500);
}
