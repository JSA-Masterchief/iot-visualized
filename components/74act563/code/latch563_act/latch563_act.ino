// SN74AC563 / SN74ACT563: octal transparent latch, latch 1 used (inverting)
// LE (pin 11) on D2, data 1D (pin 2) on D3, output 1Q-bar (pin 19) read on D4.
// OE (pin 1) is active LOW and tied LOW, so the outputs are enabled.
// The outputs are INVERTED: while LE is HIGH, 1Q-bar is the complement of 1D.
// LE LOW holds the last value. The four steps check transparency and hold.
const int LE_PIN = 2;
const int D_PIN = 3;
const int QN_PIN = 4;

void setup() {
  pinMode(LE_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(QN_PIN, INPUT);
  Serial.begin(9600);
}

void step(int le, int d, int expectQn, const char *label) {
  digitalWrite(LE_PIN, le);
  digitalWrite(D_PIN, d);
  delay(10);
  int qn = digitalRead(QN_PIN);
  Serial.print(label);
  Serial.print("  LE=");
  Serial.print(le);
  Serial.print(" 1D=");
  Serial.print(d);
  Serial.print("  1Q-bar=");
  Serial.println(qn == expectQn ? "ok" : "MISMATCH");
}

void loop() {
  step(1, 1, 0, "transparent, D high");
  step(0, 0, 0, "latched, D changed to low (held)");
  step(1, 0, 1, "transparent, D low");
  step(0, 1, 1, "latched, D changed to high (held)");
  Serial.println("---");
  delay(2000);
}
