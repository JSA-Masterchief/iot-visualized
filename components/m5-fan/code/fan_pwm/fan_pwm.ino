// Ramp the fan with PWM
// Ramps the fan up and down with PWM on D9, then stops it.
// Wiring: DIN (yellow) -> D9, plus 5V and GND. The docs say the unit takes a GPIO level for start/stop or PWM for speed.
const int DIN_PIN = 9;

void setup() {
  pinMode(DIN_PIN, OUTPUT);
}

void loop() {
  for (int v = 0; v <= 255; v += 5) { analogWrite(DIN_PIN, v); delay(40); }
  for (int v = 255; v >= 0; v -= 5) { analogWrite(DIN_PIN, v); delay(40); }
  digitalWrite(DIN_PIN, LOW);
  delay(2000);
}
