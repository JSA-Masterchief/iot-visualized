// MCP3201 on the Uno hardware SPI bus. The chip has no data-in pin: pulling CS low starts a conversion
// and the next 16 clocks return: two don't-care clocks, a null bit, then the 12 result bits MSB first.
#include <SPI.h>

const int CS_PIN = 10;

int readAdc() {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  uint8_t hi = SPI.transfer(0x00);
  uint8_t lo = SPI.transfer(0x00);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  return ((hi & 0x1F) << 7) | (lo >> 1);   // 12-bit result, 0..4095
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  Serial.print("raw = ");
  Serial.println(readAdc());
  delay(500);
}
