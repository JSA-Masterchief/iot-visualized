// One output-shaft turn of a 28BYJ-48 through a ULN2003 board.
// Wiring: ULN2003 IN1..IN4 -> D8..D11, motor plug into the board, board + -> 5 V, - -> GND

#include <Stepper.h>

const int STEPS_PER_REV = 2048;        // full steps, nominal
Stepper motor(STEPS_PER_REV, 8, 10, 9, 11);   // IN1, IN3, IN2, IN4 order for this motor

void setup() {
  motor.setSpeed(10);                  // RPM
}

void loop() {
  motor.step(STEPS_PER_REV);
  delay(1000);
  motor.step(-STEPS_PER_REV);
  delay(1000);
}
