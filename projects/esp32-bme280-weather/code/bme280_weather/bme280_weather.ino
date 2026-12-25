// BME280 weather readout on the ESP32's I2C bus (SDA = GPIO21, SCL = GPIO22).
// Wiring: VIN to 3V3, GND to GND, SCK to GPIO22, SDI to GPIO21. SDO is left open (address 0x77).
#include <Wire.h>
#include <Adafruit_BME280.h>

Adafruit_BME280 bme;
const float SEA_LEVEL_HPA = 1013.25;   // replace with your local sea-level pressure

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!bme.begin(0x77)) {
    Serial.println("No BME280 found. Check SDA 21, SCL 22, 3V3 and GND.");
    while (true) delay(1000);
  }
}

void loop() {
  Serial.print("Temp:     ");
  Serial.print(bme.readTemperature(), 1);
  Serial.println(" C");

  Serial.print("Humidity: ");
  Serial.print(bme.readHumidity(), 1);
  Serial.println(" %");

  Serial.print("Pressure: ");
  Serial.print(bme.readPressure() / 100.0F, 1);
  Serial.println(" hPa");

  Serial.print("Altitude: ");
  Serial.print(bme.readAltitude(SEA_LEVEL_HPA), 0);
  Serial.println(" m");
  Serial.println();

  delay(2000);
}
