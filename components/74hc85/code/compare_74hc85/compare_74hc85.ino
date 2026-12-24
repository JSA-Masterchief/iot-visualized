// 74HC85: compare A with a fixed B = 7 and print the result. A counts 0 to 15.
// Wiring: A0..A3 -> D2..D5 (A0 is the 1s bit), B0..B3 -> D6..D9,
// (A<B) out -> D10, (A=B) out -> D11, (A>B) out -> D12.
// Cascade inputs: (A<B) IN and (A>B) IN tied to GND, (A=B) IN tied to 5V.

const int A_PINS[4] = {2, 3, 4, 5};
const int B_PINS[4] = {6, 7, 8, 9};
const int LT_PIN = 10, EQ_PIN = 11, GT_PIN = 12;

void setNumber(const int pins[4], int value) {
  for (int i = 0; i < 4; i++) digitalWrite(pins[i], (value >> i) & 1);
}

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(A_PINS[i], OUTPUT);
    pinMode(B_PINS[i], OUTPUT);
  }
  pinMode(LT_PIN, INPUT);
  pinMode(EQ_PIN, INPUT);
  pinMode(GT_PIN, INPUT);
}

void loop() {
  for (int a = 0; a < 16; a++) {
    setNumber(A_PINS, a);
    setNumber(B_PINS, 7);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print("  B=7  ");
    if (digitalRead(LT_PIN)) Serial.println("A < B");
    else if (digitalRead(EQ_PIN)) Serial.println("A = B");
    else Serial.println("A > B");
    delay(500);
  }
}
