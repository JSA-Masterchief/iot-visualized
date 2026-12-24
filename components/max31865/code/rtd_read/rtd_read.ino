// Read an RTD (PT100) temperature from a MAX31865 over SPI, using the Adafruit library.
// Wiring: VIN -> 5V, GND -> GND, CLK -> D13, SDI -> D11, SDO -> D12, CS -> D10.
// The board is wired for 4-wire RTD use by default (the guide), so the code uses 4-wire.
#include <Adafruit_MAX31865.h>

#define RREF      430.0   // reference resistor on the board, ohms
#define RNOMINAL  100.0   // PT100 nominal resistance at 0 C

// CS, MOSI (SDI), MISO (SDO), SCK (CLK)
Adafruit_MAX31865 thermo(10, 11, 12, 13);

void setup() {
  Serial.begin(115200);
  thermo.begin(MAX31865_4WIRE);
}

void loop() {
  Serial.print("RTD C: ");
  Serial.println(thermo.temperature(RNOMINAL, RREF));
  delay(1000);
}
