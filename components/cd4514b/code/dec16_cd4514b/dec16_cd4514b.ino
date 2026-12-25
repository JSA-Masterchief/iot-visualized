// CD4514B 4-bit latch and 4-to-16 decoder. STROBE on D2 (HIGH = transparent).
// DATA 1 (bit 0) on D3, DATA 2 on D4, DATA 3 on D5, DATA 4 (bit 3) on D6. INHIBIT tied LOW.
// Outputs S0, S3, S9, S15 read on A0..A3. The selected output is HIGH.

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
    digitalWrite(STROBE_PIN, HIGH);   // transparent: decoder follows DATA
    delay(5);
    digitalWrite(STROBE_PIN, LOW);    // latch holds the value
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
