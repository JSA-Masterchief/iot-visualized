// 74LS126A: buffer 1. Data 1A on D2, enable 1G on D3 (enabled when high), output 1Y read on D4.
// When the buffer is disabled its output floats, so the pull-up on D4 makes it read 1 whatever 1A is.
// Wiring: 1A -> D2, 1G -> D3, 1Y -> D4, VCC -> 5V, GND -> GND. Other enables tied off; unused data inputs -> GND.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  for (int en = 0; en < 2; en++) {
    for (int a = 0; a < 2; a++) {
      digitalWrite(3, en);
      digitalWrite(2, a);
      delay(5);
      Serial.print("G = "); Serial.print(en);
      Serial.print(en == 1 ? "  (enabled)  " : "  (disabled) ");
      Serial.print("A = "); Serial.print(a);
      Serial.print("  Y = "); Serial.println(digitalRead(4));
    }
  }
  Serial.println();
  delay(3000);
}
