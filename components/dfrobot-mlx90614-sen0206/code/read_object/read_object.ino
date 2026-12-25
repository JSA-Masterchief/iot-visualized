// Read the object temperature (RAM 0x07, TOBJ1) of the MLX90614 at its factory address 0x5A.
// Each count is 0.02 K (datasheet). Subtract 273.15 to get Celsius. Bit 15 set means an error flag.
#include <Wire.h>

const byte MLX_ADDR = 0x5A;
const byte TOBJ1 = 0x07;

float readObjectC() {
  Wire.beginTransmission(MLX_ADDR);
  Wire.write(TOBJ1);
  if (Wire.endTransmission(false) != 0) {
    return -999.0;
  }
  Wire.requestFrom(MLX_ADDR, (byte)3);
  if (Wire.available() < 3) {
    return -999.0;
  }
  byte lo = Wire.read();
  byte hi = Wire.read();
  Wire.read();
  unsigned int raw = ((unsigned int)hi << 8) | lo;
  if (raw & 0x8000) {
    return -998.0;
  }
  return raw * 0.02 - 273.15;
}

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  float c = readObjectC();
  Serial.print("object C: ");
  Serial.println(c, 2);
  delay(500);
}
