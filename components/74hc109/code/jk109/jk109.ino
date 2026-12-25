// 74HC109: flip-flop 1 with J = HIGH and K-bar = LOW (K = 1) toggles on each rising clock edge. PRE1 and flip-flop 2 are tied off.
// Wiring: 1CLR (pin 1) -> D3, 1CLK (pin 4) -> D2, 1Q (pin 6) -> D4, 1J (pin 2) and 1PRE (pin 5) tied to 5V, 1K-bar (pin 3) tied to GND, VCC -> 5V, GND -> GND.
// Expected: after clear Q=0, then the clock gives Q=1, 0, 1, 0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, LOW);
  digitalWrite(3, LOW);    // clear (active LOW)
  delay(2);
  digitalWrite(3, HIGH);   // release clear
  delay(2);
  Serial.print("after clear Q="); Serial.println(digitalRead(4));
  for (int i = 1; i <= 4; i++) {
    digitalWrite(2, HIGH); // rising edge
    delay(2);
    digitalWrite(2, LOW);
    delay(2);
    Serial.print("clock "); Serial.print(i);
    Serial.print(" Q="); Serial.println(digitalRead(4));
  }
}

void loop() {}
