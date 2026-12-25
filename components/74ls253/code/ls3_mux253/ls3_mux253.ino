// 74LS253 dual 4-to-1 multiplexer, section 1: select 1C0..1C3 with A (least significant) and B (most significant).
// Wiring: A (pin 14) -> D2, B (pin 2) -> D3, 1Y (pin 7) -> D4, 1G (pin 1) tied to GND (section 1 enabled).
// Data: 1C0 (pin 6) and 1C2 (pin 4) tied to 5V; 1C1 (pin 5) and 1C3 (pin 3) tied to GND.
// Section 2 is disabled: 2G (pin 15) tied to 5V.
// Expected: 1Y = 1 for select 0 and 2, and 0 for select 1 and 3.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
}

void loop() {
  for (int s = 0; s < 4; s++) {
    digitalWrite(2, s & 1);
    digitalWrite(3, (s >> 1) & 1);
    delay(5);
    Serial.print("select "); Serial.print(s);
    Serial.print(" -> 1Y = "); Serial.println(digitalRead(4));
  }
  Serial.println();
  delay(2000);
}
