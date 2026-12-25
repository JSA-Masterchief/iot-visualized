// 74ALS109A: JK flip-flop, gate 1. J = K = HIGH (tied to 5 V), so Q toggles on every rising edge of CLK.
// Wiring: 1CLK = D2, 1Q = D3. 1CLR, 1PRE, 1J and 1K are tied HIGH.
const int CLK_PIN = 2;
const int Q_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  for (int n = 0; n < 6; n++) {
    digitalWrite(CLK_PIN, HIGH);     // rising edge: Q toggles
    delay(5);
    Serial.print("Q after rising edge: ");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
