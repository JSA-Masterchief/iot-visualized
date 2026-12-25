// 74F258 quad 2-to-1 mux (inverting), channel 1 used. A/B = pin 1 (D2), 1A = pin 2 (D3), 1B = pin 3 (D4), 1Y = pin 4 (D5).
// OE (pin 15) is tied LOW (enabled). Unused data inputs are tied LOW.
const int SEL_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;
const int Y_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(SEL_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  // 1A = 1 and 1B = 0. The output is inverted: selecting A gives 0 on 1Y, selecting B gives 1.
  digitalWrite(A_PIN, HIGH);
  digitalWrite(B_PIN, LOW);
  for (int sel = 0; sel < 2; sel++) {
    digitalWrite(SEL_PIN, sel);
    delay(5);
    Serial.print("A/B=");
    Serial.print(sel);
    Serial.print(" -> 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
