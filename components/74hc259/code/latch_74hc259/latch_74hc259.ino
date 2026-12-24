// 74HC259: write single bits into an 8-bit addressable latch and read the first three outputs.
// Wiring: S0..S2 -> D2..D4 (address), D -> D5 (data), G -> GND (writes happen at once),
// CLR -> 5V (no clear), Q0..Q2 -> A0..A2 (read back). Q3..Q7 are not wired.

const int ADDR[3] = {2, 3, 4};
const int DATA_PIN = 5;

void writeLatch(int address, int bit) {
  for (int i = 0; i < 3; i++) digitalWrite(ADDR[i], (address >> i) & 1);
  digitalWrite(DATA_PIN, bit);
  delay(1);
}

void report(const char *what) {
  Serial.print(what);
  Serial.print("   Q2 Q1 Q0 = ");
  Serial.print(digitalRead(A2));
  Serial.print(digitalRead(A1));
  Serial.println(digitalRead(A0));
}

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(ADDR[i], OUTPUT);
  pinMode(DATA_PIN, OUTPUT);
  pinMode(A0, INPUT);
  pinMode(A1, INPUT);
  pinMode(A2, INPUT);
}

void loop() {
  writeLatch(2, 1);  report("write latch 2 = 1");
  writeLatch(0, 1);  report("write latch 0 = 1");
  writeLatch(2, 0);  report("write latch 2 = 0");
  delay(2000);
}
