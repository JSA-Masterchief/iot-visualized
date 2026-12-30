// Stepper robot with sonar scanning. Two 28BYJ-48 steppers drive the wheels; a servo sweeps an HC-SR04.
// Wiring: left driver (ULN2003A) IN1-IN4 -> A0-A3, E -> GND_1, COM -> 5V; left motor RED -> 5V, BLUE/PINK/YELLOW/ORANGE -> OUT1-OUT4
//         right driver IN1-IN4 -> D8-D11, E -> GND_1, COM -> 5V; right motor wired the same way
//         HC-SR04 VCC -> 5V, GND -> GND_1, TRIG -> D6, ECHO -> D7
//         servo: red -> 5V, brown -> GND_1, orange SIG -> D5
//         power: a 9 V supply on the barrel jack (not wired on the diagram)
// Libraries: "Servo" (the steppers are driven by hand, no library)

#include <Servo.h>

const int LEFT_PINS[4] = {A0, A1, A2, A3};
const int RIGHT_PINS[4] = {8, 9, 10, 11};
const int SERVO_PIN = 5;
const int TRIG_PIN = 6;
const int ECHO_PIN = 7;
const float STOP_CM = 25.0;

// Eight-step half-step table for a 28BYJ-48 on a ULN2003A.
const int HALF[8][4] = {{1,0,0,0},{1,1,0,0},{0,1,0,0},{0,1,1,0},{0,0,1,0},{0,0,1,1},{0,0,0,1},{1,0,0,1}};
int leftPhase = 0;
int rightPhase = 0;
Servo neck;

void stepMotor(const int* pins, int& phase, int dir) {
  phase = (phase + dir + 8) % 8;
  for (int i = 0; i < 4; i++) {
    digitalWrite(pins[i], HALF[phase][i]);
  }
}

// Each wheel turns one half-step. The motors face opposite ways, so forward is (+1, -1).
void drive(int leftDir, int rightDir) {
  stepMotor(LEFT_PINS, leftPhase, leftDir);
  stepMotor(RIGHT_PINS, rightPhase, rightDir);
  delay(3);
}

void stopMotors() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(LEFT_PINS[i], LOW);
    digitalWrite(RIGHT_PINS[i], LOW);
  }
}

float distanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long us = pulseIn(ECHO_PIN, HIGH, 25000);   // 25 ms: about 4 m
  if (us == 0) return 400.0;                  // no echo: treat as far away
  return us / 58.0;
}

float lookAt(int angle) {
  neck.write(angle);
  delay(350);                                 // give the servo time to reach the angle
  return distanceCm();
}

void turn(int leftDir, int rightDir, int steps) {
  for (int i = 0; i < steps; i++) drive(leftDir, rightDir);
  stopMotors();
}

void avoid() {
  stopMotors();
  for (int i = 0; i < 120; i++) drive(-1, +1); // back up (reverse of forward)
  stopMotors();

  float left = lookAt(150);
  float right = lookAt(30);
  neck.write(90);
  delay(300);
  Serial.print("left ");
  Serial.print(left, 0);
  Serial.print(" right ");
  Serial.println(right, 0);

  if (left > right) {
    turn(-1, -1, 160);                        // turn left: the open side
  } else {
    turn(+1, +1, 160);                        // turn right
  }
}

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  for (int i = 0; i < 4; i++) {
    pinMode(LEFT_PINS[i], OUTPUT);
    pinMode(RIGHT_PINS[i], OUTPUT);
  }
  neck.attach(SERVO_PIN);
  neck.write(90);
  delay(500);
}

void loop() {
  for (int i = 0; i < 40; i++) {
    drive(+1, -1);                            // forward
  }
  float front = distanceCm();
  Serial.print("front ");
  Serial.println(front, 0);
  if (front < STOP_CM) {
    stopMotors();
    avoid();
  }
}
