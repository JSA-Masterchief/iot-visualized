// 74HCT259 addressable latch. S0..S2 on D2..D4, D on D5, Q0..Q3 on D6..D9, CLR on D10 (driven). G is tied LOW.
// The sketch clears all latches, then writes a 1 to each of latches 0..3 in turn and prints the outputs.
const int S_PIN[3] = {2, 3, 4};
const int D_PIN = 5;
const int Q_PIN[4] = {6, 7, 8, 9};
const int CLR_PIN = 10;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(S_PIN[i], OUTPUT);
  pinMode(D_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  pinMode(CLR_PIN, OUTPUT);
  digitalWrite(CLR_PIN, HIGH);
}

void loop() {
  digitalWrite(CLR_PIN, LOW);                  // clear all latches
  delay(2);
  digitalWrite(CLR_PIN, HIGH);
  for (int addr = 0; addr < 4; addr++) {
    for (int i = 0; i < 3; i++) digitalWrite(S_PIN[i], (addr >> i) & 1);
    digitalWrite(D_PIN, HIGH);                 // write a 1 into the addressed latch
    delay(5);
    Serial.print("after writing latch "); Serial.print(addr); Serial.print(": Q0..Q3 = ");
    for (int i = 0; i < 4; i++) Serial.print(digitalRead(Q_PIN[i]));
    Serial.println();
    digitalWrite(D_PIN, LOW);
  }
  Serial.println();
  delay(3000);
}
