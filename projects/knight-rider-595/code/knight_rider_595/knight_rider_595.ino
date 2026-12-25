// Knight rider: eight LEDs on a 74HC595 sweep back and forth, one lit at a time.
// Wiring: SER -> D11, SRCLK -> D12, RCLK -> D8, OE -> GND_1, SRCLR -> 5V, VCC -> 5V, GND -> GND_2
//         QA..QH -> 680 Ohm -> LED anodes (led1 = QA ... led8 = QH), cathodes -> GND_1
// Libraries: none (shiftOut() is built in)

const int DATA_PIN  = 11;   // SER
const int CLOCK_PIN = 12;   // SRCLK (shift clock)
const int LATCH_PIN = 8;    // RCLK (latch clock)

void showBits(byte bits) {
  digitalWrite(LATCH_PIN, LOW);
  shiftOut(DATA_PIN, CLOCK_PIN, MSBFIRST, bits);   // bit 0 ends up on QA
  digitalWrite(LATCH_PIN, HIGH);                    // copy the bits to the outputs
}

void setup() {
  pinMode(DATA_PIN, OUTPUT);
  pinMode(CLOCK_PIN, OUTPUT);
  pinMode(LATCH_PIN, OUTPUT);
  showBits(0);
}

void loop() {
  for (int i = 0; i < 8; i++) {          // QA to QH
    showBits(1 << i);
    delay(80);
  }
  for (int i = 6; i >= 1; i--) {         // back again, skipping the two end LEDs
    showBits(1 << i);
    delay(80);
  }
}
