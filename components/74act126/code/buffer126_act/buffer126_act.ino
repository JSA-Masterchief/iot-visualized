// SN74AC126 / SN74ACT126: quad buffer, 3-state, channel 1 used
// 1OE (pin 1) is active HIGH and tied HIGH here, so buffer 1 is enabled.
// Input 1A (pin 2) is driven from D2. Output 1Y (pin 3) is read on D3.
// Buffers 2 to 4 are disabled (their OE pins are tied LOW) and their inputs are tied LOW.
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
    Serial.print("1A=");
    Serial.print(level);
    Serial.print("  1Y=");
    Serial.print(y);
    Serial.println(y == level ? "  ok" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
