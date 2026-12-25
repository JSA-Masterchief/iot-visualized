// Light-seeking servo: two light sensors on either side of a card; the servo turns toward the brighter side.
// Wiring: left sensor VCC -> 5V, GND -> GND_T, SIG -> A0
//         right sensor VCC -> 5V, GND -> GND_B1, SIG -> A1
//         servo SIG -> D9, VCC -> 5V, GND -> GND_B2
// Libraries: "Servo"
// The sketch assumes a higher reading means more light. Check that with a torch first.

#include <Servo.h>

const int LEFT_PIN = A0;
const int RIGHT_PIN = A1;
const int SERVO_PIN = 9;
const int DEAD = 25;      // ignore small differences so the servo does not jitter
const int STEP = 1;       // degrees per move

Servo pan;
int angle = 90;

void setup() {
  pan.attach(SERVO_PIN);
  pan.write(angle);
  Serial.begin(9600);
}

void loop() {
  int left = analogRead(LEFT_PIN);
  int right = analogRead(RIGHT_PIN);
  if (left > right + DEAD) angle -= STEP;        // turn toward the left sensor
  else if (right > left + DEAD) angle += STEP;   // turn toward the right sensor
  angle = constrain(angle, 0, 180);
  pan.write(angle);
  Serial.print(left);
  Serial.print(' ');
  Serial.print(right);
  Serial.print(" angle ");
  Serial.println(angle);
  delay(30);
}
