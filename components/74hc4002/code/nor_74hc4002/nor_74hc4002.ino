// 74HC4002: gate 1 with input 1A on D2 and inputs 1B..1D tied LOW. Output 1Y is read on D3.
// Expected: 1Y is the inverse of 1A (HIGH when D2 is LOW).
// Gate 2: input 2A on D4, 2B..2D tied LOW, output 2Y read on D5.
// Wiring: 1A (2) <- D2, 1Y (1) -> D3, 1B (3), 1C (4), 1D (5) -> GND, 2A (9) <- D4, 2B (10), 2C (11), 2D (12) -> GND,
//         2Y (13) -> D5, VCC (14) -> 5V, GND (7) -> GND.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(2, level);
    digitalWrite(4, level);
    delay(10);
    Serial.print("input ");
    Serial.print(level);
    Serial.print("  1Y = ");
    Serial.print(digitalRead(3));
    Serial.print("  2Y = ");
    Serial.println(digitalRead(5));
    delay(1000);
  }
}
