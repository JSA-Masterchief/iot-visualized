// Read the output of an op-amp stage on A0 and print it in volts.
// Wiring: OUT1 -> A0, V+ -> 5V, V- -> GND. Build the amplifier circuit from the datasheet's application section first.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("A0 = ");
  Serial.print(raw * 5.0 / 1023.0, 3);
  Serial.println(" V");
  delay(500);
}
