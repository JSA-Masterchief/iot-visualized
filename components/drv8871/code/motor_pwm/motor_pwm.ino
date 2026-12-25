// Run a brushed DC motor forward and back with PWM on the DRV8871 inputs. Library-free.
// Wiring: IN1 -> D9, IN2 -> D10, GND -> GND. The motor supply goes to VM and the motor to OUT (not the Uno).
// The guide: the motor power must be 6.5 to 45 V; do not connect an external supply to the Arduino.

const int IN1 = 9;
const int IN2 = 10;

void forward(int speed) {
  digitalWrite(IN2, LOW);
  analogWrite(IN1, speed);
}

void reverse(int speed) {
  digitalWrite(IN1, LOW);
  analogWrite(IN2, speed);
}

void coast() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
}

void setup() {
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  coast();
}

void loop() {
  for (int s = 0; s <= 255; s += 5) { forward(s); delay(30); }
  coast();
  delay(500);
  for (int s = 0; s <= 255; s += 5) { reverse(s); delay(30); }
  coast();
  delay(500);
}
