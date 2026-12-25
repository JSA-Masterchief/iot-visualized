// 74HC112: flip-flop 1 with J and K tied HIGH toggles on each falling clock edge. Preset is held HIGH (inactive).
// Wiring: 1CLK (pin 1) -> D2, 1CLR (pin 15) -> D3, 1Q (pin 5) -> D4, 1PRE (pin 4) and 1J (pin 3) and 1K (pin 2) -> 5V,
// VCC (pin 16) -> 5V, GND (pin 8) -> GND.
// Expected after reset: Q = 1, 0, 1, 0 for falling edges 1 to 4.

const int CLK = 2;
const int CLR_N = 3;
const int Q = 4;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, OUTPUT);
  pinMode(CLR_N, OUTPUT);
  pinMode(Q, INPUT);
  digitalWrite(CLK, HIGH);
  digitalWrite(CLR_N, LOW);      // clear
  delay(2);
  digitalWrite(CLR_N, HIGH);
}

void loop() {
  for (int i = 1; i <= 4; i++) {
    digitalWrite(CLK, LOW);      // falling edge
    delay(2);
    digitalWrite(CLK, HIGH);
    delay(2);
    Serial.print("falling edge "); Serial.print(i);
    Serial.print("  Q=");
    Serial.println(digitalRead(Q));
  }
  delay(2000);
}
