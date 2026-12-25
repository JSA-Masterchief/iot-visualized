// SN74AC573 / SN74ACT573: octal transparent latch, latch 1 used
// LE (pin 11) on D2, data 1D (pin 2) on D3, output 1Q (pin 19) read on D4.
// OE (pin 1) is active LOW and tied LOW, so the outputs are enabled.
// While LE is HIGH, 1Q follows 1D. When LE goes LOW, 1Q holds its value.
const int LE_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

void setup() {
  pinMode(LE_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  Serial.begin(9600);
}

void step(int le, int d, int expectQ, const char *label) {
  digitalWrite(LE_PIN, le);
  digitalWrite(D_PIN, d);
  delay(10);
  int q = digitalRead(Q_PIN);
  Serial.print(label);
  Serial.print("  LE=");
  Serial.print(le);
  Serial.print(" 1D=");
  Serial.print(d);
  Serial.print("  1Q=");
  Serial.println(q == expectQ ? "ok" : "MISMATCH");
}

void loop() {
  step(1, 1, 1, "transparent, D high");
  step(0, 0, 1, "latched, D changed to low (held)");
  step(1, 0, 0, "transparent, D low");
  step(0, 1, 0, "latched, D changed to high (held)");
  Serial.println("---");
  delay(2000);
}
