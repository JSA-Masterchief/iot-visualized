// 74ALS151: 8-to-1 multiplexer. Select A = D2 (LSB), B = D3, C = D4 (MSB). Output Y = D5, complement W = D6.
// D0 is tied HIGH (5 V) and D1..D7 are tied LOW, so Y = 1 only when the select is 000.
const int SEL[3] = {2, 3, 4};
const int Y_PIN = 5;
const int W_PIN = 6;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(SEL[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
  pinMode(W_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 8; v++) {
    digitalWrite(SEL[0], v & 1);
    digitalWrite(SEL[1], (v >> 1) & 1);
    digitalWrite(SEL[2], (v >> 2) & 1);
    delay(5);
    Serial.print("select ");
    Serial.print(v);
    Serial.print(": Y=");
    Serial.print(digitalRead(Y_PIN));
    Serial.print(" W=");
    Serial.println(digitalRead(W_PIN));
  }
  Serial.println();
  delay(2000);
}
