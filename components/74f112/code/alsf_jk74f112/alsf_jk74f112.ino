// 74F112 dual negative-edge J-K flip-flop, section 1 used. CLK = pin 1 (D2), Q = pin 5 (D3).
// J (pin 3) and K (pin 2) are tied HIGH, so Q toggles on every falling clock edge.
// PRE (pin 4) and CLR (pin 15) are tied HIGH (inactive).
const int CLK_PIN = 2;
const int Q_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, HIGH);
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(CLK_PIN, LOW);      // falling edge: toggle
    delay(5);
    Serial.print("after falling edge, Q=");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
