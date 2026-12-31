// SparkFun MPR121 capacitive touch: read which electrodes are touched, no library.
// Wiring: 3.3V -> 3V3, GND -> GND, SDA -> A4, SCL -> A5, IRQ -> D2 (optional).
// The chip needs its thresholds and run mode set before it reports touches (datasheet registers 0x41 to 0x5A and 0x5E).

#include <Wire.h>

const byte ADDR = 0x5A;

void writeReg(byte reg, byte val) {
  Wire.beginTransmission(ADDR);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  writeReg(0x80, 0x63);           // soft reset
  delay(10);
  writeReg(0x5E, 0x00);           // stop mode while configuring
  for (byte i = 0; i < 12; i++) {
    writeReg(0x41 + 2 * i, 12);   // touch threshold
    writeReg(0x42 + 2 * i, 6);    // release threshold
  }
  writeReg(0x5E, 0x8F);           // run mode, all 12 electrodes
}

void loop() {
  Wire.beginTransmission(ADDR);
  Wire.write(0x00);               // touch status registers
  Wire.endTransmission(false);
  Wire.requestFrom(ADDR, (byte)2);
  unsigned int touched = Wire.read();
  touched |= (unsigned int)Wire.read() << 8;
  Serial.println(touched & 0x0FFF, BIN);
  delay(200);
}
