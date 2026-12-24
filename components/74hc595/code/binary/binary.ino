// 74HC595: count 0-255 in binary on eight LEDs.
// Wiring: SER -> D11, SRCLK -> D12, RCLK -> D8, OE -> GND, SRCLR -> 5V, VCC -> 5V, GND -> GND
//         each output QA..QH -> 1 kOhm -> LED -> GND

const int DATA = 11, CLOCK = 12, LATCH = 8;

void setup() {
  pinMode(DATA, OUTPUT); pinMode(CLOCK, OUTPUT); pinMode(LATCH, OUTPUT);
}

void loop() {
  for (int n = 0; n < 256; n++) {
    digitalWrite(LATCH, LOW);
    shiftOut(DATA, CLOCK, MSBFIRST, n);
    digitalWrite(LATCH, HIGH);      // all eight outputs change together
    delay(120);
  }
}
