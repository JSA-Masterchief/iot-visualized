// CD74AC540 / CD74ACT540: octal inverting buffer, channel 0 used
// Both output enables (OE1 pin 1, OE2 pin 19) are active LOW and tied LOW here, so the outputs are enabled.
// Input A0 (pin 2) is driven from D2. Output Y0 (pin 18) is read on D3. The output is INVERTED.
// Inputs A1 to A7 are tied LOW and their outputs are not read.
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
    Serial.print("A0=");
    Serial.print(level);
    Serial.print("  Y0=");
    Serial.print(y);
    Serial.println(y == !level ? "  ok (inverted)" : "  MISMATCH");
  }
  Serial.println("---");
  delay(2000);
}
