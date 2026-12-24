// 74HC4052 (A group): select A0..A3 with S0 (bit 0) and S1 (bit 1), read the common pin COM A.
// Wiring: S0 (10) <- D2, S1 (9) <- D3, COM A (13) -> D4, A0 (12) <- D5, A1 (14) <- D6,
//         A2 (15) <- D7, A3 (11) <- D8, E (6) -> GND (enabled), VEE (7) -> GND, VCC (16) -> 5V, GND (8) -> GND.
// The sketch drives the four channels to a known pattern: D5 HIGH, D6 LOW, D7 HIGH, D8 LOW.
// Expected readings: channel 0 and 2 HIGH, channel 1 and 3 LOW.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  pinMode(5, OUTPUT); digitalWrite(5, HIGH);
  pinMode(6, OUTPUT); digitalWrite(6, LOW);
  pinMode(7, OUTPUT); digitalWrite(7, HIGH);
  pinMode(8, OUTPUT); digitalWrite(8, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int ch = 0; ch < 4; ch++) {
    digitalWrite(2, ch & 1);          // S0
    digitalWrite(3, (ch >> 1) & 1);   // S1
    delay(10);
    Serial.print("channel ");
    Serial.print(ch);
    Serial.print(" -> COM A reads ");
    Serial.println(digitalRead(4));
    delay(600);
  }
  delay(1000);
}
