// One buffer of the 74HC125: drive 1A from D2 and the enable from D3, read 1Y on D4 with the pull-up on.
// When the buffer is disabled its output floats, so the pull-up makes it read 1 whatever 1A is.
// Wiring: 1A -> D2, 1OE -> D3, 1Y -> D4, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  for (int en = 0; en < 2; en++) {
    for (int a = 0; a < 2; a++) {
      digitalWrite(3, en); digitalWrite(2, a); delay(2);
      Serial.print("OE pin = "); Serial.print(en);
      Serial.print(en == 0 ? "  (enabled)  " : "  (disabled) ");
      Serial.print("A = "); Serial.print(a);
      Serial.print("  Y = "); Serial.println(digitalRead(4));
    }
  }
  Serial.println();
  delay(3000);
}
