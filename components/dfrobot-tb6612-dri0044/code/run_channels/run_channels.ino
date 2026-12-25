// Drive both channels of the DRI0044 in turn at half speed, then stop.
// The wiki gives DIR (direction) and PWM (speed) pins for each channel but no direction table,
// so which way a motor turns for DIR HIGH depends on how the motor is wired.
// No motor supply (VM) or motor is wired in the example, so this only checks the logic side.
const int DIR1 = 7;
const int PWM1 = 9;
const int DIR2 = 8;
const int PWM2 = 10;

void runChannel(int dirPin, int pwmPin, int speed) {
  digitalWrite(dirPin, HIGH);
  analogWrite(pwmPin, speed);
  delay(2000);
  analogWrite(pwmPin, 0);
}

void setup() {
  pinMode(DIR1, OUTPUT);
  pinMode(PWM1, OUTPUT);
  pinMode(DIR2, OUTPUT);
  pinMode(PWM2, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println("channel 1");
  runChannel(DIR1, PWM1, 128);
  delay(1000);
  Serial.println("channel 2");
  runChannel(DIR2, PWM2, 128);
  delay(5000);
}
