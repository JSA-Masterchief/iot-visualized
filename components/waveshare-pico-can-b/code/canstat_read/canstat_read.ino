// Reset the MCP2515 CAN controller on the Pico-CAN-B over SPI, then read its CANSTAT register and print it.
// Wiring (wiki pinout chart): GP4 = MISO, GP5 = CS, GP6 = SCK, GP7 = MOSI. INT1 is on GP21.
// Instructions from the MCP2515 datasheet, table 12-1: RESET is 0xC0 and READ is 0x03.
// CANSTAT is register address 0x0E (MCP2515 register map). Its top three bits (OPMOD) show the operating mode;
// after RESET the chip is in configuration mode (table 12-1). No library is used.

#include <SPI.h>

const int PIN_CS = 5;

uint8_t readRegister(uint8_t addr) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(0x03);
  SPI.transfer(addr);
  uint8_t value = SPI.transfer(0x00);
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
  return value;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  SPI.setRX(4);
  SPI.setSCK(6);
  SPI.setTX(7);
  SPI.begin();
  delay(100);

  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(0xC0);            // RESET instruction
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
  delay(10);

  Serial.print("CANSTAT after reset = 0x");
  Serial.println(readRegister(0x0E), HEX);
}

void loop() {
  delay(1000);
}
