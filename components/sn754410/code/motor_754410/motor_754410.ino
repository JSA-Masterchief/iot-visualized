// One DC motor on an SN754410 (same wiring as the L293D).
// Wiring: 1,2EN -> D9, 1A -> D7, 2A -> D8, VCC1 -> 5V, VCC2 -> motor supply, GNDs -> GND, motor across 1Y/2Y

void setup() {
  pinMode(9, OUTPUT); pinMode(7, OUTPUT); pinMode(8, OUTPUT);
}

void loop() {
  digitalWrite(7, HIGH); digitalWrite(8, LOW); analogWrite(9, 200); delay(2000);
  analogWrite(9, 0); delay(500);
  digitalWrite(7, LOW); digitalWrite(8, HIGH); analogWrite(9, 200); delay(2000);
  analogWrite(9, 0); delay(500);
}
