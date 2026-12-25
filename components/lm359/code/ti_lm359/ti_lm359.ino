// Read one LM359 Norton amplifier output (VOUT A, pin 2) on A0 and print it in volts.
// Wiring: VOUT A -> A0, V+ (pin 12) -> 5V, GND A and GND B -> GND.
// The inputs are current inputs (IIN pins): feed them a current through the network from the datasheet, not a voltage.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("VOUT A = ");
  Serial.print(raw * 5.0 / 1023.0, 3);
  Serial.println(" V");
  delay(500);
}
