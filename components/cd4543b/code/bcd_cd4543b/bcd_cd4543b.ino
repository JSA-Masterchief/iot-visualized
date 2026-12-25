// CD4543B: set the BCD inputs to 0..9 once a second. Wire a common-cathode seven-segment display
// to a..g through 220 Ohm resistors (not shown in the wiring list).
// Wiring: LD (1) -> 5V, PH (6) -> GND, BL (7) -> GND, A (5) <- D2, B (3) <- D3,
//         C (2) <- D4, D (4) <- D5, VDD (16) -> 5V, VSS (8) -> GND.

const int BCD_PIN[4] = {2, 3, 4, 5};   // A (weight 1), B (2), C (4), D (8)

void setup() {
  for (int i = 0; i < 4; i++) pinMode(BCD_PIN[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (int digit = 0; digit <= 9; digit++) {
    for (int b = 0; b < 4; b++) {
      digitalWrite(BCD_PIN[b], (digit >> b) & 1 ? HIGH : LOW);
    }
    Serial.print("showing digit ");
    Serial.println(digit);
    delay(1000);
  }
}
