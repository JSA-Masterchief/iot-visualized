// TPIC6B595: walk one output on at a time (each drives an LED string or relay from up to 50 V).
// Wiring: SER IN -> D11, SRCK -> D12, RCK -> D8, G -> GND, SRCLR -> 5V, VCC -> 5V, all GND -> GND

const int DATA = 11, CLOCK = 12, LATCH = 8;

void setup() {
  pinMode(DATA, OUTPUT); pinMode(CLOCK, OUTPUT); pinMode(LATCH, OUTPUT);
}

void loop() {
  for (int b = 0; b < 8; b++) {
    digitalWrite(LATCH, LOW);
    shiftOut(DATA, CLOCK, MSBFIRST, 1 << b);
    digitalWrite(LATCH, HIGH);
    delay(200);
  }
}
