// CD4585B 4-bit comparator, single chip.
// Word A bits A0..A3 on D2, D3, D4, D5. Word B bits B0..B3 on D6, D7, D8, D9.
// Outputs: A>B on D10, A=B on D11, A<B on D12.
// Cascade inputs: A>B IN low (pin 4), A<B IN low (pin 5), A=B IN high (pin 6).

const int A_PIN[4] = {2, 3, 4, 5};   // A0, A1, A2, A3 (pins 10, 7, 2, 15 on the chip)
const int B_PIN[4] = {6, 7, 8, 9};   // B0, B1, B2, B3 (pins 11, 9, 1, 14 on the chip)
const int GT_PIN = 10;
const int EQ_PIN = 11;
const int LT_PIN = 12;

void setWord(const int pins[], int value) {
  for (int i = 0; i < 4; i++) digitalWrite(pins[i], (value >> i) & 1);
}

void compare(int a, int b) {
  setWord(A_PIN, a);
  setWord(B_PIN, b);
  delay(5);
  Serial.print("A=");
  Serial.print(a);
  Serial.print(" B=");
  Serial.print(b);
  Serial.print("  A>B=");
  Serial.print(digitalRead(GT_PIN));
  Serial.print(" A=B=");
  Serial.print(digitalRead(EQ_PIN));
  Serial.print(" A<B=");
  Serial.println(digitalRead(LT_PIN));
}

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(A_PIN[i], OUTPUT);
    pinMode(B_PIN[i], OUTPUT);
  }
  pinMode(GT_PIN, INPUT);
  pinMode(EQ_PIN, INPUT);
  pinMode(LT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  compare(4, 12);
  compare(9, 6);
  compare(11, 11);
  delay(2000);
}
