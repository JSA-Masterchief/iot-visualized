// Spin motor A forward and back on a TB6612FNG using only the logic pins.
// Wiring: VM -> 5V, VCC -> 5V, GND -> GND, AI1 -> D7, AI2 -> D8, PWMA -> D9, STBY (ST) tied to 5V.
// VM -> 5V is for a small motor only. Real motors need their own supply on VM (see the gotchas).
// The sketch uses AI1 and AI2 as the product page describes (two inputs choose clockwise, counter-
// clockwise, short-brake and stop). Confirm the exact truth table in the datasheet before you wire a motor.

const int AI1 = 7;
const int AI2 = 8;
const int PWMA = 9;

void setup() {
  pinMode(AI1, OUTPUT);
  pinMode(AI2, OUTPUT);
  pinMode(PWMA, OUTPUT);
}

void spin(bool forward, int speed) {
  digitalWrite(AI1, forward ? HIGH : LOW);
  digitalWrite(AI2, forward ? LOW : HIGH);
  analogWrite(PWMA, speed);
}

void stopMotor() {
  digitalWrite(AI1, LOW);
  digitalWrite(AI2, LOW);
  analogWrite(PWMA, 0);
}

void loop() {
  spin(true, 128);
  delay(2000);
  stopMotor();
  delay(1000);
  spin(false, 128);
  delay(2000);
  stopMotor();
  delay(1000);
}
