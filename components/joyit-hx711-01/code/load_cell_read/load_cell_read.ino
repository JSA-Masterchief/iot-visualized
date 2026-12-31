// Weigh with the SEN-HX711-01 load cell on pins 2 (DT) and 3 (SCK), as in Joy-IT's wiring table.
// Library: "HX711 Arduino Library" (Bogdan Necula, Andreas Motl). Put a known weight on the cell to find the scale factor.
#include "HX711.h"

const int LOADCELL_DOUT_PIN = 2;
const int LOADCELL_SCK_PIN = 3;
HX711 scale;

void setup() {
  Serial.begin(57600);
  scale.begin(LOADCELL_DOUT_PIN, LOADCELL_SCK_PIN);
  scale.set_scale();
  scale.tare();
}

void loop() {
  Serial.print("raw average: ");
  Serial.println(scale.get_units(10));
  delay(500);
}
