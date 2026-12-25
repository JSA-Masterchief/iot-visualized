// 74HC151: the data inputs are tied to a fixed pattern (D1, D2, D5, D7 HIGH; D0, D3, D4, D6 LOW).
// The sketch walks the select lines 0..7 and reads Y. Expected: 0 1 1 0 0 1 0 1.
// Wiring: A (11) <- D2, B (10) <- D3, C (9) <- D4, Y (5) -> D5, G (7) -> GND (enabled), VCC (16) -> 5V, GND (8) -> GND.

const int SEL_PIN[3] = {2, 3, 4};   // A (bit 0), B (bit 1), C (bit 2)
const int Y_PIN = 5;

void setup() {
  for (int i = 0; i < 3; i++) pinMode(SEL_PIN[i], OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int sel = 0; sel < 8; sel++) {
    for (int b = 0; b < 3; b++) {
      digitalWrite(SEL_PIN[b], (sel >> b) & 1 ? HIGH : LOW);
    }
    delay(5);
    Serial.print("select ");
    Serial.print(sel);
    Serial.print(" -> Y = ");
    Serial.println(digitalRead(Y_PIN));
    delay(800);
  }
  delay(2000);
}
