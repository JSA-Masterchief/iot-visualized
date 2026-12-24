// Read a K-type thermocouple through the MAX31855K over SPI, using only SPI.h.
// Wiring: VCC -> 3V3, GND -> GND, SCK -> D13, SO -> D12, CS -> D10
// One read clocks out 32 bits, most significant bit first. Bits 31..18 hold the hot-junction
// temperature as a 14-bit signed number, 0.25 C per count (MAX31855 datasheet). Bit 16 flags a
// thermocouple fault (open or shorted wires). Check these bit positions against the datasheet
// before trusting the numbers.
#include <SPI.h>

const int CS_PIN = 10;

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  SPI.begin();
}

void loop() {
  uint32_t raw = 0;
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS_PIN, LOW);
  delayMicroseconds(1);
  for (int i = 0; i < 4; i++) {
    raw = (raw << 8) | SPI.transfer(0x00);
  }
  digitalWrite(CS_PIN, HIGH);
  SPI.endTransaction();

  if (raw & (1UL << 16)) {
    Serial.println("thermocouple fault: check the wires");
  } else {
    int16_t t14 = (int16_t)(raw >> 18);      // 14-bit field
    if (t14 & 0x2000) t14 -= 0x4000;          // sign-extend
    Serial.print("hot junction: ");
    Serial.print(t14 * 0.25);
    Serial.println(" C");
  }
  delay(1000);
}
