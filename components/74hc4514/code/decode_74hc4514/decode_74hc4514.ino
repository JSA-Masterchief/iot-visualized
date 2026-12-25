// 74HC4514: step the address 0..15 and print which of outputs Y0..Y3 is HIGH.
// Y4..Y15 are not wired here. Expected: only the output whose number equals the address goes HIGH.
// Wiring: LE (1) -> 5V (transparent), A0 (2) <- D2, A1 (3) <- D3, A2 (21) <- D4, A3 (22) <- D5,
//         E (23) -> GND (enabled), Y0 (11) -> D6, Y1 (9) -> D7, Y2 (10) -> D8, Y3 (8) -> D9,
//         VCC (24) -> 5V, GND (12) -> GND.

const int ADDR_PIN[4] = {2, 3, 4, 5};   // A0 .. A3
const int OUT_PIN[4] = {6, 7, 8, 9};    // Y0 .. Y3

void setup() {
  for (int i = 0; i < 4; i++) pinMode(ADDR_PIN[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(OUT_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int addr = 0; addr < 16; addr++) {
    for (int b = 0; b < 4; b++) {
      digitalWrite(ADDR_PIN[b], (addr >> b) & 1 ? HIGH : LOW);
    }
    delay(5);
    Serial.print("address ");
    Serial.print(addr);
    Serial.print(": Y0..Y3 = ");
    for (int o = 0; o < 4; o++) {
      Serial.print(digitalRead(OUT_PIN[o]));
    }
    Serial.println();
    delay(500);
  }
  delay(2000);
}
