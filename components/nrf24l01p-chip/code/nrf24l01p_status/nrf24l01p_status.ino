// nRF24L01+: read the chip's status over SPI. 3.3 V part: use a 3.3 V board (ESP32 here). A bare chip also needs its crystal
// and matching network, so this sketch is for a module or breakout that uses it.
// Wiring (ESP32 default SPI): SCK GPIO18, MISO GPIO19, MOSI GPIO23, CSN GPIO5.
#include <SPI.h>

const int CS_PIN = 5;

void setup() {
  Serial.begin(115200);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin(18, 19, 23, CS_PIN);
}

uint8_t xfer(uint8_t cmd) {
  digitalWrite(CS_PIN, LOW);
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  uint8_t status = SPI.transfer(cmd);
  SPI.endTransaction();
  digitalWrite(CS_PIN, HIGH);
  return status;
}

void loop() {
  Serial.print("nRF24L01+ STATUS register byte: 0x");
  Serial.println(xfer(0xFF), HEX);
  delay(1000);
}
