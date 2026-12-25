// 74HC73: flip-flop 1 with J and K tied HIGH toggles on each falling clock edge. Clear (1R) is LOW at reset, then HIGH.
// Wiring: 1CP (pin 1) -> D2, 1R (pin 2) -> D3, 1Q (pin 12) -> D4, 1K (pin 3) and 1J (pin 14) -> 5V, VCC -> 5V, GND -> GND.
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
