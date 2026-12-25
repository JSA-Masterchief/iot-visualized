// 74ALS157A: quad 2-to-1 multiplexer, gate 1. Select AB = D2 (LOW picks 1A, HIGH picks 1B).
// Data 1A = D3, 1B = D4, output 1Y = D5. Strobe G is tied LOW (enabled).
const int AB_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;
const int Y_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(AB_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 8; v++) {
    digitalWrite(AB_PIN, v & 1);
    digitalWrite(A_PIN, (v >> 1) & 1);
    digitalWrite(B_PIN, (v >> 2) & 1);
    delay(5);
    Serial.print("AB=");
    Serial.print(v & 1);
    Serial.print(" 1A=");
    Serial.print((v >> 1) & 1);
    Serial.print(" 1B=");
    Serial.print((v >> 2) & 1);
    Serial.print(" -> 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
