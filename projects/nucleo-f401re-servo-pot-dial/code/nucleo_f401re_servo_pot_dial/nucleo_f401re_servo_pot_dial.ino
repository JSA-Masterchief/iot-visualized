// Servo dial on the Nucleo-64 F401RE.
// The pot on A0 sets the angle of an SG90 servo on D9.
#include <Servo.h>

const int POT_PIN = A0;
const int SERVO_PIN = D9;

Servo arm;
int lastAngle = -1;

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);      // 0..4095 on the F401RE
  arm.attach(SERVO_PIN);
}

void loop() {
  int raw = analogRead(POT_PIN);
  int angle = map(raw, 0, 4095, 0, 180);
  angle = constrain(angle, 0, 180);

  if (angle != lastAngle) {
    arm.write(angle);
    Serial.print("angle ");
    Serial.println(angle);
    lastAngle = angle;
  }
  delay(20);
}
