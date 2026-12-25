// CD40193B presettable binary up/down counter. Wiring is the same as CD40192B: CLOCK UP on D2,
// CLOCK DOWN and PRESET ENABLE tied HIGH, RESET and J1..J4 tied LOW. Q1..Q4 on D3..D6 (Q1 = bit 0).
// CARRY on D7, BORROW on D8. Expect 0 to 15, then wrap. CARRY and BORROW are active LOW.

const int CLK_UP = 2;
const int Q_PIN[4] = {3, 4, 5, 6};
const int CARRY_PIN = 7;
const int BORROW_PIN = 8;

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) value |= digitalRead(Q_PIN[i]) << i;
  return value;
}

void setup() {
  pinMode(CLK_UP, OUTPUT);
  digitalWrite(CLK_UP, HIGH);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  pinMode(CARRY_PIN, INPUT);
  pinMode(BORROW_PIN, INPUT);
  Serial.begin(9600);
  delay(100);
}

void loop() {
  for (int n = 0; n < 17; n++) {
    digitalWrite(CLK_UP, LOW);
    delay(2);
    digitalWrite(CLK_UP, HIGH);   // rising edge counts
    delay(5);
    Serial.print("count ");
    Serial.print(readCount());
    Serial.print("  CARRY ");
    Serial.print(digitalRead(CARRY_PIN));
    Serial.print("  BORROW ");
    Serial.println(digitalRead(BORROW_PIN));
    delay(300);
  }
  delay(2000);
}
