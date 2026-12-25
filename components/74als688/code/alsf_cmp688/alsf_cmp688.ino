// 74ALS688 identity comparator. Bit 0 is compared: P0 = pin 2 (D2), Q0 = pin 3 (D3), P = Q = pin 19 (D4).
// G (pin 1) is tied LOW (enabled). Bits 1 to 7 are tied LOW on both sides, so they always match.
const int P0_PIN = 2;
const int Q0_PIN = 3;
const int PEQ_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(P0_PIN, OUTPUT);
  pinMode(Q0_PIN, OUTPUT);
  pinMode(PEQ_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 4; v++) {
    int p = (v >> 1) & 1;
    int q = v & 1;
    digitalWrite(P0_PIN, p);
    digitalWrite(Q0_PIN, q);
    delay(5);
    Serial.print("P0=");
    Serial.print(p);
    Serial.print(" Q0=");
    Serial.print(q);
    Serial.print(" -> P=Q is ");
    Serial.println(digitalRead(PEQ_PIN) == LOW ? "equal (LOW)" : "not equal (HIGH)");
  }
  Serial.println();
  delay(2000);
}
