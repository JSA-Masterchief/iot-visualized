// MCP23S17 over SPI: write IODIRA (register 0x00) and read it back.
// Opcode: 0100 A2 A1 A0 R/W. With the address pins at GND, a write is 0x40 and a read is 0x41.
// Wiring: SCK -> D13, SI -> D11, SO -> D12, CS -> D10, RESET -> 5V, A0-A2 -> GND, VDD -> 5V, VSS -> GND.

#include <SPI.h>

const int CS_PIN = 10;

void writeReg(byte reg, byte val) {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x40);     // write, device address 0
  SPI.transfer(reg);
  SPI.transfer(val);
  digitalWrite(CS_PIN, HIGH);
}

byte readReg(byte reg) {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x41);     // read, device address 0
  SPI.transfer(reg);
  byte v = SPI.transfer(0);
  digitalWrite(CS_PIN, HIGH);
  return v;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  writeReg(0x00, 0x0F);                 // IODIRA: GPA0-GPA3 outputs, GPA4-GPA7 inputs
  Serial.print("IODIRA = 0x");
  Serial.println(readReg(0x00), HEX);   // expect f
  SPI.endTransaction();
}

void loop() {}
