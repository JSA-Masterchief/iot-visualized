// SN74AC241 / SN74ACT241: octal buffer, bank 1 channel 1 used
// 1OE (pin 1) is active LOW and tied LOW here, so bank 1 is enabled.
// Input 1A1 (pin 2) is driven from D2. Output 1Y1 (pin 18) is read on D3.
// Bank 2 is disabled: its enable 2OE (pin 19) is active HIGH and tied LOW.
const int A_PIN = 2;
const int Y_PIN = 3;

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level < 2; level++) {
    digitalWrite(A_PIN, level);
    delay(10);
    int y = digitalRead(Y_PIN);
    Serial.print("1A1=");
    Serial.print(level);
    Serial.print("  1Y1=");
    Serial.print(y);
    Serial.println(y == level ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
