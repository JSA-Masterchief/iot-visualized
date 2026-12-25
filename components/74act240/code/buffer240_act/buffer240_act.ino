// CD74AC240 / CD74ACT240: octal inverting buffer, channel 1 used
// Bank 1 output enable 1OE (pin 1) is active LOW and tied LOW here, so bank 1 is enabled.
// Input 1A0 (pin 2) is driven from D2. Output 1Y0 (pin 18) is read on D3. The output is INVERTED.
// Bank 2 is disabled (2OE, pin 19, tied HIGH).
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
    Serial.print("1A0=");
    Serial.print(level);
    Serial.print("  1Y0=");
    Serial.print(y);
    Serial.println(y == !level ? "  ok (inverted)" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
