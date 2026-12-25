// CD74AC175 / CD74ACT175: quad D flip-flop, flip-flop 1 used
// CLK (pin 9) on D2, 1D (pin 4) on D3, 1Q (pin 2) read on D4. CLR (pin 1) is tied HIGH (not cleared).
// Each rising CLK edge copies 1D to 1Q. The loop drives 1D, pulses CLK and checks 1Q.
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
    delay(5);
    Serial.print("1D=");
    Serial.print(d);
    Serial.print("  1Q after rising edge=");
    Serial.println(q == d ? "ok" : "MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
