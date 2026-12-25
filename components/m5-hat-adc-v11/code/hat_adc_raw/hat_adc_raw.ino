// Hat ADC v1.1: reads 3 raw bytes from the ADS1110 at I2C address 0x48 and prints them in hex.
// The docs give the address but not the data format, so this sketch does not turn the bytes into volts.
// Board: any ESP32 with the esp32:esp32:esp32 core (3.3 V logic). Wiring: HAT 3V3, GND, SDA = GPIO 21, SCL = GPIO 22.
#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  delay(500);
  Serial.println("Reading the ADS1110 at 0x48");
}

void loop() {
  Wire.requestFrom(0x48, 3);
  Serial.print("raw:");
  while (Wire.available()) {
    byte b = Wire.read();
    Serial.print(b < 16 ? " 0" : " ");
    Serial.print(b, HEX);
  }
  Serial.println();
  delay(1000);
}
