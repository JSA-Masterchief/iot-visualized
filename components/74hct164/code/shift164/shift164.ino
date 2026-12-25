// 74HCT164: serial bit on A (B tied HIGH so QA = A on each clock edge). The bit appears on QA one clock later.
// Wiring: A (pin 1) -> D2, QA (pin 3) -> D3, CLK (pin 8) -> D4, B (pin 2) and CLR (pin 9) -> 5V, VCC -> 5V, GND -> GND.
// Expected: sending 1 then 0 gives QA=1 then QA=0 after each clock pulse.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, OUTPUT);
  digitalWrite(4, LOW);
  int bits[4] = {1, 0, 1, 1};
  for (int i = 0; i < 4; i++) {
    digitalWrite(2, bits[i]);
    digitalWrite(4, HIGH);      // rising edge shifts the bit in
    delay(2);
    digitalWrite(4, LOW);
    delay(2);
    Serial.print("sent "); Serial.print(bits[i]);
    Serial.print("  QA="); Serial.println(digitalRead(3));
  }
}

void loop() {}
