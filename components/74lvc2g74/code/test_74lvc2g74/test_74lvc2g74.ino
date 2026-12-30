// SN74LVC2G74 D flip-flop
// Loads D and clocks it into Q.
// 
// CLK on D2, D on D3, Q on D4. The sketch loads a value on D and pulses CLK, so Q follows D on each rising edge.
const int CLK_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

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
  pinMode(Q_PIN, INPUT);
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
    Serial.print("D="); Serial.print(pattern[i]);
    Serial.print(" -> Q="); Serial.println(digitalRead(Q_PIN));
  }
  delay(2000);
}
