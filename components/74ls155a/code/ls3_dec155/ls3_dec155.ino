// 74LS155A dual 2-to-4 decoder: decoder 1 with its data input 1C held HIGH, so the selected output goes LOW.
// Wiring: A (pin 13) -> D2, B (pin 3) -> D3, 1C (pin 1) -> 5V, 1G (pin 2) -> GND (enabled),
// 1Y0, 1Y1, 1Y2, 1Y3 (pins 7, 6, 5, 4) -> D4, D5, D6, D7. 2G (pin 14) -> 5V (disabled), 2C (pin 15) -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  for (int p = 4; p <= 7; p++) pinMode(p, INPUT);
}

void loop() {
  for (int s = 0; s < 4; s++) {
    digitalWrite(2, s & 1);
    digitalWrite(3, (s >> 1) & 1);
    delay(5);
    Serial.print("select "); Serial.print(s);
    Serial.print(" -> 1Y0..1Y3 = ");
    for (int p = 4; p <= 7; p++) Serial.print(digitalRead(p));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
