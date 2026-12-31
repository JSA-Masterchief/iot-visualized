// RFM96W LoRa module (433/470 MHz): read the version register (0x42) over SPI. This module is 3.3 V only, so use a 3.3 V board (ESP32 here).
// Wiring (ESP32 default SPI): SCK GPIO18, MISO GPIO19, MOSI GPIO23, NSS GPIO5, 3.3V to 3V3, GND to GND, antenna on ANT.
#include <SPI.h>

const int NSS_PIN = 5;

uint8_t readReg(uint8_t addr) {
  digitalWrite(NSS_PIN, LOW);
  SPI.transfer(addr & 0x7F);      // bit 7 = 0 means read
  uint8_t v = SPI.transfer(0x00);
  digitalWrite(NSS_PIN, HIGH);
  return v;
}

void setup() {
  Serial.begin(115200);
  pinMode(NSS_PIN, OUTPUT);
  digitalWrite(NSS_PIN, HIGH);
  SPI.begin(18, 19, 23, NSS_PIN);
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
}

void loop() {
  Serial.print("RegVersion = 0x");
  Serial.println(readReg(0x42), HEX);
  delay(1000);
}
