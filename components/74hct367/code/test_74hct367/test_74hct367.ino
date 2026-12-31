// 74HCT367 hex buffer, 3-state. Buffer 1 (1A on D2, 1Y on D3) and buffer 2 (2A on D4, 2Y on D5).
// OE1 and OE2 are tied LOW (enabled). The unused inputs 3A..6A are tied LOW.
// The sketch drives the two inputs with opposite levels and checks that each output follows its input.
const int A1_PIN = 2, Y1_PIN = 3, A2_PIN = 4, Y2_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(A1_PIN, OUTPUT);
  pinMode(Y1_PIN, INPUT);
  pinMode(A2_PIN, OUTPUT);
  pinMode(Y2_PIN, INPUT);
}

void loop() {
  for (int v = 0; v <= 1; v++) {
    digitalWrite(A1_PIN, v);
    digitalWrite(A2_PIN, !v);
    delay(5);
    int y1 = digitalRead(Y1_PIN), y2 = digitalRead(Y2_PIN);
    Serial.print("A1="); Serial.print(v); Serial.print(" -> Y1="); Serial.print(y1);
    Serial.print("   A2="); Serial.print(!v); Serial.print(" -> Y2="); Serial.print(y2);
    Serial.println((y1 == v && y2 == !v) ? "  ok" : "  MISMATCH");
  }
  delay(2000);
}
