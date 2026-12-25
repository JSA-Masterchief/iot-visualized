// CD4094B: shift the byte 0xA5 in MSB first, strobe it, then read Q1 to Q4 (the low nibble).
// Q1 holds bit 0 of the byte: 0xA5 has a low nibble of 0101, so Q1 = 1, Q2 = 0, Q3 = 1, Q4 = 0.
// Wiring: DATA (2) <- D2, CLOCK (3) <- D3, STROBE (1) <- D4, Q1 (4) -> D5, Q2 (5) -> D6,
//         Q3 (6) -> D7, Q4 (7) -> D8, OUTPUT ENABLE (15) -> 5V, VDD (16) -> 5V, VSS (8) -> GND.

const int DATA = 2;
const int CLK = 3;
const int STB = 4;
const int Q_PIN[4] = {5, 6, 7, 8};   // Q1 .. Q4

void shiftByte(byte value) {
  for (int bit = 7; bit >= 0; bit--) {          // most significant bit first
    digitalWrite(DATA, (value >> bit) & 1);
    digitalWrite(CLK, HIGH);                    // positive edge shifts the bit in
    delayMicroseconds(10);
    digitalWrite(CLK, LOW);
    delayMicroseconds(10);
  }
}

void setup() {
  pinMode(DATA, OUTPUT);
  pinMode(CLK, OUTPUT);
  pinMode(STB, OUTPUT);
  digitalWrite(CLK, LOW);
  digitalWrite(STB, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  shiftByte(0xA5);
  digitalWrite(STB, HIGH);                      // copy the register to the outputs
  delayMicroseconds(10);
  digitalWrite(STB, LOW);

  int low = 0;
  for (int i = 0; i < 4; i++) {
    low |= digitalRead(Q_PIN[i]) << i;
  }
  Serial.print("low nibble read = ");
  Serial.print(low);
  Serial.println(" (expected 5)");
  delay(1000);
}
