// Hat 8Servos v1.1 on I2C address 0x36. Register map from the docs:
//   0x00 to 0x07 = CH1 to CH8 angle, 0 to 180
//   0x30         = MOS servo power control, 0 = off, 1 = on
// Board: any ESP32 with the esp32:esp32:esp32 core. Wiring: HAT 3V3, GND, SDA = GPIO 21, SCL = GPIO 22.
// The servos are not connected in this sketch: attach one to channel 1 before you run it.
#include <Wire.h>

const byte ADDR = 0x36;

void writeReg(byte reg, byte value) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.write(value);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  delay(500);
  writeReg(0x30, 1);
  Serial.println("Servo power on. Sweeping CH1 between 0 and 180 degrees.");
}

void loop() {
  writeReg(0x00, 0);
  delay(1000);
  writeReg(0x00, 90);
  delay(1000);
  writeReg(0x00, 180);
  delay(1000);
}
