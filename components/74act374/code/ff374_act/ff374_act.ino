// CD74AC374 / CD74ACT374: octal D flip-flop, flip-flop 1 used
// CLK (pin 11) on D2. Data 1D (pin 3) on D3. Output 1Q (pin 2) read on D4.
// OE (pin 1) is active LOW and tied LOW, so the outputs are enabled.
// The loop changes D while CLK is LOW: Q must not follow until the next rising edge.
const int CLK_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);
    delay(5);
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
    int q = digitalRead(Q_PIN);
    digitalWrite(CLK_PIN, LOW);
    digitalWrite(D_PIN, !d);
    delay(5);
    int held = digitalRead(Q_PIN);
    Serial.print("1D=");
    Serial.print(d);
    Serial.print("  1Q after edge=");
    Serial.print(q);
    Serial.print("  1Q with D changed and CLK low=");
    Serial.println(held == q ? "held (ok)" : "CHANGED (MISMATCH)");
  }
  Serial.println("---");
  delay(2000);
}
