// 74LS138 3-to-8 decoder: step the select inputs A, B, C through 0..7 and show which output goes low.
// G1 is driven high from D5; G2A and G2B are tied low. Outputs Y0..Y7 are read on D6..D13.
// Wiring: A -> D2, B -> D3, C -> D4, G1 -> D5, Y0 -> D6, Y1 -> D7, ..., Y7 -> D13, VCC -> 5V, GND -> GND.

void setup() {
  Serial.begin(9600);
  for (int p = 2; p <= 5; p++) pinMode(p, OUTPUT);
  for (int p = 6; p <= 13; p++) pinMode(p, INPUT);
  digitalWrite(5, HIGH);
}

void loop() {
  for (int n = 0; n < 8; n++) {
    digitalWrite(2, n & 1);
    digitalWrite(3, (n >> 1) & 1);
    digitalWrite(4, (n >> 2) & 1);
    delay(5);
    Serial.print("select "); Serial.print(n);
    Serial.print(" -> Y7..Y0 = ");
    for (int p = 13; p >= 6; p--) Serial.print(digitalRead(p));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
