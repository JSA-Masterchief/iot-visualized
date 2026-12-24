// Common anode digit: COM (pins 3 and 8) -> +5 V through the board. Each segment pin is LOW to light it.
// Wiring here: a..g and DP on D2..D9 through 220 Ohm, in the order a b c d e f g dp.

const byte SEG[8] = {2, 3, 4, 5, 6, 7, 8, 9};
// bit 0 = a ... bit 6 = g, for digits 0 to 9
const byte DIGITS[10] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};

void setup() {
  for (int i = 0; i < 8; i++) {
    pinMode(SEG[i], OUTPUT);
    digitalWrite(SEG[i], HIGH);       // off: common anode, so HIGH is off
  }
}

void show(byte digit) {
  for (int s = 0; s < 7; s++) {
    bool on = (DIGITS[digit] >> s) & 1;
    digitalWrite(SEG[s], on ? LOW : HIGH);
  }
  digitalWrite(SEG[7], HIGH);         // decimal point off
}

void loop() {
  for (byte d = 0; d < 10; d++) {
    show(d);
    delay(800);
  }
}
