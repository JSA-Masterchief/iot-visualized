// 74LS42 BCD to decimal. Inputs A (LSB), B, C, D (MSB) on D2..D5. Outputs Y0..Y7 on D6..D13 (active LOW).
// Y8 and Y9 are not read here. Wiring: A -> D2, B -> D3, C -> D4, D -> D5, Y0..Y7 -> D6..D13, VCC -> 5V, GND -> GND.

void setup() {
  Serial.begin(9600);
  for (int p = 2; p <= 5; p++) pinMode(p, OUTPUT);
  for (int p = 6; p <= 13; p++) pinMode(p, INPUT);
}

void loop() {
  for (int digit = 0; digit <= 9; digit++) {
    digitalWrite(2, digit & 1);
    digitalWrite(3, (digit >> 1) & 1);
    digitalWrite(4, (digit >> 2) & 1);
    digitalWrite(5, (digit >> 3) & 1);
    delay(5);
    int low = -1;
    for (int k = 0; k < 8; k++) {
      if (digitalRead(6 + k) == LOW) low = k;
    }
    Serial.print("BCD "); Serial.print(digit);
    Serial.print(" -> active-LOW output "); Serial.println(low);
  }
  Serial.println();
  delay(2000);
}
