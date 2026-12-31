// Ramp a brushed DC motor forward, stop, ramp it back. Two control lines: DIR sets the direction, PWM sets the speed.
// Wiring: GND -> GND, PH -> D8, EN -> D9. Also PMODE -> GND and SLEEP -> 5V. The motor runs from its own supply on the VIN pin, never from the Uno.

const int DIR_PIN = 8;
const int PWM_PIN = 9;

void ramp(bool forward) {
  digitalWrite(DIR_PIN, forward ? HIGH : LOW);
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(PWM_PIN, s);
    delay(40);
  }
  analogWrite(PWM_PIN, 0);
  delay(1000);
}

void setup() {
  pinMode(DIR_PIN, OUTPUT);
  pinMode(PWM_PIN, OUTPUT);
  analogWrite(PWM_PIN, 0);
}

void loop() {
  ramp(true);
  ramp(false);
}
