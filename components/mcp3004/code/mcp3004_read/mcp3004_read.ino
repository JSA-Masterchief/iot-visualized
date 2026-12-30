// MCP3004 on the Uno hardware SPI bus. Reads channel 0 in single-ended mode.
// Command: byte 1 = 0x01 (start bit); byte 2 = 0x80 (SGL/DIFF = 1, D2 D1 D0 = channel 0) ; byte 3 = 0.
// The 10-bit result is in the low 2 bits of byte 2 and all of byte 3.
#include <SPI.h>

const int CS_PIN = 10;

int readChannel(int ch) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x01);
  uint8_t hi = SPI.transfer(0x80 | (ch << 4));
  uint8_t lo = SPI.transfer(0x00);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  return ((hi & 0x03) << 8) | lo;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  Serial.print("CH0 = ");
  Serial.println(readChannel(0));
  delay(500);
}
