// 74ALS163B: 4-bit binary counter, synchronous clear. Same wiring as the 74ALS161B.
// CLK = D2. Outputs QA (LSB) = D3, QB = D4, QC = D5, QD (MSB) = D6.
// CLR, LOAD, ENP and ENT are tied HIGH (count enabled). Data A..D are tied LOW.
const int CLK_PIN = 2;
const int Q[4] = {3, 4, 5, 6};

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q[i], INPUT);
}

void loop() {
  for (int n = 0; n < 18; n++) {
    digitalWrite(CLK_PIN, HIGH);     // rising edge counts
    delay(5);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    int value = 0;
    for (int i = 0; i < 4; i++) {
      value |= digitalRead(Q[i]) << i;
    }
    Serial.println(value);           // 1..15, then 0 again
  }
  Serial.println();
  delay(2000);
}
