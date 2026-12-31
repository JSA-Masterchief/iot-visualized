// SparkFun 74HC595 breakout: count in binary on eight outputs, no library.
// Wiring: VCC -> 5V, GND -> GND, SER_IN -> D2, Clock -> D3, L_Clock -> D4. Tie /Reset to 5V and /OE to GND for the outputs to run.
// Each byte is shifted in with the clock, then the latch clock copies it to the outputs QA to QH (datasheet).

const int SER = 2, CLK = 3, LATCH = 4;

void setup() {
  pinMode(SER, OUTPUT);
  pinMode(CLK, OUTPUT);
  pinMode(LATCH, OUTPUT);
}

void loop() {
  for (int n = 0; n < 256; n++) {
    digitalWrite(LATCH, LOW);
    shiftOut(SER, CLK, MSBFIRST, n);
    digitalWrite(LATCH, HIGH);
    delay(100);
  }
}
