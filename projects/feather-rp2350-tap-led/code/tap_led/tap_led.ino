// Tap detector on an Adafruit Feather RP2350. LIS3DH on the board's SDA and SCL pins
// (I2C address 0x19 when SDO is high, as on the breakout). LED on D5 lights for half
// a second after a tap.
#include <Wire.h>
#include <Adafruit_LIS3DH.h>
#include <Adafruit_Sensor.h>

const int LED_PIN = D5;
const float TAP_THRESHOLD = 25.0;    // m/s2 jump on any axis that counts as a tap
const unsigned long LIGHT_MS = 500;

Adafruit_LIS3DH lis = Adafruit_LIS3DH();
unsigned long litUntil = 0;
float lastMag = 9.8;

void setup() {
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  Serial.begin(115200);
  Wire.begin();
  if (!lis.begin(0x19)) {
    Serial.println("No LIS3DH found. Check SCL, SDA, 3V and GND.");
    while (true) delay(1000);
  }
  lis.setRange(LIS3DH_RANGE_8_G);
}

void loop() {
  sensors_event_t event;
  lis.getEvent(&event);
  float x = event.acceleration.x, y = event.acceleration.y, z = event.acceleration.z;
  float mag = sqrt(x * x + y * y + z * z);
  float jump = fabs(mag - lastMag);
  lastMag = mag;

  if (jump > TAP_THRESHOLD) {
    litUntil = millis() + LIGHT_MS;
    Serial.print("TAP  force ");
    Serial.println(jump, 1);
  }
  digitalWrite(LED_PIN, millis() < litUntil ? HIGH : LOW);
  delay(10);
}
