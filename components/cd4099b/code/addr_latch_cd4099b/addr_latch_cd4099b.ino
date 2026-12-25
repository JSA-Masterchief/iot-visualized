// CD4099B 8-bit addressable latch. Wiring: DATA on D2, WRITE DISABLE and RESET tied LOW.
// Address A0, A1, A2 on D3, D4, D5. Q0 read on D6, Q7 read on D7.
// Write 1 to latch 0, write 0 to latch 1 (latch 0 must hold), then write 1 to latch 7.

const int DATA_PIN = 2;
const int A_PIN[3] = {3, 4, 5};
const int Q0_PIN = 6;
const int Q7_PIN = 7;

void setAddress(int a) {
  for (int i = 0; i < 3; i++) digitalWrite(A_PIN[i], (a >> i) & 1);
}

void setup() {
  pinMode(DATA_PIN, OUTPUT);
  for (int i = 0; i < 3; i++) pinMode(A_PIN[i], OUTPUT);
  pinMode(Q0_PIN, INPUT);
  pinMode(Q7_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  setAddress(0);
  digitalWrite(DATA_PIN, HIGH);
  delay(5);
  Serial.print("write 1 to latch 0: Q0 = ");
  Serial.println(digitalRead(Q0_PIN));

  setAddress(1);                    // latch 0 is now unaddressed and should hold
  digitalWrite(DATA_PIN, LOW);
  delay(5);
  Serial.print("write 0 to latch 1: Q0 still = ");
  Serial.println(digitalRead(Q0_PIN));

  setAddress(7);
  digitalWrite(DATA_PIN, HIGH);
  delay(5);
  Serial.print("write 1 to latch 7: Q7 = ");
  Serial.println(digitalRead(Q7_PIN));
  delay(3000);
}
