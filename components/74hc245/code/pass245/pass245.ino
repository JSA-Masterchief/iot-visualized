// 74HC245 with DIR high: whatever is on A1 appears on B1.
// Wiring: DIR -> 5V, OE -> GND, A1 -> D2, B1 -> D4, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 2; v++) { digitalWrite(2, v); delay(5); Serial.print(v); Serial.print(" -> "); Serial.println(digitalRead(4)); }
  delay(1000);
}
