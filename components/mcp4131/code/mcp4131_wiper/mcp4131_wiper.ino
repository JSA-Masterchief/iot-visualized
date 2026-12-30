// MCP4131 7-bit digital pot on the Uno hardware SPI bus.
// Command: byte 1 = address (0x00 = wiper 0) in the high nibble and the write command (00) in bits 3..2, byte 2 = value 0..128.
#include <SPI.h>

const int CS_PIN = 10;

void setWiper(uint8_t value) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x00);        // address 0, write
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
    setWiper(v);
    Serial.print("wiper = ");
    Serial.println(v);
    delay(500);
  }
}
