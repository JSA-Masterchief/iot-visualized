// SparkFun ADXL362: read the device ID over SPI, no library.
// Wiring: V+ -> 3V3, GND -> GND. The ADXL362 is a 3.3 V part and an Uno's SPI pins are 5 V: on an Uno put a level shifter on
// !CS (D10), MOSI (D11) and SCK (D13) and take MISO (D12) from the board directly. A 3.3 V board needs no shifter.
// Reading register 0x00 (DEVID_AD) must give 0xAD (datasheet register map).

#include <SPI.h>

const int CS = 10;

void setup() {
  Serial.begin(9600);
  pinMode(CS, OUTPUT);
  digitalWrite(CS, HIGH);
  SPI.begin();
}

void loop() {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS, LOW);
  SPI.transfer(0x0B);             // read register command
  SPI.transfer(0x00);             // register address: DEVID_AD
  byte id = SPI.transfer(0x00);
  digitalWrite(CS, HIGH);
  SPI.endTransaction();
  Serial.print("DEVID_AD = 0x");
  Serial.println(id, HEX);
  delay(1000);
}
