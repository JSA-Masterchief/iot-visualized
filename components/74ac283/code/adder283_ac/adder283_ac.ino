// CD74AC283 / CD74ACT283: 4-bit adder, bit 0 used
// Adds two 4-bit numbers. Here only bit 0 is driven: A0 (pin 5) on D2, B0 (pin 6) on D3.
// The sum bit S0 (pin 4) is read on D4. Carry in CIN (pin 7) is LOW, and A1 to A3, B1 to B3 are LOW.
// With these inputs S0 must equal A0 XOR B0.
const int A_PIN = 2;
const int B_PIN = 3;
const int S_PIN = 4;

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(S_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int a = 0; a < 2; a++) {
    for (int b = 0; b < 2; b++) {
      digitalWrite(A_PIN, a);
      digitalWrite(B_PIN, b);
      delay(10);
      int s = digitalRead(S_PIN);
      Serial.print("A0=");
      Serial.print(a);
      Serial.print(" B0=");
      Serial.print(b);
      Serial.print("  S0=");
      Serial.print(s);
      Serial.println(s == (a ^ b) ? "  ok" : "  MISMATCH");
    }
  }
  Serial.println("---");
  delay(3000);
}
