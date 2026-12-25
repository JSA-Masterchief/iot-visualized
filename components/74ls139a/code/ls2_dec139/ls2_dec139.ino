// 74LS139A decoder 1: enable 1G on D2 (LOW = on), select A on D3 (low bit), select B on D4 (high bit).
// Outputs 1Y0..1Y3 are on D5..D8 and are active LOW.
// Wiring: 1G -> D2, 1A -> D3, 1B -> D4, 1Y0 -> D5, 1Y1 -> D6, 1Y2 -> D7, 1Y3 -> D8,
// 2G tied to 5V (decoder 2 off), 2A and 2B tied to GND, VCC -> 5V, GND -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  for (int p = 5; p <= 8; p++) pinMode(p, INPUT);
  digitalWrite(2, LOW);
}

void loop() {
  for (int sel = 0; sel < 4; sel++) {
    digitalWrite(3, sel & 1);
    digitalWrite(4, (sel >> 1) & 1);
    delay(5);
    Serial.print("select="); Serial.print(sel);
    Serial.print("  outputs(0..3)=");
    for (int p = 5; p <= 8; p++) Serial.print(digitalRead(p));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
