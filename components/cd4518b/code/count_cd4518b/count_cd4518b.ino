// CD4518B: counter A counts on the positive CLOCK A edge while ENABLE A is HIGH. Read Q1A..Q4A (the BCD digit).
// Give 12 pulses: the digit runs 1..9, rolls over to 0, then 1 and 2.
// Wiring: CLOCK A (1) <- D2, ENABLE A (2) -> 5V, Q1A (3) -> D3, Q2A (4) -> D4, Q3A (5) -> D5, Q4A (6) -> D6,
//         RESET A (7) -> GND, CLOCK B (9) -> GND, ENABLE B (10) -> GND, RESET B (15) -> GND,
//         VDD (16) -> 5V, VSS (8) -> GND.

const int CLK = 2;
const int Q_PIN[4] = {3, 4, 5, 6};   // Q1A (1s) .. Q4A (8s)

int readDigit() {
  int value = 0;
  for (int i = 0; i < 4; i++) {
    value |= digitalRead(Q_PIN[i]) << i;
  }
  return value;
}

void setup() {
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int pulse = 1; pulse <= 12; pulse++) {
    digitalWrite(CLK, LOW);
    delay(2);
    digitalWrite(CLK, HIGH);     // positive-going edge: one count
    delay(2);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print(": BCD digit ");
    Serial.println(readDigit());
    delay(300);
  }
  delay(2000);
}
