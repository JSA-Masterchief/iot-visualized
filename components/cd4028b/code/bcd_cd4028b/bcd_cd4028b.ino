// CD4028B: put the BCD codes 0 to 9 on A to D and report which output (0 to 3 shown) is HIGH.
// Wiring: A (10) <- D2, B (13) <- D3, C (12) <- D4, D (11) <- D5,
//         output 0 (3) -> D6, output 1 (14) -> D7, output 2 (2) -> D8, output 3 (15) -> D9,
//         VDD (16) -> 5V, VSS (8) -> GND.
// Outputs 4 to 9 are wired on the chip but not read here.

const int IN_PIN[4] = {2, 3, 4, 5};   // A (weight 1), B (2), C (4), D (8)
const int OUT_PIN[4] = {6, 7, 8, 9};  // outputs 0, 1, 2, 3

void setup() {
  for (int i = 0; i < 4; i++) pinMode(IN_PIN[i], OUTPUT);
  for (int i = 0; i < 4; i++) pinMode(OUT_PIN[i], INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int code = 0; code <= 9; code++) {
    for (int b = 0; b < 4; b++) {
      digitalWrite(IN_PIN[b], (code >> b) & 1 ? HIGH : LOW);
    }
    delay(5);
    Serial.print("BCD ");
    Serial.print(code);
    Serial.print(" -> outputs 0-3 read: ");
    for (int o = 0; o < 4; o++) {
      Serial.print(digitalRead(OUT_PIN[o]));
    }
    Serial.println();
    delay(1000);
  }
  delay(2000);
}
