// Continuous rotation servo: 90 = stop, below = one way, above = the other.
// Wiring: signal -> D9, V+ -> 5 V (a separate supply is safer), ground -> GND.

#include <Servo.h>

Servo s;

void setup() {
  s.attach(9);
}

void loop() {
  s.write(0);    // full speed one way
  delay(2000);
  s.write(90);   // stop
  delay(1000);
  s.write(180);  // full speed the other way
  delay(2000);
  s.write(90);
  delay(1000);
}
