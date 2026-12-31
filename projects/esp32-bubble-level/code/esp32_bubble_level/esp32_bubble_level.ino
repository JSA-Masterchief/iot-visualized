// Electronic bubble level on an ESP32 DevKitM-1.
// ADXL345 on the I2C bus (SDA GPIO21, SCL GPIO22), address 0x53.
// LEDs: north GPIO25, east GPIO26, south GPIO27, west GPIO14.

#include <Wire.h>
#include <Adafruit_ADXL345_U.h>

const int NORTH = 25, EAST = 26, SOUTH = 27, WEST = 14;
const float LEVEL_BAND = 0.6;     // m/s2: inside this band the board counts as level

Adafruit_ADXL345_Unified accel(12345);

void setAll(bool n, bool e, bool s, bool w) {
  digitalWrite(NORTH, n);
  digitalWrite(EAST, e);
  digitalWrite(SOUTH, s);
  digitalWrite(WEST, w);
}

void setup() {
  Serial.begin(115200);
  pinMode(NORTH, OUTPUT);
  pinMode(EAST, OUTPUT);
  pinMode(SOUTH, OUTPUT);
  pinMode(WEST, OUTPUT);
  setAll(0, 0, 0, 0);

  Wire.begin(21, 22);
  if (!accel.begin()) {
    Serial.println("ADXL345 not found. Check SDA, SCL and 3V3.");
    while (true) delay(1000);
  }
}

void loop() {
  sensors_event_t event;
  accel.getEvent(&event);
  float x = event.acceleration.x;   // m/s2 along the board's x axis
  float y = event.acceleration.y;   // m/s2 along the board's y axis

  // The LED on the low side lights, the way a bubble rolls downhill.
  bool n = y < -LEVEL_BAND;         // tilted with north low
  bool s = y > LEVEL_BAND;          // tilted with south low
  bool e = x < -LEVEL_BAND;         // tilted with east low
  bool w = x > LEVEL_BAND;          // tilted with west low
  bool level = !(n || s || e || w);
  if (level) {
    setAll(1, 1, 1, 1);             // all on when it is level
  } else {
    setAll(n, e, s, w);
  }

  Serial.printf("x=%.2f y=%.2f level=%d\n", x, y, level);
  delay(150);
}
