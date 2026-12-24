// 74HC574: put the byte 0xA5 on D1..D8 and clock it in; read Q1 on D2.
// Wiring: OE (1) -> GND (outputs on), CLK (11) <- D2 (clock), 1D..8D (2..9) <- D3..D10 (data, shared with the reads),
//         1Q (19) -> A0 (read), VCC (20) -> 5V, GND (10) -> GND.

const int CLK = 2;
const int DATA_PINS[8] = {3, 4, 5, 6, 7, 8, 9, 10};

void setup() {
  pinMode(CLK, OUTPUT);
  for (int i = 0; i < 8; i++) pinMode(DATA_PINS[i], OUTPUT);
  digitalWrite(CLK, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 8; i++) digitalWrite(DATA_PINS[i], (0xA5 >> i) & 1);
  digitalWrite(CLK, HIGH);              // clock edge stores the byte
  delay(5);
  digitalWrite(CLK, LOW);
  delay(1000);
  Serial.println("stored 0xA5 (read back the 1Q pin on A0 to check)");
}
