// Scan the I2C bus and report the OLED address. The SSD1306 is at 0x3C when the DC# jumper is closed
// and at 0x3D when it is open (schematic table). No library is needed for the scan.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin();                     // SDA = D2 (GPIO4), SCL = D1 (GPIO5)
}

void loop() {
  bool any = false;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print("Device at 0x");
      Serial.println(addr, HEX);
      any = true;
    }
  }
  if (!any) {
    Serial.println("No I2C devices found.");
  }
  delay(3000);
}
