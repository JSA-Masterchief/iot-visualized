// 74F283 adder used for two 2-bit numbers. A1 = pin 5 (D2), B1 = pin 6 (D3), S1 = pin 4 (D4).
// A2 = pin 3 (D5), B2 = pin 2 (D6), S2 = pin 1 (D7), S3 = pin 13 (D8) (this is bit 2 of the sum, the carry out of bit 2).
// C0 (pin 7) is tied LOW. A3, B3, A4, B4 are tied LOW, so the sum is at most 3 bits (0..7).
const int A1_PIN = 2;
const int B1_PIN = 3;
const int S1_PIN = 4;
const int A2_PIN = 5;
const int B2_PIN = 6;
const int S2_PIN = 7;
const int S3_PIN = 8;

void setup() {
  Serial.begin(9600);
  pinMode(A1_PIN, OUTPUT);
  pinMode(B1_PIN, OUTPUT);
  pinMode(A2_PIN, OUTPUT);
  pinMode(B2_PIN, OUTPUT);
  pinMode(S1_PIN, INPUT);
  pinMode(S2_PIN, INPUT);
  pinMode(S3_PIN, INPUT);
}

void loop() {
  for (int a = 0; a < 4; a++) {
    for (int b = 0; b < 4; b++) {
      digitalWrite(A1_PIN, a & 1);
      digitalWrite(A2_PIN, (a >> 1) & 1);
      digitalWrite(B1_PIN, b & 1);
      digitalWrite(B2_PIN, (b >> 1) & 1);
      delay(5);
      int sum = digitalRead(S1_PIN) + 2 * digitalRead(S2_PIN) + 4 * digitalRead(S3_PIN);
      Serial.print(a);
      Serial.print(" + ");
      Serial.print(b);
      Serial.print(" = ");
      Serial.println(sum);
    }
  }
  Serial.println();
  delay(3000);
}
