// CO2 traffic lights: an SCD41 reads CO2 every 5 seconds.
// Green below 800 ppm, amber 800 to 1200 ppm, red above 1200 ppm (rules of thumb, not medical limits).
// Wiring: SCD41 VCC -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL
//         green D8, amber D9, red D10, each through 220 Ohm to its anode; cathodes to GND_2
// Libraries: "Sensirion I2C SCD4x"

#include <Wire.h>
#include <SensirionI2cScd4x.h>

SensirionI2cScd4x scd4x;

const int GREEN_LED = 8;
const int AMBER_LED = 9;
const int RED_LED = 10;

void setup() {
  Serial.begin(9600);
  pinMode(GREEN_LED, OUTPUT);
  pinMode(AMBER_LED, OUTPUT);
  pinMode(RED_LED, OUTPUT);
  Wire.begin();
  scd4x.begin(Wire, 0x62);
  scd4x.stopPeriodicMeasurement();
  scd4x.startPeriodicMeasurement();   // one measurement every 5 seconds
}

void loop() {
  uint16_t co2 = 0;
  float tC = 0.0;
  float rh = 0.0;
  uint16_t error = scd4x.readMeasurement(co2, tC, rh);
  if (error || co2 == 0) {            // zero means no new data yet
    delay(1000);
    return;
  }

  digitalWrite(GREEN_LED, co2 < 800);
  digitalWrite(AMBER_LED, co2 >= 800 && co2 <= 1200);
  digitalWrite(RED_LED, co2 > 1200);

  Serial.print(co2);
  Serial.print(" ppm CO2, ");
  Serial.print(tC, 1);
  Serial.print(" C, ");
  Serial.print(rh, 1);
  Serial.println(" %RH");
  delay(5000);
}
