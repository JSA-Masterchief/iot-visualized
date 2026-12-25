// MPU-6050 tilt on the Pico's I2C0 bus (SDA GP4, SCL GP5). Roll and pitch come from gravity.
// Wiring: VIN to 3V3, GND to GND, SCL to GP5, SDA to GP4.
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

Adafruit_MPU6050 mpu;

void setup() {
  Serial.begin(115200);
  Wire.setSDA(4);     // I2C0 SDA on GP4
  Wire.setSCL(5);     // I2C0 SCL on GP5
  Wire.begin();

  if (!mpu.begin()) {
    Serial.println("No MPU-6050 found. Check GP4 (SDA), GP5 (SCL), 3V3 and GND.");
    while (true) delay(1000);
  }
  mpu.setAccelerometerRange(MPU6050_RANGE_2_G);
}

void loop() {
  sensors_event_t accel, gyro, temp;
  mpu.getEvent(&accel, &gyro, &temp);

  float ax = accel.acceleration.x;
  float ay = accel.acceleration.y;
  float az = accel.acceleration.z;

  // Angles of the board relative to flat, found from the direction of gravity.
  float roll = atan2(ay, az) * 180.0 / PI;
  float pitch = atan2(-ax, sqrt(ay * ay + az * az)) * 180.0 / PI;

  Serial.print("roll ");
  Serial.print(roll, 1);
  Serial.print("  pitch ");
  Serial.print(pitch, 1);
  Serial.print("  gyro z ");
  Serial.println(gyro.gyro.z, 2);

  delay(100);
}
