// 74HC251: pick each of the eight data bits with the 3-bit address A (LSB), B, C (MSB). Y should match the bit.
// Wiring: A (pin 11) -> D2, B (pin 10) -> D3, C (pin 9) -> D4, Y (pin 5) -> D5,
// D0 (pin 4) -> D6, D1 (pin 3) -> D7, D2 (pin 2) -> D8, D3 (pin 1) -> D9,
// D4 (pin 15) -> D10, D5 (pin 14) -> D11, D6 (pin 13) -> D12, D7 (pin 12) -> D13, OE (pin 7) -> GND, VCC -> 5V, GND -> GND.
// Data pattern below: bit 0 = 0, bit 1 = 1, bit 2 = 0, bit 3 = 1, bit 4 = 1, bit 5 = 0, bit 6 = 0, bit 7 = 1.

const int dataPin[8] = {6, 7, 8, 9, 10, 11, 12, 13};
const int dataBit[8] = {0, 1, 0, 1, 1, 0, 0, 1};

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  for (int i = 0; i < 8; i++) {
    pinMode(dataPin[i], OUTPUT);
    digitalWrite(dataPin[i], dataBit[i]);
  }
}

void loop() {
  for (int addr = 0; addr < 8; addr++) {
    digitalWrite(2, addr & 1);
    digitalWrite(3, (addr >> 1) & 1);
    digitalWrite(4, (addr >> 2) & 1);
    delay(3);
    Serial.print("address "); Serial.print(addr);
    Serial.print(" expect "); Serial.print(dataBit[addr]);
    Serial.print(" got "); Serial.println(digitalRead(5));
  }
  delay(2000);
}
