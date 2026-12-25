// 74LS165A: load a fixed 8-bit pattern in parallel, then read it back one bit at a time on QH.
// Wiring: SH/LD -> D2, CLK -> D3, QH -> D4. The parallel inputs are tied: A, C, E, G to 5V and B, D, F, H to GND,
// so the pattern is A=1 B=0 C=1 D=0 E=1 F=0 G=1 H=0. SER and CLK INH are tied to GND.
// QH shows the H bit first, then G, F ... A, so the expected line is 0 1 0 1 0 1 0 1.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, HIGH);   // SH/LD high = shift mode
  digitalWrite(3, LOW);
}

void loop() {
  digitalWrite(2, LOW);    // load the parallel pattern
  delay(1);
  digitalWrite(2, HIGH);
  delay(1);
  Serial.print("QH bits, first to last: ");
  for (int i = 0; i < 8; i++) {
    Serial.print(digitalRead(4));
    digitalWrite(3, HIGH);  // rising edge shifts the next bit onto QH
    delay(1);
    digitalWrite(3, LOW);
    delay(1);
  }
  Serial.println();
  delay(1000);
}
