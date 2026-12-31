// Read the thermocouple through the MAX31856 over SPI, without a library: ask for the linearized temperature registers.
// Wiring: VIN -> 5V, GND -> GND, SCK -> D13, SDO -> D12, SDI -> D11, CS -> D10. The default thermocouple type is K.

#include <SPI.h>

const int PIN_CS = 10;

void writeReg(byte reg, byte val) {
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(reg | 0x80);
  SPI.transfer(val);
  digitalWrite(PIN_CS, HIGH);
}

void readRegs(byte reg, byte *buf, byte n) {
  digitalWrite(PIN_CS, LOW);
  SPI.transfer(reg);
  for (byte i = 0; i < n; i++) buf[i] = SPI.transfer(0);
  digitalWrite(PIN_CS, HIGH);
}

void setup() {
  Serial.begin(9600);
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  SPI.begin();
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE1));
  writeReg(0x00, 0x80);          // CR0: automatic conversion on
}

void loop() {
  byte b[3];
  readRegs(0x0C, b, 3);          // LTCBH, LTCBM, LTCBL: linearized thermocouple temperature
  long raw = ((long)b[0] << 16) | ((long)b[1] << 8) | b[2];
  if (raw & 0x800000) raw |= 0xFF000000;      // sign extend 24 bits
  float t = (raw >> 5) * 0.0078125;           // 19 bits at 0.0078125 degrees C
  Serial.print("thermocouple: ");
  Serial.print(t);
  Serial.println(" C");
  delay(1000);
}
