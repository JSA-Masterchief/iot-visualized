// 74HC194: shift right (S0 HIGH, S1 LOW). A 1 on DSR enters Q0 and reaches Q3 after four rising clock edges.
// Wiring: CP (pin 11) -> D2, DSR (pin 2) -> D5, Q3 (pin 12) -> D4, MR (pin 1) -> D6, S0 (pin 9) -> 5V,
// S1 (pin 10) -> GND, DSL (pin 7) and D0 to D3 (pins 3 to 6) -> GND, VCC -> 5V, GND -> GND.
// Expected: Q3 = 0, 0, 0, 1 after clocks 1 to 4 (the 1 starts in DSR, then moves one place per clock).

void pulse() {
  digitalWrite(2, HIGH);
  delayMicroseconds(50);
  digitalWrite(2, LOW);
  delayMicroseconds(50);
}

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(4, INPUT);
  pinMode(5, OUTPUT);
  pinMode(6, OUTPUT);
  digitalWrite(2, LOW);
  digitalWrite(6, LOW);          // master reset: clear the register
  delay(1);
  digitalWrite(6, HIGH);
}

void loop() {
  digitalWrite(5, HIGH);         // serial 1 first
  for (int i = 1; i <= 4; i++) {
    if (i == 2) digitalWrite(5, LOW);   // then zeros
    pulse();
    Serial.print("clock "); Serial.print(i);
    Serial.print("  Q3="); Serial.println(digitalRead(4));
  }
  digitalWrite(6, LOW);          // clear before the next run
  delay(1);
  digitalWrite(6, HIGH);
  delay(2000);
}
