// 74ALS112A: JK flip-flop, gate 1, falling-edge clock. J = K = HIGH, so Q toggles on every falling edge of CLK.
// Wiring: 1CLK = D2, 1Q = D3. 1CLR, 1PRE, 1J and 1K are tied HIGH.
const int CLK_PIN = 2;
const int Q_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, HIGH);
}

void loop() {
  for (int n = 0; n < 6; n++) {
    digitalWrite(CLK_PIN, LOW);      // falling edge: Q toggles
    delay(5);
    Serial.print("Q after falling edge: ");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
