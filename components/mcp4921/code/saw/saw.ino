// MCP4921 over SPI: output a slow sawtooth from 0 V to VREF.
// Wiring: CS -> D10, SCK -> D13, SDI -> D11, LDAC -> GND, VDD and VREF -> 5V, VSS -> GND

#include <SPI.h>

void writeDac(uint16_t v) {
  uint16_t word = 0x3000 | (v & 0x0FFF);      // channel A, unbuffered, 1x gain, active
  digitalWrite(10, LOW);
  SPI.transfer16(word);
  digitalWrite(10, HIGH);
}

void setup() {
  pinMode(10, OUTPUT);
  digitalWrite(10, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(8000000, MSBFIRST, SPI_MODE0));
}

void loop() {
  for (uint16_t v = 0; v < 4096; v += 16) writeDac(v);
}
