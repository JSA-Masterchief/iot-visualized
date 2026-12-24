// 74HC4040 (first four stages): pulse the clock from D2 and print the 4-bit count read back on D4..D7.
// Wiring: CP -> D2, Q1..Q4 -> D4..D7, MR -> GND, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT);
  for (int p = 4; p <= 7; p++) pinMode(p, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(2, HIGH); delayMicroseconds(5);
  digitalWrite(2, LOW); delayMicroseconds(5);   // the counting edge
  digitalWrite(2, HIGH);
  int n = 0;
  for (int b = 0; b < 4; b++) n |= digitalRead(4 + b) << b;
  Serial.println(n);
  delay(400);
}
