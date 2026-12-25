// CD4511B: set the BCD inputs to 0..9 once a second. Each segment output drives an LED of a
// common-cathode display through a series resistor (not in the wiring list).
// Wiring: A (7) <- D2, B (1) <- D3, C (2) <- D4, D (6) <- D5, LT (3) -> 5V, BL (4) -> 5V,
//         LE (5) -> GND, VDD (16) -> 5V, VSS (8) -> GND.

const int BCD_PIN[4] = {2, 3, 4, 5};   // A (1), B (2), C (4), D (8)

void setup() {
  for (int i = 0; i < 4; i++) pinMode(BCD_PIN[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (int digit = 0; digit <= 9; digit++) {
    for (int b = 0; b < 4; b++) {
      digitalWrite(BCD_PIN[b], (digit >> b) & 1 ? HIGH : LOW);
    }
    Serial.print("showing ");
    Serial.println(digit);
    delay(1000);
  }
}
