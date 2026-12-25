// Sixteen LEDs on two chained 74HC595 chips: a light runs across all 16 and back.
// Wiring: chip 1: SER -> D11, SRCLK -> D12, RCLK -> D8, OE -> GND_B1, SRCLR -> 5V, VCC -> 5V, GND -> GND_B1
//         chip 2: SER <- chip 1 QH', SRCLK -> D12, RCLK -> D8, OE -> GND_B1, SRCLR -> 5V, VCC -> 5V, GND -> GND_B1
//         LED1..8 -> chip 1 QA..QH, LED9..16 -> chip 2 QA..QH (each through 680 Ohm), cathodes -> GND_T
// Libraries: none

const int DATA_PIN = 11;
const int CLOCK_PIN = 12;
const int LATCH_PIN = 8;

// Bits 0-7 are chip 1 (LED 1-8), bits 8-15 are chip 2 (LED 9-16).
void showLeds(uint16_t bits) {
  digitalWrite(LATCH_PIN, LOW);
  shiftOut(DATA_PIN, CLOCK_PIN, MSBFIRST, bits >> 8);     // the far chip gets the high byte
  shiftOut(DATA_PIN, CLOCK_PIN, MSBFIRST, bits & 0xFF);
  digitalWrite(LATCH_PIN, HIGH);
}

void setup() {
  pinMode(DATA_PIN, OUTPUT);
  pinMode(CLOCK_PIN, OUTPUT);
  pinMode(LATCH_PIN, OUTPUT);
  showLeds(0);
}

void loop() {
  for (int i = 0; i < 16; i++) {
    showLeds((uint16_t)1 << i);
    delay(60);
  }
  for (int i = 14; i >= 1; i--) {
    showLeds((uint16_t)1 << i);
    delay(60);
  }
}
