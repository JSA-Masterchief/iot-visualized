// Read the SEN-Moisture soil probe on A0. A higher voltage means wetter soil (Joy-IT manual).
// The probes corrode if left in damp soil for a long time: power the module only while measuring.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("A0 = ");
  Serial.print(raw);
  Serial.print("  (");
  Serial.print(raw * 5.0 / 1023.0, 2);
  Serial.println(" V)");
  delay(1000);
}
