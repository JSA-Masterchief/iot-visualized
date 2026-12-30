// MCP3002 on the Uno hardware SPI bus. Reads channel 0 in single-ended mode.
// Control byte 0xD0 = start bit 1, SGL/DIFF 1 (single-ended), ODD/SIGN 0 (CH0), MSBF 1 (MSB first).
// The 10-bit result follows a null bit: it is bits 2..0 of the first reply byte, then bits 7..1 of the second.
#include <SPI.h>

const int CS_PIN = 10;

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

int readCH0() {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  uint8_t b1 = SPI.transfer(0xD0);  // start, SGL, ODD=0 (CH0), MSBF
  uint8_t b2 = SPI.transfer(0x00);  // clocks out the rest of the result
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  return ((b1 & 0x07) << 7) | (b2 >> 1);   // 10-bit result, 0..1023
}

void loop() {
  int raw = readCH0();
  Serial.print("CH0 = ");
  Serial.println(raw);
  delay(500);
}
