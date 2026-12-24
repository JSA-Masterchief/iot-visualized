// Sweep an SG90 back and forth.
// Wiring: orange -> D9, red -> 5 V (a separate supply is safer), brown -> GND (shared)

#include <Servo.h>

Servo arm;

void setup() {
  arm.attach(9);              // 1.5 ms is the middle
}

void loop() {
  for (int a = 0; a <= 180; a += 2)  { arm.write(a); delay(15); }
  for (int a = 180; a >= 0; a -= 2)  { arm.write(a); delay(15); }
}
