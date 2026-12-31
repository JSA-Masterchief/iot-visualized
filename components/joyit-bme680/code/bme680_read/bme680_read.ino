// Read the SEN-BME680 over I2C (default address 0x77) with the Adafruit BME680 library (Joy-IT manual).
#include <Wire.h>
#include <Adafruit_Sensor.h>
#include "Adafruit_BME680.h"

Adafruit_BME680 bme;

void setup() {
  Serial.begin(9600);
  if (!bme.begin(0x77)) {
    Serial.println("BME680 not found");
    while (true) {
    }
  }
}

void loop() {
  if (!bme.performReading()) {
    Serial.println("Reading failed");
    return;
  }
  Serial.print("T ");
  Serial.print(bme.temperature);
  Serial.print(" C, RH ");
  Serial.print(bme.humidity);
  Serial.print(" %, P ");
  Serial.print(bme.pressure / 100.0);
  Serial.print(" hPa, gas ");
  Serial.print(bme.gas_resistance / 1000.0);
  Serial.println(" kOhm");
  delay(2000);
}
