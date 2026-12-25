// Servo follows a potentiometer: turn the knob and the SG90 arm turns with it.
// Wiring: servo orange -> D9, red -> 5V, brown -> GND_1
//         pot CCW -> GND_1, WIPER -> A0, CW -> 5V
// Library: Servo

#include <Servo.h>

const int SERVO_PIN = 9;
const int POT_PIN = A0;

Servo arm;

void setup() {
  arm.attach(SERVO_PIN);
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(POT_PIN);             // 0 to 1023
  int angle = map(raw, 0, 1023, 0, 180);     // 0 to 180 degrees
  arm.write(angle);

  Serial.print("pot ");
  Serial.print(raw);
  Serial.print("  angle ");
  Serial.println(angle);
  delay(20);
}
