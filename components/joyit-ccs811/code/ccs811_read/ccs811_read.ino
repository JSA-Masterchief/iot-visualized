// Read eCO2 and TVOC from the SEN-CCS811V1 over I2C with the Adafruit CCS811 library.
// The manual asks for a 48 hour burn-in and a 20 minute run-in before the numbers are accurate.
// The board is wired to 3.3 V in the manual (Raspberry Pi); use a 3.3 V board or level shifting on SDA/SCL.
#include <Adafruit_CCS811.h>

Adafruit_CCS811 ccs;

void setup() {
  Serial.begin(9600);
  if (!ccs.begin()) {
    Serial.println("CCS811 not found");
    while (true) {
    }
  }
}

void loop() {
  if (ccs.available() && !ccs.readData()) {
    Serial.print("eCO2 ");
    Serial.print(ccs.geteCO2());
    Serial.print(" ppm, TVOC ");
    Serial.print(ccs.getTVOC());
    Serial.println(" ppb");
  }
  delay(1000);
}
