// Drive the Gravity peristaltic pump on D9 with a servo-style pulse (the wiki gives 500 to 2500 us, 20 ms period).
// The wiki gives no direction for each pulse width; 1500 us is the stop point in the wiki's control table.
#include <Servo.h>

Servo pump;

void setup() {
  pump.attach(9);
  pump.writeMicroseconds(1500);
}

void loop() {
}
