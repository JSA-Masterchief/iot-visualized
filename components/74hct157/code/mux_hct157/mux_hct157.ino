// 74HCT157 quad 2-to-1 selector, channel 1 used.
// SEL (A/B) on D2 (LOW picks 1A, HIGH picks 1B). 1A on D3, 1B on D4, output 1Y read on A0.
// Strobe G tied LOW (enabled). Other channels' inputs tied LOW.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(A0, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int sel = 0; sel < 2; sel++) {
    for (int a = 0; a < 2; a++) {
      for (int b = 0; b < 2; b++) {
        digitalWrite(2, sel);
        digitalWrite(3, a);
        digitalWrite(4, b);
        delay(5);
        int y = digitalRead(A0);
        Serial.print("SEL ");
        Serial.print(sel);
        Serial.print("  1A ");
        Serial.print(a);
        Serial.print("  1B ");
        Serial.print(b);
        Serial.print("  -> 1Y ");
        Serial.println(y);
        delay(200);
      }
    }
  }
  delay(2000);
}
