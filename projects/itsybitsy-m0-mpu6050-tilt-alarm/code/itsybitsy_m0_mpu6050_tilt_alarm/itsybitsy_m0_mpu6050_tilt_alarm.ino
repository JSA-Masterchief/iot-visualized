// Tilt alarm on the Adafruit ItsyBitsy M0 with an MPU-6050.
// The angle from the accelerometer is compared with 45 degrees. Past it,
// the LED on D9 lights and the passive buzzer on D10 beeps.
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

const int LED_PIN = 9;
const int BUZZER_PIN = 10;
const float LIMIT_DEG = 45.0;

Adafruit_MPU6050 mpu;
unsigned long lastBeep = 0;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);

  if (!mpu.begin()) {
    Serial.println("MPU-6050 not found");
    while (true) {}
  }
  mpu.setAccelerometerRange(MPU6050_RANGE_4_G);
}

void loop() {
  sensors_event_t accel, gyro, temp;
  mpu.getEvent(&accel, &gyro, &temp);

  float ax = accel.acceleration.x;
  float ay = accel.acceleration.y;
  float az = accel.acceleration.z;

  // angle between the board's Z axis and straight up, in degrees
  float g = sqrt(ax * ax + ay * ay + az * az);
  float tilt = acos(constrain(az / g, -1.0, 1.0)) * 180.0 / PI;

  Serial.print("tilt deg ");
  Serial.println(tilt, 1);

  if (tilt > LIMIT_DEG) {
    digitalWrite(LED_PIN, HIGH);
    if (millis() - lastBeep >= 500) {
      lastBeep = millis();
      tone(BUZZER_PIN, 2400, 200);
    }
  } else {
    digitalWrite(LED_PIN, LOW);
  }

  delay(100);
}
