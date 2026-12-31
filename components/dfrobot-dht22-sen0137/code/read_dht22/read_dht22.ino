// Read temperature and humidity from the SEN0137 (DHT22) module on D2.
// The DHT sensor library handles the timing of the single-wire signal.
#include <DHT.h>

const int DHT_PIN = 2;
DHT dht(DHT_PIN, DHT22);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  float humidity = dht.readHumidity();
  float tempC = dht.readTemperature();
  if (isnan(humidity) || isnan(tempC)) {
    Serial.println("read failed");
  } else {
    Serial.print("T ");
    Serial.print(tempC, 1);
    Serial.print(" C  RH ");
    Serial.print(humidity, 1);
    Serial.println(" %");
  }
  delay(2000);
}
