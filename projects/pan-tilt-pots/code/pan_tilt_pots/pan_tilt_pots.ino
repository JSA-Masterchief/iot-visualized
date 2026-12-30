// Pan and tilt with two knobs: pan servo on D9, tilt servo on D10, knobs on A0 and A1.
// Wiring: pan pot CCW -> GND_1, wiper -> A0, CW -> 5V; tilt pot CCW -> GND_1, wiper -> A1, CW -> 5V
//         pan servo SIG -> D9, VCC -> 5V, GND -> GND_2
//         tilt servo SIG -> D10, VCC -> 5V, GND -> GND_3
// Library: Servo

#include <Servo.h>

Servo pan;
Servo tilt;

void setup() {
  pan.attach(9);
  tilt.attach(10);
}

void loop() {
  pan.write(map(analogRead(A0), 0, 1023, 0, 180));
  tilt.write(map(analogRead(A1), 0, 1023, 0, 180));
  delay(15);
}
