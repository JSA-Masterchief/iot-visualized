// Read the KY-054 phototransistor module on A5 (Joy-IT Arduino wiring: Signal to A5).
// More light gives a different output voltage; the module has a fixed 10 kOhm resistor in the circuit.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A5);
  Serial.print("brightness reading: ");
  Serial.print(raw);
  Serial.print("  (");
  Serial.print(raw * 5.0 / 1023.0, 2);
  Serial.println(" V)");
  delay(500);
}
