// Tilt lamp: the angle between the accelerometer's gravity vector and the board's up axis
// decides whether the LED on GPIO26 is lit.
// Wiring: MPU-6050 VIN to 3V3, GND to GND, SCL to GPIO22, SDA to GPIO21.
//         LED anode to GPIO26 through 220 Ohm, cathode to GND.
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

const int LAMP_PIN = 26;
const float TILT_DEGREES = 30.0;

Adafruit_MPU6050 mpu;

void setup() {
  Serial.begin(115200);
  pinMode(LAMP_PIN, OUTPUT);
  digitalWrite(LAMP_PIN, LOW);

  Wire.begin(21, 22);
  if (!mpu.begin(0x68, &Wire)) {
    Serial.println("No MPU-6050 at 0x68. Check SDA 21, SCL 22, 3V3 and GND.");
    while (true) delay(1000);
  }
  mpu.setAccelerometerRange(MPU6050_RANGE_8_G);
}

void loop() {
  sensors_event_t accel, gyro, temp;
  mpu.getEvent(&accel, &gyro, &temp);

  float ax = accel.acceleration.x;
  float ay = accel.acceleration.y;
  float az = accel.acceleration.z;
  float magnitude = sqrt(ax * ax + ay * ay + az * az);

  // Angle between the measured gravity vector and the board's Z axis (flat = 0 degrees).
  float tilt = acos(constrain(fabs(az) / magnitude, 0.0, 1.0)) * 180.0 / PI;

  bool tilted = tilt > TILT_DEGREES;
  digitalWrite(LAMP_PIN, tilted ? HIGH : LOW);

  Serial.print("Tilt: ");
  Serial.print(tilt, 1);
  Serial.println(tilted ? " deg  LAMP ON" : " deg");
  delay(100);
}
