// 74HCT4511 BCD to 7-segment decoder/driver. D0..D3 on D2..D5 (D0 is the least significant bit).
// Segments a..g are read on D6..D12. LT and BL are tied HIGH (no lamp test, no blanking); LE is tied LOW (transparent).
// Segment outputs are active HIGH. The sketch shows digits 0 to 9 and checks the segment pattern for each.
const int BCD_PIN[4] = {2, 3, 4, 5};
const int SEG_PIN[7] = {6, 7, 8, 9, 10, 11, 12};     // a, b, c, d, e, f, g
const unsigned char SEG[10] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(BCD_PIN[i], OUTPUT);
  for (int i = 0; i < 7; i++) pinMode(SEG_PIN[i], INPUT);
}

void loop() {
  for (int d = 0; d < 10; d++) {
    for (int i = 0; i < 4; i++) digitalWrite(BCD_PIN[i], (d >> i) & 1);
    delay(5);
    unsigned char mask = 0;
    for (int i = 0; i < 7; i++) mask |= digitalRead(SEG_PIN[i]) << i;
    Serial.print("digit "); Serial.print(d);
    Serial.print(" segments 0x"); Serial.print(mask, HEX);
    Serial.println(mask == SEG[d] ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
