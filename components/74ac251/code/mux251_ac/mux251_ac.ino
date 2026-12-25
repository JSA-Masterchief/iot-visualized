// CD74AC251: 8-to-1 mux, inputs I0 and I1 used
// With S2 and S1 tied LOW, the mux picks I0 (S0 LOW) or I1 (S0 HIGH).
// S0 (pin 11) on D2, I0 (pin 4) on D3, I1 (pin 3) on D4. Output Y (pin 5) is read on D5.
// OE (pin 7) is active LOW and tied LOW, so the output is enabled.
const int S0_PIN = 2;
const int I0_PIN = 3;
const int I1_PIN = 4;
const int Y_PIN = 5;

void setup() {
  pinMode(S0_PIN, OUTPUT);
  pinMode(I0_PIN, OUTPUT);
  pinMode(I1_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int s = 0; s < 2; s++) {
    for (int i0 = 0; i0 < 2; i0++) {
      for (int i1 = 0; i1 < 2; i1++) {
        digitalWrite(S0_PIN, s);
        digitalWrite(I0_PIN, i0);
        digitalWrite(I1_PIN, i1);
        delay(5);
        int expected = s ? i1 : i0;
        int y = digitalRead(Y_PIN);
        Serial.print("S0=");
        Serial.print(s);
        Serial.print(" I0=");
        Serial.print(i0);
        Serial.print(" I1=");
        Serial.print(i1);
        Serial.print("  Y=");
        Serial.print(y);
        Serial.println(y == expected ? "  ok" : "  MISMATCH");
      }
    }
  }
  Serial.println("---");
  delay(3000);
}
