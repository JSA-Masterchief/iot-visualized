// 74HCT574: flip-flop 1 copies D on the rising edge of CLK.
// Wiring: CLK (pin 11) -> D2, 1D (pin 2) -> D3, 1Q (pin 19) -> D4, OE (pin 1) -> GND (enabled),
// 2D to 8D (pins 3 to 9, except 1D) tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: D=1 then a rising edge gives Q=1; D=0 with no edge keeps Q=1; the next rising edge gives Q=0.

void risingEdge() {
  digitalWrite(2, LOW);
  delay(2);
  digitalWrite(2, HIGH);
  delay(2);
}

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, LOW);
  digitalWrite(3, HIGH);
}

void loop() {
  digitalWrite(3, HIGH);
  risingEdge();
  Serial.print("D=1 clocked, Q="); Serial.println(digitalRead(4));
  digitalWrite(3, LOW);
  delay(5);
  Serial.print("D=0 no clock, Q="); Serial.println(digitalRead(4));
  risingEdge();
  Serial.print("D=0 clocked, Q="); Serial.println(digitalRead(4));
  delay(2000);
}
