// 74HC597: shift 0xA5 in on DS (serial), then pulse STCP and read Q7 on D2.
// Wiring: DS (14) <- D3, SHCP (11) <- D4, STCP (12) <- D5, Q7 (9) -> D2 (read),
//         MR (10) -> 5V, PL (13) -> 5V, D0..D7 (15, 1..7) -> GND, VCC (16) -> 5V, GND (8) -> GND.

const int Q7 = 2, DS = 3, SHCP = 4, STCP = 5;

void setup() {
  pinMode(Q7, INPUT);
  pinMode(DS, OUTPUT);
  pinMode(SHCP, OUTPUT);
  pinMode(STCP, OUTPUT);
  digitalWrite(SHCP, LOW);
  digitalWrite(STCP, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int i = 7; i >= 0; i--) {
    digitalWrite(DS, (0xA5 >> i) & 1);
    digitalWrite(SHCP, HIGH); delayMicroseconds(10);
    digitalWrite(SHCP, LOW);  delayMicroseconds(10);
  }
  digitalWrite(STCP, HIGH); delayMicroseconds(10);   // store
  digitalWrite(STCP, LOW);
  Serial.print("Q7 after shifting 0xA5 = ");
  Serial.println(digitalRead(Q7));
  delay(1000);
}
