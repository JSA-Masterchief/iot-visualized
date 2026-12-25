// 74F175: quad D flip-flop, gate 1 used. CLK = D2, 1D = D3, 1Q = D4. CLR is tied HIGH (inactive).
// The unused flip-flops take their D inputs from GND (tied on the board).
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
    digitalWrite(CLK_PIN, HIGH);     // rising edge stores D
    delay(5);
    Serial.print("D=");
    Serial.print(d);
    Serial.print(" stored, 1Q=");
    Serial.println(digitalRead(Q_PIN));
    digitalWrite(CLK_PIN, LOW);
    delay(5);
  }
  Serial.println();
  delay(2000);
}
