// Count 0 to 9 on one 7-segment digit, driven by a 74HC595.
// Wiring: SER -> D11, SRCLK -> D12, RCLK -> D8, OE -> GND_1, SRCLR -> 5V, VCC -> 5V, GND -> GND_2
//         QA..QH -> 680 Ohm -> segments A, B, C, D, E, F, G, DP (in that order)
//         COM_3 -> GND_1
// Libraries: none

const int DATA_PIN  = 11;
const int CLOCK_PIN = 12;
const int LATCH_PIN = 8;

// Bit 0 = segment A ... bit 6 = G, bit 7 = DP. Common cathode: 1 lights the segment.
const byte DIGIT[10] = {
  0x3F, 0x06, 0x5B, 0x4F, 0x66,   // 0 1 2 3 4
  0x6D, 0x7D, 0x07, 0x7F, 0x6F    // 5 6 7 8 9
};

void showBits(byte bits) {
  digitalWrite(LATCH_PIN, LOW);
  shiftOut(DATA_PIN, CLOCK_PIN, MSBFIRST, bits);
  digitalWrite(LATCH_PIN, HIGH);
}

void setup() {
  pinMode(DATA_PIN, OUTPUT);
  pinMode(CLOCK_PIN, OUTPUT);
  pinMode(LATCH_PIN, OUTPUT);
}

void loop() {
  for (int n = 0; n < 10; n++) {
    showBits(DIGIT[n]);
    delay(1000);
  }
}
