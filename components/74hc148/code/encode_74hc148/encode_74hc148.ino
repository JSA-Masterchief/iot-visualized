// 74HC148: pull input 3 LOW (press a button on D2) and read the active-low 3-bit code on D3..D5.
// Wiring: I3 (pin 13) <- D2 (button to GND, with a pull-up on D2 or the internal one),
//         I0, I1, I2, I4, I5, I6, I7 (pins 10, 11, 12, 1, 2, 3, 4) -> 5V (tied HIGH, inactive),
//         EI (pin 5) -> GND (enabled), A0 (9) -> D3, A1 (7) -> D4, A2 (6) -> D5, VCC (16) -> 5V, GND (8) -> GND.
// The code is inverted: input 3 gives A2 A1 A0 = 1 0 0.

const int BTN = 2;
const int A0_PIN = 3, A1_PIN = 4, A2_PIN = 5;

void setup() {
  pinMode(BTN, INPUT_PULLUP);
  pinMode(A0_PIN, INPUT);
  pinMode(A1_PIN, INPUT);
  pinMode(A2_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  // Button pressed = D2 LOW, which drives I3 LOW through the wiring above.
  int a0 = digitalRead(A0_PIN);
  int a1 = digitalRead(A1_PIN);
  int a2 = digitalRead(A2_PIN);
  Serial.print("A2A1A0 (active low) = ");
  Serial.print(a2); Serial.print(a1); Serial.println(a0);
  delay(300);
}
