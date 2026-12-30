// SN74LVC595A: serial data on SER (D2), shift clock SRCLK (D3), latch clock RCLK (D4). SRCLR tied HIGH (not cleared),
// OE tied LOW (outputs on). Outputs QA..QH on D5..D12; bit 0 is QA.
const int SER = 2, SRCLK = 3, RCLK = 4;
const int Q_PIN[8] = {5, 6, 7, 8, 9, 10, 11, 12};

void shiftByte(byte v) {
  for (int i = 7; i >= 0; i--) {            // most significant bit goes in first
    digitalWrite(SER, (v >> i) & 1);
    digitalWrite(SRCLK, HIGH);
    digitalWrite(SRCLK, LOW);
  }
  digitalWrite(RCLK, HIGH);                  // copy the shift register to the outputs
  digitalWrite(RCLK, LOW);
}

void setup() {
  pinMode(SER, OUTPUT);
  pinMode(SRCLK, OUTPUT);
  pinMode(RCLK, OUTPUT);
  for (int i = 0; i < 8; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  byte patterns[3] = {0xA5, 0x0F, 0x80};
  for (int p = 0; p < 3; p++) {
    shiftByte(patterns[p]);
    delay(5);
    byte readback = 0;
    for (int i = 0; i < 8; i++) {
      if (digitalRead(Q_PIN[i]) == HIGH) readback |= (1 << i);
    }
    Serial.print("sent 0x"); Serial.print(patterns[p], HEX);
    Serial.print("  read 0x"); Serial.println(readback, HEX);
  }
  delay(2000);
}
