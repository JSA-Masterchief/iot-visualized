// 74HC164: shift a byte out with shiftOut (outputs ripple while shifting; there is no latch).
// Wiring: A -> D11, B -> 5V, CLK -> D12, CLR -> 5V, VCC -> 5V, GND -> GND

void setup() {
  pinMode(11, OUTPUT); pinMode(12, OUTPUT);
}

void loop() {
  static byte v = 1;
  shiftOut(11, 12, MSBFIRST, v);
  v = (v << 1) | (v >> 7);
  delay(150);
}
