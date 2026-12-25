// CD4052B dual 4-channel multiplexer, X side used as a 4-to-1 selector.
// X CH0..X CH3 on D2..D5 are driven by the Uno (levels 1, 0, 1, 0). X COMMON is read on A0.
// A on D6 (weight 1), B on D7 (weight 2). INH, VEE and VSS are tied to GND. VDD is 5 V.
// Expect COMMON to follow the selected channel: addr 0 -> 1, addr 1 -> 0, addr 2 -> 1, addr 3 -> 0.

const int CH_PIN[4] = {2, 3, 4, 5};
const int COM_PIN = A0;
const int A_PIN = 6;
const int B_PIN = 7;

void setup() {
  for (int i = 0; i < 4; i++) pinMode(CH_PIN[i], OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(COM_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int level[4] = {1, 0, 1, 0};
  for (int i = 0; i < 4; i++) digitalWrite(CH_PIN[i], level[i]);

  for (int addr = 0; addr < 4; addr++) {
    digitalWrite(A_PIN, addr & 1);
    digitalWrite(B_PIN, (addr >> 1) & 1);
    delay(5);
    Serial.print("select ");
    Serial.print(addr);
    Serial.print(" driven ");
    Serial.print(level[addr]);
    Serial.print(" COMMON reads ");
    Serial.println(digitalRead(COM_PIN));
  }
  delay(2000);
}
