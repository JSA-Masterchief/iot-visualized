// 74HCT74: flip-flop 1 copies D on the rising clock edge. PRE and CLR are held HIGH (inactive).
// Wiring: 1CLK (pin 3) -> D2, 1D (pin 2) -> D3, 1Q (pin 5) -> D4, 1CLR (pin 1) and 1PRE (pin 4) -> 5V,
// 2D (pin 12) and 2CLK (pin 11) tied LOW, 2CLR (pin 13) and 2PRE (pin 10) -> 5V, VCC (pin 14) -> 5V, GND (pin 7) -> GND.
// Expected: D=1 then a rising edge gives Q=1; D=0 with no clock edge keeps Q=1; the next rising edge gives Q=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, LOW);
  digitalWrite(3, LOW);
}

void risingEdge() {
  digitalWrite(2, LOW);
  delay(2);
  digitalWrite(2, HIGH);
  delay(2);
}

void loop() {
  digitalWrite(3, HIGH);
  risingEdge();
  Serial.print("D=1 clocked, Q="); Serial.println(digitalRead(4));
  digitalWrite(3, LOW);         // D changes but there is no clock edge
  delay(5);
  Serial.print("D=0 no clock, Q="); Serial.println(digitalRead(4));
  risingEdge();
  Serial.print("D=0 clocked, Q="); Serial.println(digitalRead(4));
  delay(2000);
}
