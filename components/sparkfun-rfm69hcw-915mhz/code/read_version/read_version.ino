// SparkFun RFM69HCW breakout: read the chip's version register over SPI, no library.
// Wiring: 3.3V -> 3V3, G (GND) -> GND. The RFM69HCW is a 3.3 V part and an Uno's SPI pins are 5 V: on an Uno put a level shifter on
// NSS (D10), MOSI (D11) and SCK (D13), and take MISO (D12) from the board directly. A 3.3 V board needs no shifter.
// RegVersion is register 0x10 and reads 0x24 (datasheet register table). Bit 7 of the address byte set means write.

#include <SPI.h>

const int NSS = 10;

void setup() {
  Serial.begin(9600);
  pinMode(NSS, OUTPUT);
  digitalWrite(NSS, HIGH);
  SPI.begin();
}

void loop() {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(NSS, LOW);
  SPI.transfer(0x10);             // read RegVersion
  byte v = SPI.transfer(0x00);
  digitalWrite(NSS, HIGH);
  SPI.endTransaction();
  Serial.print("RegVersion = 0x");
  Serial.println(v, HEX);
  delay(1000);
}
