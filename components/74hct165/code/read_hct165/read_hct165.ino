// 74HCT165: A is wired to D5 with the Uno's internal pull-up, so A reads HIGH. The other inputs are LOW.
// Load, then clock out the eight bits on QH. The first bit printed is stage H (0), the last is A (1).
// Expected output: bits: 00000001
// Wiring: SH/LD (pin 1) -> D2, CLK (pin 2) -> D3, QH (pin 9) -> D4, A (pin 11) -> D5,
// B to H (pins 12, 13, 14, 3, 4, 5, 6), SER (pin 10) and CLK INH (pin 15) tied LOW,
// QH inverted (pin 7) unconnected, VCC (pin 16) -> 5V, GND (pin 8) -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  pinMode(5, INPUT_PULLUP);
  digitalWrite(2, HIGH);
  digitalWrite(3, LOW);
}

void loop() {
  digitalWrite(2, LOW);          // load A to H
  delay(1);
  digitalWrite(2, HIGH);         // shift
  Serial.print("bits: ");
  for (int i = 0; i < 8; i++) {
    Serial.print(digitalRead(4));
    digitalWrite(3, HIGH);       // rising edge: next bit reaches QH
    delayMicroseconds(10);
    digitalWrite(3, LOW);
    delayMicroseconds(10);
  }
  Serial.println();
  delay(2000);
}
