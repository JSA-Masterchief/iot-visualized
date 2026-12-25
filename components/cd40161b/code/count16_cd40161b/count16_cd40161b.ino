// CD40161B 4-bit binary counter with asynchronous clear. CLEAR on D2, CLOCK on D3.
// P1..P4 tied LOW, LOAD tied HIGH (no parallel load), PE and TE tied HIGH (counting enabled).
// Q1..Q4 read on A0..A3 (Q1 = bit 0). CARRY OUT read on D4.

const int CLEAR_PIN = 2;
const int CLK_PIN = 3;
const int CARRY_PIN = 4;
const int Q_PIN[4] = {A0, A1, A2, A3};

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) value |= digitalRead(Q_PIN[i]) << i;
  return value;
}

void setup() {
  pinMode(CLEAR_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(CARRY_PIN, INPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  digitalWrite(CLK_PIN, LOW);
  digitalWrite(CLEAR_PIN, LOW);     // clear
  delay(2);
  digitalWrite(CLEAR_PIN, HIGH);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 17; n++) {
    Serial.print("count ");
    Serial.print(readCount());
    Serial.print("  CARRY OUT ");
    Serial.println(digitalRead(CARRY_PIN));
    digitalWrite(CLK_PIN, HIGH);    // rising edge counts
    delay(3);
    digitalWrite(CLK_PIN, LOW);
    delay(3);
  }
  digitalWrite(CLEAR_PIN, LOW);     // clear, then start again
  delay(2);
  digitalWrite(CLEAR_PIN, HIGH);
  delay(2000);
}
