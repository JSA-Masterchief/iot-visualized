// CD74AC163: 4-bit synchronous binary counter, counting from a cleared state
// CLR (pin 1) on D7 (active LOW), CLK (pin 2) on D2. Outputs QA (pin 14), QB (13), QC (12), QD (11) on D3, D4, D5, D6.
// Parallel data A to D is tied LOW, LOAD is tied HIGH (no load), ENP and ENT are tied HIGH (count enabled).
const int CLR_PIN = 7;
const int CLK_PIN = 2;
const int Q_PIN[4] = {3, 4, 5, 6};   // Q_PIN[0] is QA (bit 0)

int readCount() {
  int v = 0;
  for (int bit = 0; bit < 4; bit++) {
    v |= (digitalRead(Q_PIN[bit]) << bit);
  }
  return v;
}

void setup() {
  pinMode(CLR_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  for (int bit = 0; bit < 4; bit++) {
    pinMode(Q_PIN[bit], INPUT);
  }
  digitalWrite(CLR_PIN, HIGH);
  digitalWrite(CLK_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  // Clear: CLR goes LOW, then one rising clock edge is needed to clear the counter.
  digitalWrite(CLR_PIN, LOW);
  digitalWrite(CLK_PIN, HIGH);
  delay(5);
  digitalWrite(CLK_PIN, LOW);
  delay(5);
  digitalWrite(CLR_PIN, HIGH);

  int expected = 0;
  int bad = 0;
  for (int n = 0; n < 20; n++) {
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
    expected = (expected + 1) & 15;
    int got = readCount();
    if (got != expected) bad++;
    digitalWrite(CLK_PIN, LOW);
    delay(5);
  }
  Serial.print("20 clocks after clear, count mismatches: ");
  Serial.println(bad);
  delay(3000);
}
