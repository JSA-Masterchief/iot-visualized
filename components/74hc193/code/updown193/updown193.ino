// 74HC193: count up five times, then down five times, printing the 4-bit value.
// Wiring: UP -> D2, DOWN -> D3, QA..QD -> D4..D7, CLR -> GND, LOAD -> 5V, VCC -> 5V, GND -> GND

int readCount() {
  int n = 0;
  for (int b = 0; b < 4; b++) n |= digitalRead(4 + b) << b;
  return n;
}

void pulse(int pin) {
  digitalWrite(pin, LOW); delayMicroseconds(5);
  digitalWrite(pin, HIGH);                 // counts on this rising edge
}

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT);
  digitalWrite(2, HIGH); digitalWrite(3, HIGH);   // both clocks idle high
  for (int p = 4; p <= 7; p++) pinMode(p, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 5; i++) { pulse(2); Serial.print("up   -> "); Serial.println(readCount()); delay(300); }
  for (int i = 0; i < 5; i++) { pulse(3); Serial.print("down -> "); Serial.println(readCount()); delay(300); }
}
