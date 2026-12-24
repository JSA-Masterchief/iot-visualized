// Count 0-9 on a common-cathode 7-segment display.
// Wiring: segments a..g -> D2..D8 and dp -> D9, each through 220 Ohm; COM (pin 3 or 8) -> GND

const int SEG[8] = {2, 3, 4, 5, 6, 7, 8, 9};      // a b c d e f g dp
const byte DIGITS[10] = {                          // bit 0 = a ... bit 6 = g
  0b0111111, 0b0000110, 0b1011011, 0b1001111, 0b1100110,
  0b1101101, 0b1111101, 0b0000111, 0b1111111, 0b1101111
};

void show(int d) {
  for (int s = 0; s < 7; s++) digitalWrite(SEG[s], (DIGITS[d] >> s) & 1);
}

void setup() {
  for (int i = 0; i < 8; i++) pinMode(SEG[i], OUTPUT);
}

void loop() {
  for (int d = 0; d < 10; d++) {
    show(d);
    digitalWrite(SEG[7], d % 2);    // blink the decimal point
    delay(700);
  }
}
