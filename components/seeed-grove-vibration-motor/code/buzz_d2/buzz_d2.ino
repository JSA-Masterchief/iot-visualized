// Buzz the Grove vibration motor on D2: 1 s on, 1 s off. The wiki: the motor is ON while the input is HIGH.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int MOTOR_PIN = 2;

void setup() {
  pinMode(MOTOR_PIN, OUTPUT);
  digitalWrite(MOTOR_PIN, LOW);
}

void loop() {
  digitalWrite(MOTOR_PIN, HIGH);
  delay(1000);
  digitalWrite(MOTOR_PIN, LOW);
  delay(1000);
}
