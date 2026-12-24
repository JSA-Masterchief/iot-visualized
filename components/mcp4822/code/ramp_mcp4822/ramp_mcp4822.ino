// MCP4822: ramp DAC A from 0 to full scale and read the output on A0.
// Wiring: CS -> D10, SCK -> D13, SDI -> D11, LDAC -> GND (immediate update), VDD -> 5V, VSS -> GND, VOUTA -> A0.
// Gain is 1x, so the output runs 0 V to 2.048 V and A0 reads about 0 to 418 counts.
#include <SPI.h>

const int CS_PIN = 10;

void writeDac(bool channelB, unsigned int code) {
  // Bit 15: channel (0 = A, 1 = B). Bit 14: don't care. Bit 13: GA (1 = 1x gain).
  // Bit 12: SHDN (1 = output active). Bits 11-0: the 12-bit code.
  unsigned int word = (channelB ? 0x8000 : 0x0000) | 0x3000 | (code & 0x0FFF);
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer16(word);
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  for (unsigned int code = 0; code <= 4095; code += 128) {
    writeDac(false, code);
    delay(20);
    Serial.print("code "); Serial.print(code);
    Serial.print("  A0 "); Serial.println(analogRead(A0));
  }
  delay(1000);
}
