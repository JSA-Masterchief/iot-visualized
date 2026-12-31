// Read the nRF24L01+ CONFIG register over SPI (default value 0x08 after reset).
// Wiring: VCC -> 5V, GND -> GND, SCK -> D13, MISO -> D12, MOSI -> D11, CSN -> D10, CE -> D9.

#include <SPI.h>

const int CSN = 10, CE = 9;

void setup() {
  Serial.begin(9600);
  pinMode(CSN, OUTPUT); digitalWrite(CSN, HIGH);
  pinMode(CE, OUTPUT);  digitalWrite(CE, LOW);
  SPI.begin();
  delay(100);
}

void loop() {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CSN, LOW);
  SPI.transfer(0x00);            // R_REGISTER, CONFIG
  byte cfg = SPI.transfer(0xFF);
  digitalWrite(CSN, HIGH);
  SPI.endTransaction();
  Serial.print("CONFIG = 0x"); Serial.println(cfg, HEX);
  delay(1000);
}
