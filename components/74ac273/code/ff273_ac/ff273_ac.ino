// CD74AC273 / CD74ACT273: octal D flip-flop, flip-flop 0 used
// Clock CP (pin 11) on D2. Data D0 (pin 3) on D3. Output Q0 (pin 2) read on D4.
// MR (pin 1) is tied HIGH, so the reset is not active. Other data inputs are tied LOW.
const int CP_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

void setup() {
  pinMode(CP_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CP_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);
    delay(5);
    digitalWrite(CP_PIN, HIGH);
    delay(5);
    int q = digitalRead(Q_PIN);
    digitalWrite(CP_PIN, LOW);
    delay(5);
    Serial.print("D0=");
    Serial.print(d);
    Serial.print("  Q0 after rising edge=");
    Serial.println(q == d ? "ok" : "MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
