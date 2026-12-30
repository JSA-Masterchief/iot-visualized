// Radar sweep: a stepper turns an HC-SR04 from 0 to 180 degrees and back, printing angle,distance at each step.
// Wiring: HC-SR04 VCC -> 5V, GND -> GND_1, TRIG -> D6, ECHO -> D7
//         ULN2003A IN1-IN4 -> D8-D11, E -> GND_1, COM -> 5V; motor RED -> 5V, BLUE/PINK/YELLOW/ORANGE -> OUT1-OUT4
// Libraries: "Stepper" (ships with the IDE)

#include <Stepper.h>

const int TRIG_PIN = 6;
const int ECHO_PIN = 7;
Stepper motor(2048, 8, 10, 9, 11);      // IN1, IN3, IN2, IN4 order

const int STEP_CHUNK = 32;              // motor steps per move
const int CHUNKS = 32;                  // 32 x 32 = 1024 steps = 180 degrees
int chunk = 0;                          // 0 at one end, CHUNKS at the other
int direction = 1;

long distanceMm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long echoUs = pulseIn(ECHO_PIN, HIGH, 30000);   // 30 ms timeout: about 5 m
  return echoUs * 343L / 2000L;                    // microseconds to mm
}

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  motor.setSpeed(10);
}

void loop() {
  int angle = map(chunk, 0, CHUNKS, 0, 180);
  Serial.print(angle);
  Serial.print(",");
  Serial.println(distanceMm());        // 0 means no echo

  motor.step(direction * STEP_CHUNK);
  chunk += direction;
  if (chunk >= CHUNKS || chunk <= 0) {
    direction = -direction;            // reverse at each end of the sweep
  }
  delay(50);
}
