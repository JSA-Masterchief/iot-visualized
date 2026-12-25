// 74LS175 quad D flip-flop with complementary outputs: store D on each rising CLK edge.
// Wiring: 1D (pin 4) -> D2, CLK (pin 9) -> D3, 1Q (pin 2) -> D4, 1Q-bar (pin 3) -> D5. CLR (pin 1) -> 5V (no clear).
// 2D (pin 5), 3D (pin 12) and 4D (pin 13) are tied to GND.
// Expected: Q and Q-bar are always opposite.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  pinMode(5, INPUT);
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
    Serial.print("  Q="); Serial.print(digitalRead(4));
    Serial.print("  Q-bar="); Serial.println(digitalRead(5));
  }
  Serial.println();
  delay(1500);
}
