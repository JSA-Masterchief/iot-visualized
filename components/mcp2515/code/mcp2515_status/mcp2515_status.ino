// MCP2515 over SPI: reset the chip and read the CANSTAT register.
// Instructions (datasheet table 12-1): RESET = 0xC0, READ = 0x03 followed by the register address.
// After a reset the chip is in Configuration mode, so CANSTAT (address 0x0E) reads back 0x80.
// Wiring: CS -> D10, SI -> D11, SO -> D12, SCK -> D13, INT -> D2, RESET -> 5V, VDD -> 5V, VSS -> GND,
// and a crystal (8 or 16 MHz) with two load capacitors on OSC1/OSC2. TXCAN/RXCAN go to a CAN transceiver (TJA1050, MCP2551).

#include <SPI.h>

const int CS_PIN = 10;

byte readRegister(byte addr) {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x03);              // READ
  SPI.transfer(addr);
  byte v = SPI.transfer(0);
  digitalWrite(CS_PIN, HIGH);
  return v;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0xC0);              // RESET
  digitalWrite(CS_PIN, HIGH);
  delay(10);
  Serial.print("CANSTAT = 0x");
  Serial.println(readRegister(0x0E), HEX);   // expect 0x80
}

void loop() {}
