// MCP41010 digital pot: sweep the wiper from 0 to 255 over SPI and read the wiper voltage on A0.
// Wiring: CS -> D10, SCK -> D13, SI -> D11, VSS -> GND, VDD -> 5V,
// PA0 -> 5V, PB0 -> GND, PW0 -> A0.
#include <SPI.h>

const int CS_PIN = 10;
const byte CMD_WRITE_POT0 = 0x11;   // command bits C1 C0 = 01 (write), P0 = 1 (potentiometer 0)

void writeWiper(byte value) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(CMD_WRITE_POT0);
  SPI.transfer(value);
  digitalWrite(CS_PIN, HIGH);       // the write takes effect when CS goes HIGH
  SPI.endTransaction();
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  for (int v = 0; v < 256; v += 8) {
    writeWiper(v);
    delay(20);
    Serial.print("wiper "); Serial.print(v);
    Serial.print("  A0 "); Serial.println(analogRead(A0));
  }
  delay(1000);
}
