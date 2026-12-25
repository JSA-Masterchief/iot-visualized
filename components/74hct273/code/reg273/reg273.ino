// 74HCT273: flip-flop 1 copies 1D on each rising clock edge. CLR is tied HIGH (no clear).
// Wiring: 1D (pin 3) -> D2, 1Q (pin 2) -> D3, CLK (pin 11) -> D4, CLR (pin 1) -> 5V, unused D inputs tied LOW, VCC -> 5V, GND -> GND.
// Expected: sending 1 then 0 gives 1Q=1 then 1Q=0 after the clock pulse.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, OUTPUT);
  digitalWrite(4, LOW);
  int values[2] = {1, 0};
  for (int i = 0; i < 2; i++) {
    digitalWrite(2, values[i]);
    digitalWrite(4, HIGH);     // rising edge
    delay(2);
    digitalWrite(4, LOW);
    delay(2);
    Serial.print("D="); Serial.print(values[i]);
    Serial.print("  1Q="); Serial.println(digitalRead(3));
  }
}

void loop() {}
