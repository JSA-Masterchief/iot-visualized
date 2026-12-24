// 74HC283: add two 4-bit numbers on the chip and read the 5-bit result back.
// Wiring: A0..A3 -> D2..D5, B0..B3 -> D6..D9, CIN -> GND,
// S0..S3 -> A0..A3 (read as inputs), COUT -> A4.

const int A_PINS[4] = {2, 3, 4, 5};
const int B_PINS[4] = {6, 7, 8, 9};
const int S_PINS[4] = {A0, A1, A2, A3};
const int COUT_PIN = A4;

void setNumber(const int pins[4], int value) {
  for (int i = 0; i < 4; i++) digitalWrite(pins[i], (value >> i) & 1);
}

int readSum() {
  int sum = 0;
  for (int i = 0; i < 4; i++) sum |= digitalRead(S_PINS[i]) << i;
  sum |= digitalRead(COUT_PIN) << 4;
  return sum;
}

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) {
    pinMode(A_PINS[i], OUTPUT);
    pinMode(B_PINS[i], OUTPUT);
    pinMode(S_PINS[i], INPUT);
  }
  pinMode(COUT_PIN, INPUT);
}

void loop() {
  for (int a = 0; a < 16; a++) {
    int b = (a * 5) % 16;
    setNumber(A_PINS, a);
    setNumber(B_PINS, b);
    delay(5);
    Serial.print(a); Serial.print(" + "); Serial.print(b);
    Serial.print(" = "); Serial.println(readSum());
    delay(500);
  }
}
