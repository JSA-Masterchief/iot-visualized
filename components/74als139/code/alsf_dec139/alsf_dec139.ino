// 74ALS139: dual 2-to-4 decoder, gate 1 only. Address A = D2 (LSB), B = D3 (MSB).
// Enable 1G is tied LOW (enabled). Outputs 1Y0..1Y3 are on D4..D7, active LOW.
const int A_PIN = 2;
const int B_PIN = 3;
const int Y[4] = {4, 5, 6, 7};

void setup() {
  Serial.begin(9600);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Y[i], INPUT);
}

void loop() {
  for (int v = 0; v < 4; v++) {
    digitalWrite(A_PIN, v & 1);
    digitalWrite(B_PIN, (v >> 1) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(v);
    Serial.print(" -> LOW output: 1Y");
    for (int i = 0; i < 4; i++) {
      if (digitalRead(Y[i]) == LOW) {
        Serial.println(i);
      }
    }
  }
  Serial.println();
  delay(2000);
}
