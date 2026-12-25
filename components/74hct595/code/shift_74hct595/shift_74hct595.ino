// 74HCT595: shift in the byte 0xA5 MSB first, pulse RCLK, then read QA..QD (bits 0 to 3).
// 0xA5 has a low nibble of 0101, so QA = 1, QB = 0, QC = 1, QD = 0.
// Wiring: SER (14) <- D2, SRCLK (11) <- D3, RCLK (12) <- D4, QA (15) -> D5, QB (1) -> D6,
//         QC (2) -> D7, QD (3) -> D8, SRCLR (10) -> 5V, OE (13) -> GND, VCC (16) -> 5V, GND (8) -> GND.

const int SER = 2;
const int SRCLK = 3;
const int RCLK = 4;
const int Q_PIN[4] = {5, 6, 7, 8};   // QA .. QD

void shiftByte(byte value) {
  for (int bit = 7; bit >= 0; bit--) {
    digitalWrite(SER, (value >> bit) & 1);
    digitalWrite(SRCLK, HIGH);
    delayMicroseconds(5);
    digitalWrite(SRCLK, LOW);
    delayMicroseconds(5);
  }
}

void setup() {
  pinMode(SER, OUTPUT);
  pinMode(SRCLK, OUTPUT);
  pinMode(RCLK, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  digitalWrite(SRCLK, LOW);
  digitalWrite(RCLK, LOW);
  Serial.begin(9600);
}

void loop() {
  shiftByte(0xA5);
  digitalWrite(RCLK, HIGH);     // latch the byte to the outputs
  delayMicroseconds(5);
  digitalWrite(RCLK, LOW);

  int low = 0;
  for (int i = 0; i < 4; i++) {
    low |= digitalRead(Q_PIN[i]) << i;
  }
  Serial.print("low nibble = ");
  Serial.print(low);
  Serial.println(" (expected 5)");
  delay(1000);
}
