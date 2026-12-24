// 74HC147: drive one of inputs 1, 2 or 3 LOW at a time and read the BCD code on the four outputs.
// Wiring: I1 (11) <- D2, I2 (12) <- D3, I3 (13) <- D4, I4..I8 and I9 tied HIGH (5V), NC open,
//         Y0 (9) -> D5, Y1 (7) -> D6, Y2 (6) -> D7, Y3 (14) -> D8, VCC (16) -> 5V, GND (8) -> GND.
// The outputs are active LOW, so a LOW output counts as a 1 bit.

const int IN_PIN[3] = {2, 3, 4};   // inputs 1, 2, 3
const int OUT_PIN[4] = {5, 6, 7, 8};  // Y0, Y1, Y2, Y3

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(IN_PIN[i], OUTPUT);
    digitalWrite(IN_PIN[i], HIGH);   // inactive
  }
  for (int i = 0; i < 4; i++) pinMode(OUT_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int k = 0; k < 3; k++) {
    for (int i = 0; i < 3; i++) digitalWrite(IN_PIN[i], HIGH);
    digitalWrite(IN_PIN[k], LOW);          // make input k+1 active
    delay(5);
    int code = 0;
    for (int b = 0; b < 4; b++) {
      if (digitalRead(OUT_PIN[b]) == LOW) code |= (1 << b);   // active-LOW output
    }
    Serial.print("input ");
    Serial.print(k + 1);
    Serial.print(" active -> code ");
    Serial.println(code);
    delay(800);
  }
  delay(800);
}
