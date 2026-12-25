// CD4063B 4-bit comparator, single chip.
// Word A bits A0..A3 on D2..D5. Word B bits B0..B3 on D6..D9.
// Outputs: A>B on D10, A=B on D11, A<B on D12.
// Cascade inputs: (A<B) IN low, (A=B) IN high, (A>B) IN low (from the datasheet, single chip).

const int A_PIN[4] = {2, 3, 4, 5};   // A0..A3
const int B_PIN[4] = {6, 7, 8, 9};   // B0..B3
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
  compare(5, 3);
  compare(2, 9);
  compare(7, 7);
  delay(2000);
}
