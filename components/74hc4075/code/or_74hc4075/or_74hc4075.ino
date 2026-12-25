// 74HC4075: gate 1 is tested with its inputs 1A, 1B, 1C driven by D2, D3, D4; the output 1Y goes to D5.
// Expected: 1Y is HIGH whenever any of the three inputs is HIGH.
// Wiring: 1A (3) <- D2, 1B (4) <- D3, 1C (5) <- D4, 1Y (6) -> D5, the other inputs tied to GND,
//         VCC (14) -> 5V, GND (7) -> GND.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int pattern = 0; pattern < 8; pattern++) {
    digitalWrite(2, (pattern >> 0) & 1);
    digitalWrite(3, (pattern >> 1) & 1);
    digitalWrite(4, (pattern >> 2) & 1);
    delay(5);
    Serial.print("inputs ");
    Serial.print(pattern & 1);
    Serial.print((pattern >> 1) & 1);
    Serial.print((pattern >> 2) & 1);
    Serial.print(" -> 1Y = ");
    Serial.println(digitalRead(5));
    delay(800);
  }
  delay(2000);
}
