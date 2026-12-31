// Read the SEN-DHT22 on pin 2 with the DHT sensor library (Joy-IT wiring: Out to pin 2).
// Libraries: "DHT sensor library" and "Adafruit Unified Sensor".
#include <DHT.h>

DHT dht(2, DHT22);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  delay(2000);
  float h = dht.readHumidity();
  float t = dht.readTemperature();
  if (isnan(h) || isnan(t)) {
    Serial.println("Read error");
    return;
  }
  Serial.print("Humidity ");
  Serial.print(h);
  Serial.print(" %, temperature ");
  Serial.print(t);
  Serial.println(" C");
}
