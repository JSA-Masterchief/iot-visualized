// 74HC238: walk addresses 0 to 7. The output for the address goes HIGH, all others stay LOW.
// Wiring: A0 (pin 1) -> D2, A1 (pin 2) -> D3, A2 (pin 3) -> D4, Y0 (pin 15) -> D5 ... Y7 (pin 7) -> D12,
// G0 (pin 4) and G1 (pin 5) -> GND, G2 (pin 6) -> 5V, VCC -> 5V, GND -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  for (int y = 5; y <= 12; y++) pinMode(y, INPUT);
}

void loop() {
  for (int addr = 0; addr < 8; addr++) {
    digitalWrite(2, addr & 1);
    digitalWrite(3, (addr >> 1) & 1);
    digitalWrite(4, (addr >> 2) & 1);
    delay(2);
    Serial.print("address "); Serial.print(addr); Serial.print(" -> HIGH output: ");
    for (int i = 0; i < 8; i++) {
      if (digitalRead(5 + i) == HIGH) { Serial.print("Y"); Serial.print(i); }
    }
    Serial.println();
  }
  delay(2000);
}
