// MCP3208: read channel 0 over SPI and print the 12-bit value (0 to 4095) and the voltage.
// Wiring: CS -> D10, DIN -> D11 (MOSI), DOUT -> D12 (MISO), CLK -> D13,
// VDD and VREF -> 5V, DGND and AGND -> GND.
// To see values move, put a 10 kOhm potentiometer between 5V and GND, wiper on CH0.
#include <SPI.h>

const int CS_PIN = 10;

int readChannel(int ch) {
  byte b0 = 0x06 | ((ch >> 2) & 0x01);   // start bit, single-ended mode, channel bit D2
  byte b1 = (ch & 0x03) << 6;             // channel bits D1 D0
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(b0);
  byte r1 = SPI.transfer(b1);             // holds the null bit and the top four result bits
  byte r2 = SPI.transfer(0x00);           // the low eight result bits
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  return ((r1 & 0x0F) << 8) | r2;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  int raw = readChannel(0);
  Serial.print("CH0 raw="); Serial.print(raw);
  Serial.print("  volts="); Serial.println(raw * 5.0 / 4095.0, 3);
  delay(250);
}
