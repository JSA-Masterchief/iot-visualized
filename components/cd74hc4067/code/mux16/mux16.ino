// CD74HC4067: read sixteen analog inputs through A0.
// Wiring: S0..S3 -> D2..D5, COMMON -> A0, E and GND -> GND, VCC -> 5V

void setup() {
  for (int p = 2; p <= 5; p++) pinMode(p, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (int ch = 0; ch < 16; ch++) {
    for (int b = 0; b < 4; b++) digitalWrite(2 + b, bitRead(ch, b));
    delayMicroseconds(20);
    Serial.print(analogRead(A0));
    Serial.print(ch < 15 ? ' ' : '\n');
  }
  delay(300);
}
