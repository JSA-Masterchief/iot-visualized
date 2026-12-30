// 23LC1024 over SPI: read the Mode Register with the RDMR instruction (0x05, datasheet instruction set).
// Wiring: CS -> D10, SI (MOSI) -> D11, SO (MISO) -> D12, SCK -> D13, HOLD -> 5V, VCC -> 5V, VSS -> GND

#include <SPI.h>

const int CS_PIN = 10;

byte readModeRegister() {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x05);            // RDMR
  byte mode = SPI.transfer(0);   // the mode register comes back on the next clock
  digitalWrite(CS_PIN, HIGH);
  return mode;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  Serial.print("mode register: 0x");
  Serial.println(readModeRegister(), HEX);
  SPI.endTransaction();
}

void loop() {}
