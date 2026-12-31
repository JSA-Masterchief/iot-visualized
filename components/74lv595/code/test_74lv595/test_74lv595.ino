// 74LV595 8-bit shift register with storage latch and serial output.
// SER on D2, SRCLK on D3, RCLK on D4. SRCLR is tied HIGH (no clear), OE is tied LOW (outputs enabled).
// QA..QH are read on D5..D12. The sketch shifts in one byte, MSB first, then pulses RCLK to show it on the outputs.
const int SER_PIN = 2, SRCLK_PIN = 3, RCLK_PIN = 4;
const int Q_PIN[8] = {5, 6, 7, 8, 9, 10, 11, 12};   // QA..QH

void setup() {
  Serial.begin(9600);
  pinMode(SER_PIN, OUTPUT);
  pinMode(SRCLK_PIN, OUTPUT);
  pinMode(RCLK_PIN, OUTPUT);
  for (int i = 0; i < 8; i++) pinMode(Q_PIN[i], INPUT);
  digitalWrite(SRCLK_PIN, LOW);
  digitalWrite(RCLK_PIN, LOW);
}

void loop() {
  byte value = 0xA5;
  for (int bit = 7; bit >= 0; bit--) {        // most significant bit first
    digitalWrite(SER_PIN, (value >> bit) & 1);
    digitalWrite(SRCLK_PIN, HIGH);            // rising edge shifts one bit in
    delay(2);
    digitalWrite(SRCLK_PIN, LOW);
    delay(2);
  }
  digitalWrite(RCLK_PIN, HIGH);               // rising edge copies the shift register to the outputs
  delay(2);
  digitalWrite(RCLK_PIN, LOW);
  byte readback = 0;
  for (int i = 0; i < 8; i++) readback |= digitalRead(Q_PIN[i]) << i;   // QA is bit 0
  Serial.print("sent 0xA5 read back 0x"); Serial.println(readback, HEX);
  delay(2000);
}
