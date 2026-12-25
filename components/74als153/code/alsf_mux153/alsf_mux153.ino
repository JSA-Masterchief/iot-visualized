// 74ALS153: dual 4-to-1 multiplexer, gate 1 only. Select A = D2 (LSB), B = D3 (MSB). Output 1Y = D4.
// 1C0 is tied HIGH and 1C1..1C3 are tied LOW, so 1Y = 1 only when the select is 0 (A = 0, B = 0).
// 1G is tied LOW (enabled). Gate 2 is disabled (2G tied HIGH).
const int A_PIN = 2;
const int B_PIN = 3;
const int Y_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 4; v++) {
    digitalWrite(A_PIN, v & 1);
    digitalWrite(B_PIN, (v >> 1) & 1);
    delay(5);
    Serial.print("select ");
    Serial.print(v);
    Serial.print(": 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
