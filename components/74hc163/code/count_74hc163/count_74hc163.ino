// 74HC163: count 20 rising edges on CLK and print the 4-bit count after each one.
// Each line should be one more than the last, modulo 16 (the count may start at any value).
// Wiring: CLK (2) <- D2, QA (14) -> D3, QB (13) -> D4, QC (12) -> D5, QD (11) -> D6,
//         CLR (1), ENP (7), ENT (10), LOAD (9) -> 5V, A..D (3..6) -> GND, GND (8) -> GND, VCC (16) -> 5V.

const int CLK = 2;
const int Q_PIN[4] = {3, 4, 5, 6};   // QA (bit 0) .. QD (bit 3)

int readCount() {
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
  for (int pulse = 1; pulse <= 20; pulse++) {
    digitalWrite(CLK, LOW);
    delayMicroseconds(50);
    digitalWrite(CLK, HIGH);     // rising edge: one count
    delayMicroseconds(50);
    Serial.print("pulse ");
    Serial.print(pulse);
    Serial.print(": count ");
    Serial.println(readCount());
    delay(200);
  }
  delay(2000);
}
