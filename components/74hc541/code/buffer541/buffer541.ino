// 74HC541: A1 in from D2, Y1 out to D4.
// Wiring: OE1, OE2 -> GND, A1 <- D2, Y1 -> D4, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 2; v++) { digitalWrite(2, v); delay(5); Serial.print(v); Serial.print(" -> "); Serial.println(digitalRead(4)); }
  delay(1000);
}
