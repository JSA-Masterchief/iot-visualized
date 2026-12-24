// Sweep an MG996R. Power it from its own 5-6 V supply rated for 2.5 A or more.
// Wiring: orange -> D9, red -> external 5-6 V, brown -> GND (shared with the Arduino)

#include <Servo.h>

Servo s;

void setup() {
  s.attach(9);
}

void loop() {
  for (int a = 0; a <= 180; a += 1) { s.write(a); delay(10); }
  for (int a = 180; a >= 0; a -= 1) { s.write(a); delay(10); }
}
