// Bend a finger, move a servo. The flex sensor's resistance rises as it bends, so A0 reads higher.
// Wiring: flex L1 -> 5V, L2 -> A0, and L2 -> GND_1 through 10 kOhm
//         servo VCC -> 5V, GND -> GND_2, SIG -> D9
// Library: Servo
// FLAT and BENT are example readings: set them from your own sensor (see the steps).

#include <Servo.h>

const int FLEX = A0;
const int FLAT = 300;
const int BENT = 700;
Servo arm;

void setup() {
  arm.attach(9);
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(FLEX);
  int angle = constrain(map(raw, FLAT, BENT, 0, 180), 0, 180);
  arm.write(angle);
  Serial.print(raw);
  Serial.print(" -> ");
  Serial.println(angle);
  delay(20);
}
