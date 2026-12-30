// Read the Grove thumb joystick on A0 and A1 and print both raw readings.
// The wiki does not say which lead is X and which is Y, so check the output while moving the stick.
// Wiring: VCC -> 5V, GND -> GND, A1 (white lead) -> A1, A0 (yellow lead) -> A0.

const int PIN_A = A0;
const int PIN_B = A1;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int a = analogRead(PIN_A);
  int b = analogRead(PIN_B);
  Serial.print("A0 ");
  Serial.print(a);
  Serial.print("  A1 ");
  Serial.println(b);
  delay(100);
}
