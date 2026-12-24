// 74HC244: 1A1 in from D2, 1Y1 out to D4.
// Wiring: 1OE -> GND, 1A1 <- D2, 1Y1 -> D4, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 2; v++) { digitalWrite(2, v); delay(5); Serial.print(v); Serial.print(" -> "); Serial.println(digitalRead(4)); }
  delay(1000);
}
