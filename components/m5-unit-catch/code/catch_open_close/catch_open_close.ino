// Unit Catch: a gripper servo on the Grove yellow wire (PWM).
// Library: Servo (built into the Arduino IDE). The docs limit the control to 0 to 45 degrees.
// Wiring: Grove black to GND, red to 5V, yellow (PWM) to D9. The white wire is NC.
#include <Servo.h>

Servo jaws;

void setup() {
  jaws.attach(9);
}

void loop() {
  jaws.write(0);     // jaws one way
  delay(1000);
  jaws.write(45);    // jaws the other way (the docs' limit)
  delay(1000);
}
