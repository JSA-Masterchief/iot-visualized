// 74HC253: selector 1 (1C0 to 1C3, output 1Y). A is the LSB and B the MSB of the address.
// Wiring: A (pin 14) -> D2, B (pin 2) -> D3, 1C0 (pin 6) -> D4, 1C1 (pin 5) -> D5, 1C2 (pin 4) -> D6, 1C3 (pin 3) -> D7,
// 1Y (pin 7) -> D8, 1OE (pin 1) -> GND (enabled), 2OE (pin 15) -> 5V (disabled), 2C0 to 2C3 tied LOW, VCC -> 5V, GND -> GND.
// Data pattern: 1C0 = 1, 1C1 = 0, 1C2 = 1, 1C3 = 0.

const int dataBit[4] = {1, 0, 1, 0};

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  for (int i = 0; i < 4; i++) {
    pinMode(4 + i, OUTPUT);
    digitalWrite(4 + i, dataBit[i]);
  }
  pinMode(8, INPUT);
}

void loop() {
  for (int addr = 0; addr < 4; addr++) {
    digitalWrite(2, addr & 1);
    digitalWrite(3, (addr >> 1) & 1);
    delay(3);
    Serial.print("address "); Serial.print(addr);
    Serial.print(" expect "); Serial.print(dataBit[addr]);
    Serial.print(" got "); Serial.println(digitalRead(8));
  }
  delay(2000);
}
