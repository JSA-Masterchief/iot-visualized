// DHT22 on an Arduino Uno: temperature and humidity every 2 seconds.
// Wiring: VDD -> 5V, DATA -> D2 (with a 10 kOhm resistor from DATA to 5V), GND -> GND
// Libraries: "DHT sensor library" and "Adafruit Unified Sensor" (Library Manager)

#include <DHT.h>

const int DHT_PIN = 2;
DHT dht(DHT_PIN, DHT22);          // DHT11 would be wrong here

void setup() {
  Serial.begin(9600);
  dht.begin();
  delay(1000);                    // the datasheet asks for 1 s after power-up
}

void loop() {
  float h = dht.readHumidity();
  float t = dht.readTemperature();          // Celsius

  if (isnan(h) || isnan(t)) {
    Serial.println("read failed: check wiring and the pull-up");
  } else {
    Serial.print(t, 1);
    Serial.print(" C   ");
    Serial.print(h, 1);
    Serial.println(" %RH");
  }
  delay(2000);                    // the sensor cannot do faster than one reading per 2 s
}
