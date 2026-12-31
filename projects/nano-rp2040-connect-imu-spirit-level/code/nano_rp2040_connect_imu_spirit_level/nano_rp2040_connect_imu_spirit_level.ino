// Spirit level on the Arduino Nano RP2040 Connect.
// The on-board LSM6DSOX reads the tilt on the X axis. The LED on D3 is
// level, D2 is tilted one way and D4 the other. The zero button (D5) stores
// the current tilt as the level reference.
#include <Arduino_LSM6DSOX.h>

const int LEFT_LED = 2;
const int CENTRE_LED = 3;
const int RIGHT_LED = 4;
const int ZERO_BUTTON = 5;
const float LEVEL_BAND = 0.03;     // g, inside this band the centre LED lights

float zeroX = 0;
bool lastButton = HIGH;

void showSide(int side) {
  digitalWrite(LEFT_LED, side < 0 ? HIGH : LOW);
  digitalWrite(CENTRE_LED, side == 0 ? HIGH : LOW);
  digitalWrite(RIGHT_LED, side > 0 ? HIGH : LOW);
}

void setup() {
  Serial.begin(115200);
  pinMode(LEFT_LED, OUTPUT);
  pinMode(CENTRE_LED, OUTPUT);
  pinMode(RIGHT_LED, OUTPUT);
  pinMode(ZERO_BUTTON, INPUT_PULLUP);

  if (!IMU.begin()) {
    Serial.println("IMU not found");
    while (true) {}
  }
  zeroX = 0;
}

void loop() {
  bool button = digitalRead(ZERO_BUTTON);
  if (button == LOW && lastButton == HIGH && IMU.accelerationAvailable()) {
    float x, y, z;
    IMU.readAcceleration(x, y, z);
    zeroX = x;
    Serial.print("zeroed at x ");
    Serial.println(zeroX, 3);
    delay(30);
  }
  lastButton = button;

  if (!IMU.accelerationAvailable()) return;

  float x, y, z;
  IMU.readAcceleration(x, y, z);
  float tilt = x - zeroX;

  int side = 0;
  if (tilt > LEVEL_BAND) side = 1;
  if (tilt < -LEVEL_BAND) side = -1;
  showSide(side);

  Serial.print("tilt ");
  Serial.println(tilt, 3);
  delay(100);
}
