// Compass needle: a LIS3MDL reads the heading, and the stepper turns the needle by the same angle.
// Wiring: LIS3MDL VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (address 0x1C)
//         ULN2003A IN1-IN4 -> D8-D11, E -> GND_1, COM -> 5V; motor RED -> 5V, BLUE/PINK/YELLOW/ORANGE -> OUT1-OUT4
// Libraries: "Adafruit LIS3MDL", "Adafruit Unified Sensor", "Stepper" (ships with the IDE)

#include <Wire.h>
#include <Adafruit_LIS3MDL.h>
#include <Adafruit_Sensor.h>
#include <Stepper.h>

Adafruit_LIS3MDL mag;
Stepper motor(2048, 8, 10, 9, 11);    // IN1, IN3, IN2, IN4 order
const long STEPS_PER_REV = 2048;

float startHeading = -1000.0;         // set on the first reading
long needleStep = 0;                  // where the needle is now, from its start

float readHeading() {
  sensors_event_t event;
  mag.getEvent(&event);
  float h = atan2(event.magnetic.y, event.magnetic.x) * 180.0 / PI;
  if (h < 0) h += 360.0;
  return h;
}

void setup() {
  Serial.begin(9600);
  motor.setSpeed(12);
  Wire.begin();
  if (!mag.begin_I2C()) {
    Serial.println("LIS3MDL not found: check wiring");
    while (true) {}
  }
  mag.setDataRate(LIS3MDL_DATARATE_20_HZ);
  delay(200);
  startHeading = readHeading();
}

void loop() {
  float h = readHeading();
  float rel = h - startHeading;         // how far the board has turned
  if (rel > 180.0) rel -= 360.0;        // wrap to -180 .. 180
  if (rel < -180.0) rel += 360.0;

  long target = (long)(rel / 360.0 * STEPS_PER_REV);
  motor.step((int)(target - needleStep));
  needleStep = target;

  Serial.print("heading ");
  Serial.print(h, 0);
  Serial.print(", turned ");
  Serial.println(rel, 0);
  delay(300);
}
