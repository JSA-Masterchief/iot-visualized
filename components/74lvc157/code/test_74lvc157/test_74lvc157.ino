// SN74LVC157A quad 2-to-1 selector. Select (A/B, pin 1) on D2. Channel 1: input A on D3, input B on D4, output 1Y on D5.
// G (pin 15) is active LOW and tied LOW (enabled). The other three channels are tied off.
const int SEL_PIN = 2, A_PIN = 3, B_PIN = 4, Y_PIN = 5;

void setup() {
  pinMode(SEL_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int sel = 0; sel <= 1; sel++) {
    for (int combo = 0; combo < 4; combo++) {
      int a = (combo >> 1) & 1, b = combo & 1;
      digitalWrite(SEL_PIN, sel);
      digitalWrite(A_PIN, a);
      digitalWrite(B_PIN, b);
      delay(5);
      int y = digitalRead(Y_PIN);
      int expected = sel ? b : a;
      Serial.print("sel="); Serial.print(sel);
      Serial.print(" A="); Serial.print(a);
      Serial.print(" B="); Serial.print(b);
      Serial.print(" -> Y="); Serial.println(y == expected ? String(y) + " ok" : String(y) + " MISMATCH");
    }
  }
  delay(2000);
}
