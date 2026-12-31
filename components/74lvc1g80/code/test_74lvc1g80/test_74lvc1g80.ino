// SN74LVC1G80 D flip-flop, inverted output
// Loads D and clocks it in; Q-bar on D4 must equal NOT D.
// 
// CLK on D2, D on D3, Q-bar on D4. Q-bar is the inverse of the stored bit, so the sketch expects NOT D.
const int CLK_PIN = 2;
const int D_PIN = 3;
const int QN_PIN = 4;

void pulse() {
  digitalWrite(CLK_PIN, LOW);
  delay(2);
  digitalWrite(CLK_PIN, HIGH);   // rising edge captures D
  delay(2);
  digitalWrite(CLK_PIN, LOW);
}

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(QN_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  int pattern[4] = {1, 0, 1, 1};
  for (int i = 0; i < 4; i++) {
    digitalWrite(D_PIN, pattern[i]);
    delay(2);
    pulse();
    delay(2);
    int qn = digitalRead(QN_PIN);
    Serial.print("D="); Serial.print(pattern[i]);
    Serial.print(" -> Q-bar="); Serial.print(qn);
    Serial.println(qn == !pattern[i] ? "  ok" : "  MISMATCH");
  }
  delay(2000);
}
