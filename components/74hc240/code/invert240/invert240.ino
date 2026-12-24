// 74HC240: drive 1A1 from D2 and read the inverted 1Y1 on D4.
// Wiring: 1A1 -> D2, 1Y1 -> D4, 1OE -> GND, VCC -> 5V, GND -> GND (tie unused inputs to GND)

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(2, v); delay(2);
    Serial.print("A = "); Serial.print(v); Serial.print("  Y = "); Serial.println(digitalRead(4));
  }
  delay(1000);
}
