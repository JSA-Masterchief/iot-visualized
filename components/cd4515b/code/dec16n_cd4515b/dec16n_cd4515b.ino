// CD4515B 4-bit latch and 4-to-16 decoder. Same wiring as CD4514B: STROBE on D2, DATA 1..4 on D3..D6,
// INHIBIT tied LOW. Outputs S0, S3, S9, S15 read on A0..A3. The selected output is LOW (others HIGH).

const int STROBE_PIN = 2;
const int DATA_PIN[4] = {3, 4, 5, 6};
const int READ_PIN[4] = {A0, A1, A2, A3};   // S0, S3, S9, S15

void setup() {
  pinMode(STROBE_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(DATA_PIN[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(READ_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 16; n++) {
    for (int bit = 0; bit < 4; bit++) digitalWrite(DATA_PIN[bit], (n >> bit) & 1);
    digitalWrite(STROBE_PIN, HIGH);
    delay(5);
    digitalWrite(STROBE_PIN, LOW);
    delay(5);
    Serial.print("data ");
    Serial.print(n);
    Serial.print("  S0 S3 S9 S15 = ");
    for (int i = 0; i < 4; i++) Serial.print(digitalRead(READ_PIN[i]));
    Serial.println();
    delay(500);
  }
  delay(2000);
}
