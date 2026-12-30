// MCP4231 dual 7-bit digital pot on the Uno hardware SPI bus.
// Command byte 1 = address (0x00 wiper 0, 0x10 wiper 1), write command (00); byte 2 = value 0..128.
#include <SPI.h>

const int CS_PIN = 10;

void setWiper(uint8_t pot, uint8_t value) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(pot << 4);
  SPI.transfer(value);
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
  for (int v = 0; v <= 128; v += 16) {
    setWiper(0, v);
    setWiper(1, 128 - v);
    Serial.print("pot0 = "); Serial.print(v);
    Serial.print("  pot1 = "); Serial.println(128 - v);
    delay(500);
  }
}
