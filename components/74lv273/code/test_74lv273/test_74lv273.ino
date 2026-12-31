// 74LV273 octal D flip-flop with common clock and active-LOW clear.
// CLR is tied HIGH (not clearing). CLK on D2. D on channel 1 (D3) and channel 2 (D4); Q1 on D5, Q2 on D6.
// Channels 3..8 have their D inputs tied LOW. The sketch loads D1 and D2, clocks them in, and reads Q.
const int CLK_PIN = 2, D1_PIN = 3, D2_PIN = 4, Q1_PIN = 5, Q2_PIN = 6;

void pulse() {
  digitalWrite(CLK_PIN, LOW);
  delay(2);
  digitalWrite(CLK_PIN, HIGH);   // rising edge stores all D inputs
  delay(2);
  digitalWrite(CLK_PIN, LOW);
}

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(D1_PIN, OUTPUT);
  pinMode(D2_PIN, OUTPUT);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q2_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  int pattern[4][2] = {{1, 0}, {0, 1}, {1, 1}, {0, 0}};
  for (int i = 0; i < 4; i++) {
    digitalWrite(D1_PIN, pattern[i][0]);
    digitalWrite(D2_PIN, pattern[i][1]);
    delay(2);
    pulse();
    delay(2);
    Serial.print("D1="); Serial.print(pattern[i][0]);
    Serial.print(" D2="); Serial.print(pattern[i][1]);
    Serial.print(" -> Q1="); Serial.print(digitalRead(Q1_PIN));
    Serial.print(" Q2="); Serial.println(digitalRead(Q2_PIN));
  }
  delay(2000);
}
