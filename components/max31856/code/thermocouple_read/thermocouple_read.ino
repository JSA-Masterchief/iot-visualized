// Read the thermocouple temperature from a MAX31856 over SPI, using the Adafruit library.
// Wiring: VIN -> 5V, GND -> GND, SCK -> D13, SDI -> D11, SDO -> D12, CS -> D10.
// Thermocouple type K is set in setup(); change it to match your thermocouple.
#include <Adafruit_MAX31856.h>

// CS, MOSI (SDI), MISO (SDO), SCK
Adafruit_MAX31856 thermo(10, 11, 12, 13);

void setup() {
  Serial.begin(115200);
  if (!thermo.begin()) {
    Serial.println("MAX31856 not found: check wiring");
    while (1) delay(10);
  }
  thermo.setThermocoupleType(MAX31856_TCTYPE_K);
}

void loop() {
  Serial.print("thermocouple C: ");
  Serial.println(thermo.readThermocoupleTemperature());
  delay(1000);
}
