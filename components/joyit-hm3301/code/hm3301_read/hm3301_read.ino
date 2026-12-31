// Read PM1.0, PM2.5 and PM10 from the SEN-HM3301 over I2C (address 0x40).
// Library: "Grove - Laser PM2.5 Sensor HM3301" (Seeed Studio), as Joy-IT's manual suggests.
#include <Seeed_HM330X.h>

HM330X sensor;
uint8_t buf[30];

void setup() {
  Serial.begin(9600);
  if (sensor.init()) {
    Serial.println("HM3301 init failed");
    while (true) {
    }
  }
}

void loop() {
  if (sensor.read_sensor_value(buf, 29) == 0) {
    // bytes 4-5 PM1.0, 6-7 PM2.5, 8-9 PM10 (atmospheric environment values)
    Serial.print("PM1.0 ");
    Serial.print((buf[10] << 8) | buf[11]);
    Serial.print("  PM2.5 ");
    Serial.print((buf[12] << 8) | buf[13]);
    Serial.print("  PM10 ");
    Serial.println((buf[14] << 8) | buf[15]);
  }
  delay(2000);
}
