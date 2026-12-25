// 74HC4543 BCD to 7-segment decoder. BCD bit 0 on D2, bit 1 on D3, bit 2 on D4, bit 3 on D5.
// LD tied HIGH (inputs pass through), BI tied LOW (not blanked), PH tied LOW (active-high segments).
// Connect a..g through 220 Ohm resistors to a common-cathode 7-segment LED to see the digits.

const int BCD_PIN[4] = {2, 3, 4, 5};   // bit 0 .. bit 3

void setup() {
  for (int i = 0; i < 4; i++) pinMode(BCD_PIN[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (int digit = 0; digit <= 9; digit++) {
    for (int i = 0; i < 4; i++) digitalWrite(BCD_PIN[i], (digit >> i) & 1);
    Serial.print("BCD value ");
    Serial.println(digit);
    delay(1000);
  }
  delay(1000);
}
