// 74HC04: drive 1A from D2 and read the inverted 1Y on D4.
// Wiring: 1A -> D2, 1Y -> D4, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(2, v); delay(5);
    Serial.print(v); Serial.print(" -> "); Serial.println(digitalRead(4));
  }
  delay(1000);
}
