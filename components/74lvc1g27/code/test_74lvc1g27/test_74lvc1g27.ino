// SN74LVC1G27 3-input NOR
// A on D2, B on D3, C on D4, Y on D5.
// 
// A on D2, B on D3, C on D4, Y read on D5. The sketch tries all eight A, B, C combinations.
const int A_PIN = 2, B_PIN = 3, C_PIN = 4, Y_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(C_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 8; v++) {
    int a = (v >> 2) & 1, b = (v >> 1) & 1, c = v & 1;
    digitalWrite(A_PIN, a);
    digitalWrite(B_PIN, b);
    digitalWrite(C_PIN, c);
    delay(5);
    int y = digitalRead(Y_PIN);
    int expected = !(a || b || c);
    Serial.print(a); Serial.print(b); Serial.print(c);
    Serial.print(" -> "); Serial.print(y);
    Serial.println(y == expected ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
