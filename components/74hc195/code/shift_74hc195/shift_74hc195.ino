// 74HC195: load 0101 in parallel, then read the outputs. PE LOW loads on the clock edge.
// Wiring: CP (10) -> D2, PE (9) -> D3, D0 (4) -> 5V, D1 (5) -> GND, D2 (6) -> 5V, D3 (7) -> GND,
//         MR (1) -> 5V (not reset), J (2) and K (3) -> GND (unused for parallel load),
//         Q0 (15) -> D4, Q1 (14) -> D5, Q2 (13) -> D6, Q3 (12) -> D7 (read),
//         VCC (16) -> 5V, GND (8) -> GND.

const int CLK = 2;
const int PE = 3;
const int Q_PINS[4] = {4, 5, 6, 7};   // Q0..Q3

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(PE, OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(Q_PINS[i], INPUT);
  digitalWrite(CLK, LOW);
  digitalWrite(PE, LOW);                // parallel load mode
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CLK, HIGH);              // rising edge loads D0..D3
  delay(5);
  digitalWrite(CLK, LOW);
  delay(5);
  Serial.print("Q3..Q0 = ");
  for (int i = 3; i >= 0; i--) Serial.print(digitalRead(Q_PINS[i]));
  Serial.println();
  delay(1000);
}
