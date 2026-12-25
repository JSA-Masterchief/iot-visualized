// 74LS112A flip-flop 1 toggles on each falling clock edge
// Wiring: 1CLK on D2 on D2 (clock), 1Q on D4. The J, K, preset and clear inputs are tied to 5V.
// The output toggles on the falling clock edge while J = K = HIGH.

const int CLK = 2;
const int Q = 4;

void setup() {
  Serial.begin(9600);
  pinMode(CLK, OUTPUT);
  pinMode(Q, INPUT);
  digitalWrite(CLK, HIGH);
}

void loop() {
  for (int i = 0; i < 6; i++) {
    digitalWrite(CLK, HIGH);
    delay(5);
    digitalWrite(CLK, LOW);   // falling edge: the flip-flop samples J and K here
    delay(5);
    Serial.print("pulse ");
    Serial.print(i + 1);
    Serial.print(": 1Q = ");
    Serial.println(digitalRead(Q));
  }
  Serial.println();
  delay(2000);
}
