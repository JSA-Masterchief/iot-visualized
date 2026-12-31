// 74HCT257 quad 2-to-1 multiplexer, channel 1. Select on D2 (LOW = A, HIGH = B), A on D3, B on D4, Y on D5.
// G is tied LOW (enabled); channels 2 to 4 are tied LOW. The sketch checks both select states for all A/B pairs.
const int SEL_PIN = 2, A_PIN = 3, B_PIN = 4, Y_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(SEL_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int combo = 0; combo < 8; combo++) {
    int sel = combo & 1, a = (combo >> 1) & 1, b = (combo >> 2) & 1;
    digitalWrite(SEL_PIN, sel);
    digitalWrite(A_PIN, a);
    digitalWrite(B_PIN, b);
    delay(5);
    int expected = sel ? b : a;
    int y = digitalRead(Y_PIN);
    Serial.print("sel="); Serial.print(sel);
    Serial.print(" A="); Serial.print(a);
    Serial.print(" B="); Serial.print(b);
    Serial.print(" -> Y="); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
