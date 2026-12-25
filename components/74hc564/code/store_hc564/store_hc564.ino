// 74HC564 octal D flip-flop with inverted 3-state outputs.
// D0..D7 on D2..D9, clock CP on D10. Outputs QN0..QN4 on A4, A3, A2, A1, A0; QN5, QN6, QN7 on D13, D12, D11.
// OE tied LOW (outputs enabled). The outputs are the inverse of the stored byte, so the sketch inverts them.

const int DATA_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};        // D0..D7
const int CP_PIN = 10;
const int QN_PIN[8] = {A4, A3, A2, A1, A0, 13, 12, 11};  // QN0..QN7

void setup() {
  for (int i = 0; i < 8; i++) {
    pinMode(DATA_PIN[i], OUTPUT);
    pinMode(QN_PIN[i], INPUT);
  }
  pinMode(CP_PIN, OUTPUT);
  digitalWrite(CP_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  const byte patterns[4] = {0xA5, 0x3C, 0xFF, 0x00};
  for (int p = 0; p < 4; p++) {
    byte value = patterns[p];
    for (int i = 0; i < 8; i++) digitalWrite(DATA_PIN[i], (value >> i) & 1);
    digitalWrite(CP_PIN, HIGH);          // rising edge stores D
    delay(5);
    digitalWrite(CP_PIN, LOW);
    delay(5);
    byte readback = 0;
    for (int i = 0; i < 8; i++) {
      if (digitalRead(QN_PIN[i]) == LOW) readback |= (1 << i);   // QN is inverted
    }
    Serial.print("stored 0x");
    Serial.print(value, HEX);
    Serial.print("  read back 0x");
    Serial.println(readback, HEX);
    delay(1000);
  }
}
