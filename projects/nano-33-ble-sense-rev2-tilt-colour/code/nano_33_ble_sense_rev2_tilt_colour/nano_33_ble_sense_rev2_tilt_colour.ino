// Tilt colour lamp on the Arduino Nano 33 BLE Sense Rev2.
// The on-board BMI270 accelerometer sets the colour of an RGB LED:
// flat is green, left or right is red or blue, forward or back is yellow or cyan.
#include <Arduino_BMI270_BMM150.h>

const int RED_PIN = 3;
const int GREEN_PIN = 5;
const int BLUE_PIN = 6;
const float FLAT_ZONE = 0.08;   // g, inside this box the board counts as flat

void setColour(int r, int g, int b) {
  analogWrite(RED_PIN, r);
  analogWrite(GREEN_PIN, g);
  analogWrite(BLUE_PIN, b);
}

void setup() {
  Serial.begin(115200);
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);

  if (!IMU.begin()) {
    Serial.println("IMU not found");
    setColour(255, 0, 0);
    while (true) {}
  }
  setColour(0, 60, 0);
}

void loop() {
  if (!IMU.accelerationAvailable()) return;

  float x, y, z;
  IMU.readAcceleration(x, y, z);

  Serial.print("x ");
  Serial.print(x, 2);
  Serial.print("  y ");
  Serial.println(y, 2);

  float ax = abs(x);
  float ay = abs(y);
  float mag = max(ax, ay);
  if (mag < FLAT_ZONE) {
    setColour(0, 60, 0);
    return;
  }

  int level = constrain((int)(mag * 510), 0, 255);
  if (ax >= ay) {
    if (x > 0) setColour(level, 0, 0);          // tilted one way: red
    else       setColour(0, 0, level);          // tilted the other: blue
  } else {
    if (y > 0) setColour(level, level / 2, 0);  // forward: yellow
    else       setColour(0, level, level);      // back: cyan
  }
  delay(50);
}
