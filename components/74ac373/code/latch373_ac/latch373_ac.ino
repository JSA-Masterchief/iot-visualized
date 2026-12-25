// SN74AC373 / SN74ACT373: octal transparent latch, four latches used
// Latch enable LE on D2. Data 1D..4D on D3..D6. Outputs 1Q..4Q on D7..D10. OE tied LOW (enabled).
// LE HIGH: outputs follow D. LE LOW: outputs hold the value present when LE fell.
const int LE_PIN = 2;
const int D_PIN[4] = {3, 4, 5, 6};
const int Q_PIN[4] = {7, 8, 9, 10};

void writeD(int v) {
  for (int k = 0; k < 4; k++) {
    digitalWrite(D_PIN[k], (v >> k) & 1);
  }
}

int readQ() {
  int v = 0;
  for (int k = 0; k < 4; k++) {
    if (digitalRead(Q_PIN[k]) == HIGH) {
      v |= (1 << k);
    }
  }
  return v;
}

void setup() {
  pinMode(LE_PIN, OUTPUT);
  for (int k = 0; k < 4; k++) {
    pinMode(D_PIN[k], OUTPUT);
    pinMode(Q_PIN[k], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  digitalWrite(LE_PIN, HIGH);          // transparent
  writeD(0x5);
  delay(5);
  Serial.print("LE high, D=0x5, Q=0x");
  Serial.println(readQ(), HEX);
  digitalWrite(LE_PIN, LOW);           // latch
  delay(2);
  writeD(0xC);
  delay(5);
  Serial.print("LE low,  D=0xC, Q=0x");
  Serial.print(readQ(), HEX);
  Serial.println("  (held)");
  digitalWrite(LE_PIN, HIGH);          // transparent again
  delay(5);
  Serial.print("LE high, D=0xC, Q=0x");
  Serial.println(readQ(), HEX);
  Serial.println("---");
  delay(3000);
}
