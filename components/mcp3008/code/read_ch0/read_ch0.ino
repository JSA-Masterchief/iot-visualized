// MCP3008 over SPI: read channel 0.
// Wiring: CLK -> D13, DOUT -> D12, DIN -> D11, CS -> D10, VDD and VREF -> 5V, AGND and DGND -> GND

#include <SPI.h>

const int CS = 10;

int readMCP3008(byte ch) {
  digitalWrite(CS, LOW);
  SPI.transfer(0x01);                               // start bit
  byte hi = SPI.transfer((0x08 | ch) << 4);         // single-ended, channel
  byte lo = SPI.transfer(0x00);
  digitalWrite(CS, HIGH);
  return ((hi & 0x03) << 8) | lo;
}

void setup() {
  pinMode(CS, OUTPUT);
  digitalWrite(CS, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  Serial.begin(9600);
}

void loop() {
  Serial.println(readMCP3008(0));
  delay(200);
}
