// 74HC367: buffer 1 is enabled (1OE LOW). Its input 1A1 is driven by D3 and its output 1Y1 is read on D4.
// The other buffers are disabled (2OE HIGH), so their outputs are high impedance.
// Wiring: 1OE (1) -> GND (enabled), 1A1 (2) <- D3, 1Y1 (3) -> D4, 1A2 (4), 1A3 (6), 1A4 (10) -> GND,
//         2A1 (12), 2A2 (14) -> GND, 2OE (15) -> 5V (disabled), VCC (16) -> 5V, GND (8) -> GND.

void setup() {
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(3, level);
    delay(10);
    Serial.print("1A1 = ");
    Serial.print(level);
    Serial.print("  -> 1Y1 = ");
    Serial.println(digitalRead(4));
    delay(1000);
  }
}
