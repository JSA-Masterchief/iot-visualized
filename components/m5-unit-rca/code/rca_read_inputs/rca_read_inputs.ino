// Unit RCA: two analog inputs (docs: AIN-1 and AIN-2) on the Grove yellow and white wires.
// Wiring: Grove black to GND, red to 5V, yellow (AIN-2) to A1, white (AIN-1) to A0.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int ain1 = analogRead(A0);
  int ain2 = analogRead(A1);
  Serial.print("AIN-1 ");
  Serial.print(ain1);
  Serial.print("   AIN-2 ");
  Serial.println(ain2);
  delay(200);
}
