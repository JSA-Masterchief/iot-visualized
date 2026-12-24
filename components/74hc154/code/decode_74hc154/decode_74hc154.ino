// 74HC154: step the address 0..15 on A0..A3 and show whether output Y0 is the selected (LOW) one.
// Wiring: A0 (23) <- D2, A1 (22) <- D3, A2 (21) <- D4, A3 (20) <- D5, E1 (18) and E2 (19) -> GND,
//         Y0 (1) -> D6 (read), VCC (24) -> 5V, GND (12) -> GND.

const int A_PINS[4] = {2, 3, 4, 5};
const int Y0_PIN = 6;

void setup() {
  for (int i = 0; i < 4; i++) pinMode(A_PINS[i], OUTPUT);
  pinMode(Y0_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int addr = 0; addr < 16; addr++) {
    for (int i = 0; i < 4; i++) digitalWrite(A_PINS[i], (addr >> i) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(addr);
    Serial.print(": Y0 is ");
    Serial.println(digitalRead(Y0_PIN) ? "HIGH (not selected)" : "LOW (selected)");
    delay(300);
  }
  delay(1000);
}
