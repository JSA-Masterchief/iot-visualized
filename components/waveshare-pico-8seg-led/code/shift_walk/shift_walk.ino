// Walk one lit bit along the Pico-8SEG-LED's serial shift register: DIN on GP11, CLK on GP10, latch (RCLK) on GP9.
// The wiki names the three lines (serial data input, data input clock, output latch clock) but does not give which
// bit drives which segment, so this sketch only moves one bit at a time. No library is used.

const int PIN_DIN = 11;
const int PIN_CLK = 10;
const int PIN_RCLK = 9;

void sendByte(uint8_t value) {
  digitalWrite(PIN_RCLK, LOW);
  shiftOut(PIN_DIN, PIN_CLK, MSBFIRST, value);
  digitalWrite(PIN_RCLK, HIGH);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_DIN, OUTPUT);
  pinMode(PIN_CLK, OUTPUT);
  pinMode(PIN_RCLK, OUTPUT);
  Serial.println("Walking one lit bit on GP11 (DIN), GP10 (CLK), GP9 (RCLK)");
}

void loop() {
  for (int bit = 0; bit < 8; bit++) {
    sendByte(1 << bit);
    delay(300);
  }
}
