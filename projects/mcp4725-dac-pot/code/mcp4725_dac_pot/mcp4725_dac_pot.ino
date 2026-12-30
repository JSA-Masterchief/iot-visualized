// Real voltage from a DAC: a pot sets a 12-bit value; the MCP4725 turns it into a steady voltage on OUT.
// Wiring: MCP4725 VCC -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL (address 0x60)
//         pot CCW -> GND_1, CW -> 5V, WIPER -> A0
//         LED anode -> DAC OUT through 220 Ohm, cathode -> GND_1
// Libraries: none (the sketch writes the DAC over I2C with Wire)

#include <Wire.h>

const uint8_t DAC_ADDRESS = 0x60;

// Write a 12-bit value (0 to 4095) to the DAC's input register.
void writeDac(uint16_t value) {
  Wire.beginTransmission(DAC_ADDRESS);
  Wire.write(0x40);                       // command: write the DAC register, no EEPROM
  Wire.write(value >> 4);                 // upper 8 bits
  Wire.write((value & 0x0F) << 4);        // lower 4 bits, left-aligned
  Wire.endTransmission();
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  int knob = analogRead(A0);              // 0 to 1023
  uint16_t value = knob * 4;              // scale to 0 to 4092
  writeDac(value);

  float volts = value * 5.0 / 4095.0;     // the ideal output at 5 V supply
  Serial.print("DAC set to ");
  Serial.print(volts, 2);
  Serial.println(" V");
  delay(100);
}
