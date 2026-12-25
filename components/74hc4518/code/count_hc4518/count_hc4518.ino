// 74HC4518 dual BCD counter, counter 1 used.
// 1CP on D2, 1E tied HIGH (count on the rising clock edge), 1MR tied LOW (no reset).
// Outputs 1Q0..1Q3 read on A0..A3 (1Q0 is bit 0). Counter 2 is idle: its clock, enable and reset tied LOW.

const int CLK = 2;
const int Q_PIN[4] = {A0, A1, A2, A3};

int readCount() {
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(Q_PIN[i]) << i;
  return v;
}

void setup() {
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 12; n++) {
    digitalWrite(CLK, HIGH);
    delay(5);
    digitalWrite(CLK, LOW);
    delay(5);
    Serial.print("count ");
    Serial.println(readCount());        // expect 1..9, 0, 1, 2 ...
  }
  delay(2000);
}
