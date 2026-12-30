// W25Q128JV over SPI: read the JEDEC ID (opcode 0x9F). The datasheet's Device ID table gives device ID 17h.
// Expect manufacturer EF (Winbond) and device ID 4018h. This part is 3.3 V only.
// Wiring (3.3 V board): /CS -> pin 10, DI -> MOSI, DO -> MISO, CLK -> SCK, /WP and /HOLD -> 3.3 V, VCC -> 3.3 V, GND -> GND.

#include <SPI.h>

const int CS_PIN = 10;

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  SPI.transfer(0x9F);                 // JEDEC ID
  byte mfr = SPI.transfer(0);         // manufacturer, EF = Winbond
  byte memType = SPI.transfer(0);     // 0x40 for the JV family
  byte capacity = SPI.transfer(0);    // density code
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();
  Serial.print("ID: ");
  Serial.print(mfr, HEX); Serial.print(" ");
  Serial.print(memType, HEX); Serial.print(" ");
  Serial.println(capacity, HEX);
}

void loop() {}
