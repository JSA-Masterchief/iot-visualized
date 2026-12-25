// 74HCT139: decoder 1 is enabled (1G tied LOW). Outputs are active LOW; the chosen one reads LOW.
// Wiring: 1A (pin 2) -> D2, 1B (pin 3) -> D3, 1Y0 (pin 4) -> D4, 1Y1 (pin 5) -> D5, 1Y2 (pin 6) -> D6, 1Y3 (pin 7) -> D7,
// 1G (pin 1) -> GND, decoder 2 tied off (2G to 5V, 2A and 2B to GND), VCC -> 5V, GND -> GND.
// Expected: address 0 makes 1Y0 LOW, address 1 makes 1Y1 LOW, address 2 makes 1Y2 LOW, address 3 makes 1Y3 LOW.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  for (int p = 4; p <= 7; p++) pinMode(p, INPUT);
  for (int addr = 0; addr < 4; addr++) {
    digitalWrite(2, addr & 1);        // A (low bit)
    digitalWrite(3, (addr >> 1) & 1); // B (high bit)
    delay(5);
    Serial.print("addr "); Serial.print(addr);
    Serial.print("  Y0="); Serial.print(digitalRead(4));
    Serial.print(" Y1="); Serial.print(digitalRead(5));
    Serial.print(" Y2="); Serial.print(digitalRead(6));
    Serial.print(" Y3="); Serial.println(digitalRead(7));
  }
}

void loop() {}
