// Sweep the Grove servo on D5 from 0 to 180 degrees and back. The Servo library ships with the AVR core.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D5 (NC not used).
// Servos draw bursts of current. For real loads, use an external 5 V supply with a shared ground.

#include <Servo.h>

Servo grove;

void setup() {
  grove.attach(5);
}

void loop() {
  for (int angle = 0; angle <= 180; angle += 2) {
    grove.write(angle);
    delay(15);
  }
  for (int angle = 180; angle >= 0; angle -= 2) {
    grove.write(angle);
    delay(15);
  }
}
