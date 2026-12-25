// 74HC173: flip-flop 0 loads D0 on each rising clock edge. The enables (E1, E2) and outputs (OE1, OE2) are tied LOW, MR is tied LOW.
// Wiring: CP (pin 7) -> D2, D0 (pin 14) -> D3, Q0 (pin 3) -> D4, VCC -> 5V, GND -> GND.
// Expected: D0=0 gives Q0=0 after the clock; D0=1 gives Q0=1 after the clock.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, LOW);
  for (int v = 0; v < 2; v++) {
    digitalWrite(3, v);
    delay(2);
    digitalWrite(2, HIGH);   // rising edge loads D0
    delay(2);
    digitalWrite(2, LOW);
    delay(2);
    Serial.print("D0="); Serial.print(v);
    Serial.print("  Q0="); Serial.println(digitalRead(4));
  }
}

void loop() {}
