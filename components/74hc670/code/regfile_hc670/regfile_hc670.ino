// 74HC670 4x4 register file.
// Data D0..D3 on D2..D5 (D0 = bit 0). Write address WA0, WA1 on D6, D7. WE (active LOW) on D8.
// Read address RA0, RA1 on D9, D10. RE tied LOW (outputs always enabled). Read data Q0..Q3 on A0..A3.

const int D_PIN[4] = {2, 3, 4, 5};
const int WA_PIN[2] = {6, 7};
const int WE_PIN = 8;
const int RA_PIN[2] = {9, 10};
const int Q_PIN[4] = {A0, A1, A2, A3};

void writeWord(int addr, int nibble) {
  for (int i = 0; i < 4; i++) digitalWrite(D_PIN[i], (nibble >> i) & 1);
  digitalWrite(WA_PIN[0], addr & 1);
  digitalWrite(WA_PIN[1], (addr >> 1) & 1);
  digitalWrite(WE_PIN, LOW);      // write strobe, active LOW
  delay(2);
  digitalWrite(WE_PIN, HIGH);     // keep the stored word
  delay(2);
}

int readWord(int addr) {
  digitalWrite(RA_PIN[0], addr & 1);
  digitalWrite(RA_PIN[1], (addr >> 1) & 1);
  delay(2);
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(Q_PIN[i]) << i;
  return v;
}

void setup() {
  for (int i = 0; i < 4; i++) pinMode(D_PIN[i], OUTPUT);
  for (int i = 0; i < 2; i++) {
    pinMode(WA_PIN[i], OUTPUT);
    pinMode(RA_PIN[i], OUTPUT);
  }
  pinMode(WE_PIN, OUTPUT);
  digitalWrite(WE_PIN, HIGH);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  const int values[4] = {3, 9, 14, 6};
  for (int a = 0; a < 4; a++) writeWord(a, values[a]);
  for (int a = 0; a < 4; a++) {
    int got = readWord(a);
    Serial.print("word ");
    Serial.print(a);
    Serial.print(" wrote ");
    Serial.print(values[a]);
    Serial.print(" read ");
    Serial.println(got);
  }
  Serial.println("---");
  delay(3000);
}
