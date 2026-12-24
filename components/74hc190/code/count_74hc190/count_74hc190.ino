// 74HC190 decade counter: count up from 0 to 9 on a clock from D2 and read QA..QD on D3..D6.
// Wiring: CLK (pin 14) -> D2, QA (3) -> D3, QB (2) -> D4, QC (6) -> D5, QD (7) -> D6,
//         LOAD (11) -> 5V, CTEN (4) -> GND, D/U (5) -> GND (count up), A..D (15, 1, 10, 9) -> GND,
//         VCC (16) -> 5V, GND (8) -> GND.

const int CLK = 2;
const int BITS[4] = {3, 4, 5, 6};   // QA, QB, QC, QD

void setup() {
  pinMode(CLK, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(BITS[i], INPUT);
  digitalWrite(CLK, LOW);
  Serial.begin(9600);
}

int readCount() {
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(BITS[i]) << i;
  return v;
}

void loop() {
  digitalWrite(CLK, HIGH);
  delay(5);
  digitalWrite(CLK, LOW);
  delay(5);
  Serial.print("count = ");
  Serial.println(readCount());
  delay(500);
}
