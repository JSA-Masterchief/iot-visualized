// 74HC4511: count 0-9 on a common-cathode 7-segment display.
// Wiring: D0..D3 -> D2..D5, LE -> GND, BL and LT -> 5V, segments a..g -> 680 Ohm -> display, display cathode -> GND

const int BCD[4] = {2, 3, 4, 5};   // D0, D1, D2, D3

void setup() {
  for (int i = 0; i < 4; i++) pinMode(BCD[i], OUTPUT);
}

void loop() {
  for (int n = 0; n < 10; n++) {
    for (int i = 0; i < 4; i++) digitalWrite(BCD[i], (n >> i) & 1);
    delay(700);
  }
}
