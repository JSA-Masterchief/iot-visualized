// Start SPI and read one register from the RFM69 / RFM9x radio, then print the raw value.
// Wiring: VIN -> 5V, GND -> GND, SCK -> D13, MISO -> D12, MOSI -> D11, CS -> D10.
// RST is not used here; the radio starts with its power-on defaults.
// Version registers, from the radio datasheets: RFM69HCW RegVersion is 0x10 and reads 0x24;
// RFM9x (SX1276) RegVersion is 0x42 and reads 0x12. Reading both tells you which radio is fitted.
#include <SPI.h>

const int CS_PIN = 10;

byte readRegister(byte addr) {
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(addr & 0x7F);      // top bit 0 = read
  byte value = SPI.transfer(0x00);
  digitalWrite(CS_PIN, HIGH);
  return value;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
}

void loop() {
  byte v69 = readRegister(0x10);   // RFM69 RegVersion
  byte v9x = readRegister(0x42);   // RFM9x / SX1276 RegVersion
  if (v69 == 0x24)      Serial.println("RFM69 found (RegVersion 0x10 = 0x24)");
  else if (v9x == 0x12) Serial.println("RFM9x LoRa found (RegVersion 0x42 = 0x12)");
  else {
    Serial.print("No radio answered: 0x10 = 0x"); Serial.print(v69, HEX);
    Serial.print(", 0x42 = 0x"); Serial.println(v9x, HEX);
  }
  delay(1000);
}
