// ADS1220 on the Uno hardware SPI bus (SPI mode 1). Sends RESET (0x06), then reads configuration register 0
// with RREG (0x20) and prints it. The reset value of register 0 is 0x00.
#include <SPI.h>

const int CS_PIN = 10;

uint8_t readReg0() {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE1));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x20);              // RREG, start register 0, read 1 register
  uint8_t v = SPI.transfer(0x00);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  return v;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE1));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x06);              // RESET
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  delay(5);
}

void loop() {
  Serial.print("config register 0 = 0x");
  Serial.println(readReg0(), HEX);
  delay(1000);
}
