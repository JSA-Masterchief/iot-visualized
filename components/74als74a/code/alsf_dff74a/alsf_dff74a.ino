// 74ALS74A: dual D flip-flop, gate 1 only.
// Wiring: 1D = D2, 1CLK = D3, 1Q = D4. 1CLR and 1PRE are tied HIGH (inactive).
// Q may change only on the rising edge of CLK.
const int D_PIN = 2;
const int CLK_PIN = 3;
const int Q_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(D_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);          // change D while CLK is LOW
    delay(5);
    Serial.print("D=");
    Serial.print(d);
    Serial.print(" before edge, Q=");
    Serial.print(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, HIGH);     // rising edge captures D
    delay(5);
    Serial.print("  after rising edge, Q=");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
