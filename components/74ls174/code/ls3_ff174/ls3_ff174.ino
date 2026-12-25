// 74LS174 hex D flip-flop: store D on each rising CLK edge. Only flip-flop 1 is used here.
// Wiring: 1D (pin 3) -> D2, CLK (pin 9) -> D3, 1Q (pin 2) -> D4. CLR (pin 1) -> 5V (no clear).
// 2D, 3D, 4D, 5D and 6D (pins 4, 6, 11, 13, 14) are tied to GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(3, LOW);
}

void loop() {
  for (int d = 1; d >= 0; d--) {
    digitalWrite(2, d);
    digitalWrite(3, HIGH);             // rising edge loads D
    delayMicroseconds(10);
    digitalWrite(3, LOW);
    delay(5);
    Serial.print("D="); Serial.print(d);
    Serial.print("  Q="); Serial.println(digitalRead(4));
  }
  Serial.println();
  delay(1500);
}
