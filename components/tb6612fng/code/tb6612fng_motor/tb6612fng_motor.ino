// TB6612FNG on the Uno: drives channel A (one DC motor). STBY is tied to 5V.
// AIN1 high + AIN2 low = clockwise, AIN1 low + AIN2 high = counter-clockwise; PWMA sets the speed.
const int AIN1 = 7;
const int AIN2 = 8;
const int PWMA = 9;   // PWM pin

void setup() {
  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
  pinMode(PWMA, OUTPUT);
}

void loop() {
  digitalWrite(AIN1, HIGH);
  digitalWrite(AIN2, LOW);
  analogWrite(PWMA, 180);
  delay(2000);
  digitalWrite(AIN1, HIGH);   // short brake
  digitalWrite(AIN2, HIGH);
  delay(500);
  digitalWrite(AIN1, LOW);
  digitalWrite(AIN2, HIGH);
  analogWrite(PWMA, 180);
  delay(2000);
  analogWrite(PWMA, 0);
  delay(500);
}
