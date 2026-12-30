// DRV8833 on the Uno: drives bridge A (one DC motor). nSLEEP is tied to 5V so the chip is awake.
// AIN1 PWM + AIN2 low = forward at a speed, AIN1 low + AIN2 PWM = reverse.
const int AIN1 = 5;   // PWM pin
const int AIN2 = 6;   // PWM pin

void setup() {
  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
}

void loop() {
  analogWrite(AIN2, 0);
  analogWrite(AIN1, 150);   // forward
  delay(2000);
  analogWrite(AIN1, 0);     // coast
  delay(500);
  analogWrite(AIN1, 0);
  analogWrite(AIN2, 150);   // reverse
  delay(2000);
  analogWrite(AIN2, 0);
  delay(500);
}
