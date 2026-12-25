// @TITLE@
// One DC motor on channel 1 (1Y, 2Y): forward, pause, reverse, pause, with PWM speed on the enable.
// Wiring: EN12 -> D9 (PWM), 1A -> D7, 2A -> D8, VCC1 -> 5V, VCC2 -> motor supply (external, 4.5 to 36 V),
// GND pins -> GND, EN34 tied high and 3A, 4A tied low (channels 3 and 4 unused).
// The L293 has NO clamp diodes: put a flyback diode across the motor.

const int EN12 = 9;
const int IN1 = 7;
const int IN2 = 8;

void setup() {
  pinMode(EN12, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
}

void drive(bool forward, int speed) {
  digitalWrite(IN1, forward ? HIGH : LOW);
  digitalWrite(IN2, forward ? LOW : HIGH);
  analogWrite(EN12, speed);
}

void stopMotor() {
  analogWrite(EN12, 0);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
}

void loop() {
  drive(true, 180);
  delay(2000);
  stopMotor();
  delay(500);
  drive(false, 180);
  delay(2000);
  stopMotor();
  delay(500);
}
