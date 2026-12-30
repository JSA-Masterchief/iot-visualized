// MCP4151 8-bit digital pot on the Uno hardware SPI bus.
// Command byte 1 = address (0 = wiper 0) in the high nibble, write command (00) in bits 3..2, data bit 8 in bit 0.
// Value 0..256 needs 9 bits: bit 8 goes in the low bit of the first byte.
#include <SPI.h>

const int CS_PIN = 10;

void setWiper(int v) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer((v >> 8) & 0x01);
  SPI.transfer(v & 0xFF);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  for (int v = 0; v <= 256; v += 32) {
    setWiper(v);
    Serial.print("wiper = ");
    Serial.println(v);
    delay(500);
  }
}
