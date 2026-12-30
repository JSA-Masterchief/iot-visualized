// MAX7219: show the digits 1 to 8 on an 8-digit 7-segment display (BCD decode mode).
// Each command is 16 bits: an address byte then a data byte, latched by LOAD going high (datasheet Table 1 and 2).
// Registers: 0x09 decode mode, 0x0A intensity, 0x0B scan limit, 0x0C shutdown, 0x0F display test, 0x01..0x08 digits.
// Wiring: DIN -> D11, CLK -> D13, LOAD -> D10, V+ -> 5V, both GND pins -> GND, ISET -> V+ through 9.53 kOhm.

#include <SPI.h>

const int LOAD_PIN = 10;

void send(byte reg, byte val) {
  digitalWrite(LOAD_PIN, LOW);
  SPI.transfer(reg);
  SPI.transfer(val);
  digitalWrite(LOAD_PIN, HIGH);
}

void setup() {
  pinMode(LOAD_PIN, OUTPUT);
  digitalWrite(LOAD_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  send(0x0F, 0x00);   // display test off
  send(0x0B, 0x07);   // scan all 8 digits
  send(0x09, 0xFF);   // BCD decode on every digit
  send(0x0A, 0x08);   // medium brightness
  send(0x0C, 0x01);   // leave shutdown
  for (byte d = 1; d <= 8; d++) send(d, d);
}

void loop() {}
