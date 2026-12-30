// 23K256 over SPI: read the STATUS register
// Read the STATUS register over SPI (instruction 0x05, RDSR, datasheet instruction set).
// The 23K256 is 2.7 V to 3.6 V: run this sketch on a 3.3 V SPI board.
// Wiring: CS -> D10, SI -> D11, SO -> D12, SCK -> D13, HOLD -> 3.3 V, VCC -> 3.3 V, VSS -> GND. Do not wire to a 5 V Uno.

#include <SPI.h>

const int CS_PIN = 10;

byte readStatus() {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x05);            // RDSR
  byte s = SPI.transfer(0);      // the status byte comes back on the next clock
  digitalWrite(CS_PIN, HIGH);
  return s;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  Serial.print("status register: 0x");
  Serial.println(readStatus(), HEX);
  SPI.endTransaction();
}

void loop() {}
