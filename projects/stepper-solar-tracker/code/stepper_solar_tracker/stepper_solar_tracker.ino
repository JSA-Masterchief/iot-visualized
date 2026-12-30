// Two-light tracker: two LDR dividers on A0 and A1 steer a stepper toward the brighter side.
// Wiring: each LDR: L1 -> 5V, L2 -> A0 (left) or A1 (right), and 10 kOhm from that L2 lead to GND_1
//         ULN2003A IN1-IN4 -> D8-D11, E -> GND_1, COM -> 5V; motor RED -> 5V, BLUE/PINK/YELLOW/ORANGE -> OUT1-OUT4
// Libraries: "Stepper" (ships with the IDE)

#include <Stepper.h>

Stepper motor(2048, 8, 10, 9, 11);      // IN1, IN3, IN2, IN4 order
const int LEFT_PIN = A0;
const int RIGHT_PIN = A1;
const int DEAD_BAND = 25;               // readings this close count as balanced
const int CHUNK = 8;                    // motor steps per move
const long LIMIT = 1024;                // 180 degrees either way from the start
long position = 0;

void setup() {
  Serial.begin(9600);
  motor.setSpeed(12);
}

void loop() {
  int left = analogRead(LEFT_PIN);      // a brighter LDR reads higher
  int right = analogRead(RIGHT_PIN);
  int diff = left - right;

  if (abs(diff) > DEAD_BAND) {
    int dir = diff > 0 ? 1 : -1;        // step toward the brighter side
    if (position + dir * CHUNK <= LIMIT && position + dir * CHUNK >= -LIMIT) {
      motor.step(dir * CHUNK);
      position += dir * CHUNK;
    }
  }

  Serial.print("left ");
  Serial.print(left);
  Serial.print(" right ");
  Serial.print(right);
  Serial.print(" position ");
  Serial.println(position);
  delay(20);
}
