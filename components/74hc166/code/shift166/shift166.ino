// 74HC166: shift a byte in through SER and read QH after each clock. Parallel inputs A to H are tied LOW.
// Wiring: SER (pin 1) -> D2, CLK (pin 7) -> D3, SH/LD (pin 15) -> D4, QH (pin 13) -> D5,
// A to H (pins 2, 3, 4, 5, 10, 11, 12, 14) tied LOW, CLK INH (pin 6) tied LOW, CLR (pin 9) tied HIGH, VCC -> 5V, GND -> GND.
// SH/LD = HIGH (shift). After 8 clocks the bits sent on SER appear on QH, first bit sent first.

void clockPulse() {
  digitalWrite(3, LOW);
  delayMicroseconds(50);
  digitalWrite(3, HIGH);
  delayMicroseconds(50);
}

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  digitalWrite(3, HIGH);
  digitalWrite(4, HIGH);        // shift mode
}

void loop() {
  const int bits[8] = {1, 0, 1, 1, 0, 0, 1, 0};
  for (int i = 0; i < 8; i++) {
    digitalWrite(2, bits[i]);
    clockPulse();
  }
  Serial.print("after 8 clocks QH = ");
  Serial.println(digitalRead(5));
  delay(2000);
}
