// CD74AC280 / CD74ACT280: 9-bit odd/even parity, inputs I0 and I1 used
// Inputs I0 (pin 8) on D2 and I1 (pin 9) on D3. The other seven inputs are tied LOW.
// SUM EVEN (pin 5) is read on D4 and SUM ODD (pin 6) on D5.
// With only I0 and I1 varying, the count of HIGH inputs is 0, 1 or 2.
const int I0_PIN = 2;
const int I1_PIN = 3;
const int EVEN_PIN = 4;
const int ODD_PIN = 5;

void setup() {
  pinMode(I0_PIN, OUTPUT);
  pinMode(I1_PIN, OUTPUT);
  pinMode(EVEN_PIN, INPUT);
  pinMode(ODD_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int a = 0; a < 2; a++) {
    for (int b = 0; b < 2; b++) {
      digitalWrite(I0_PIN, a);
      digitalWrite(I1_PIN, b);
      delay(10);
      int even = digitalRead(EVEN_PIN);
      int odd = digitalRead(ODD_PIN);
      int expectEven = ((a + b) % 2 == 0) ? 1 : 0;
      Serial.print("I0=");
      Serial.print(a);
      Serial.print(" I1=");
      Serial.print(b);
      Serial.print("  EVEN=");
      Serial.print(even);
      Serial.print(" ODD=");
      Serial.print(odd);
      Serial.println((even == expectEven && odd == !expectEven) ? "  ok" : "  MISMATCH");
    }
  }
  Serial.println("---");
  delay(3000);
}
