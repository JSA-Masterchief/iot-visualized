// 74ALS174 hex D flip-flop: flip-flop 1 used
// Wiring: CLK -> D2, D input -> D3, Q output -> D4, VCC -> 5V, GND -> GND.
// Only flip-flop 1 is used. CLR (pin 1) is tied HIGH (inactive).
const int CLK_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  for (int d = 0; d < 2; d++) {
    digitalWrite(D_PIN, d);
    delay(5);
    digitalWrite(CLK_PIN, HIGH);      // rising edge stores D
    delay(5);
    Serial.print("D=");
    Serial.print(d);
    Serial.print(" stored, Q=");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
