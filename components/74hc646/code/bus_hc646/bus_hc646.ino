// 74HC646 octal bus transceiver, real-time A-to-B path.
// DIR tied HIGH (A to B), OE tied LOW (enabled), SAB, SBA and both clocks tied LOW (real-time mode).
// A1..A4 driven from D2..D5 (A1 is bit 0). B1..B4 read on A0..A3. A5..A8 are not wired here (tie them to GND on a real board).

const int A_PIN[4] = {2, 3, 4, 5};
const int B_PIN[4] = {A0, A1, A2, A3};

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(A_PIN[i], OUTPUT);
    pinMode(B_PIN[i], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v < 16; v++) {
    for (int i = 0; i < 4; i++) digitalWrite(A_PIN[i], (v >> i) & 1);
    delay(5);
    int got = 0;
    for (int i = 0; i < 4; i++) got |= digitalRead(B_PIN[i]) << i;
    Serial.print("sent ");
    Serial.print(v);
    Serial.print("  B bus read ");
    Serial.println(got);
    delay(500);
  }
  delay(2000);
}
