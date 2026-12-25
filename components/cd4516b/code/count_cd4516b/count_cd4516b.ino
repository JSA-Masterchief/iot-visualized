// CD4516B: count up in binary and read Q1 to Q4 (0 to 15). Give 20 pulses so it rolls over once.
// Wiring: CLOCK (15) <- D2, RESET (9) <- D3, Q1 (6) -> D4, Q2 (11) -> D5, Q3 (14) -> D6, Q4 (2) -> D7,
//         UP/DOWN (10) -> 5V, CARRY IN (5) -> GND, PRESET ENABLE (1) -> GND,
//         P1 (4), P2 (12), P3 (13), P4 (3) -> GND, VDD (16) -> 5V, VSS (8) -> GND.

const int CLK = 2;
const int RST = 3;
const int Q_PIN[4] = {4, 5, 6, 7};

int readCount() {
  int value = 0;
  for (int i = 0; i < 4; i++) {
    value |= digitalRead(Q_PIN[i]) << i;
  }
  return value;
}

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(RST, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  digitalWrite(CLK, LOW);
  digitalWrite(RST, HIGH);
  delay(2);
  digitalWrite(RST, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int pulse = 1; pulse <= 20; pulse++) {
    digitalWrite(CLK, HIGH);   // positive-going edge: one count
    delay(2);
    digitalWrite(CLK, LOW);
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print(": count ");
    Serial.println(readCount());
    delay(300);
  }
  digitalWrite(RST, HIGH);
  delay(2);
  digitalWrite(RST, LOW);
  delay(2000);
}
