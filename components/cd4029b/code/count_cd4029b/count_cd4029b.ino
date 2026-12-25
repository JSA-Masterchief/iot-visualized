// CD4029B: count up in binary and show the four bits 16 times, then start again.
// Wiring: CLOCK (15) <- D2, Q1 (6) -> D3, Q2 (11) -> D4, Q3 (14) -> D5, Q4 (2) -> D6,
//         PRESET ENABLE (1) -> GND, CARRY IN (5) -> GND, JAM 1..4 (4, 3, 12, 13) -> GND,
//         BINARY/DECADE (9) -> 5V, UP/DOWN (10) -> 5V, VDD (16) -> 5V, VSS (8) -> GND.

const int CLK = 2;
const int Q_PIN[4] = {3, 4, 5, 6};   // Q1 (bit 0) .. Q4 (bit 3)

void setup() {
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) {
    value |= digitalRead(Q_PIN[i]) << i;
  }
  return value;
}

void loop() {
  for (int pulse = 1; pulse <= 16; pulse++) {
    digitalWrite(CLK, HIGH);   // rising edge: one count
    delay(2);
    digitalWrite(CLK, LOW);
    delay(2);
    Serial.print("after pulse ");
    Serial.print(pulse);
    Serial.print(": count = ");
    Serial.println(readCount());
    delay(300);
  }
  delay(2000);
}
