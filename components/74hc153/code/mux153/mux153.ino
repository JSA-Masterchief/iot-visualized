// 74HC153 half 1: select each of the four inputs in turn and read it on D4.
// Wiring: A -> D2, B -> D3, 1G -> GND, 1Y -> D4, 1C0..1C3 -> switches or fixed levels, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int ch = 0; ch < 4; ch++) {
    digitalWrite(2, ch & 1); digitalWrite(3, (ch >> 1) & 1); delay(1);
    Serial.print("1C"); Serial.print(ch); Serial.print(" = "); Serial.print(digitalRead(4)); Serial.print("   ");
  }
  Serial.println();
  delay(500);
}
