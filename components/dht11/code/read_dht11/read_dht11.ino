// DHT11 on an Uno, one reading per second.
// Wiring: VDD -> 5V, DATA -> D2 (10 kOhm to 5V), GND -> GND
// Libraries: DHT sensor library, Adafruit Unified Sensor

#include <DHT.h>

DHT dht(2, DHT11);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  float h = dht.readHumidity(), t = dht.readTemperature();
  if (isnan(h) || isnan(t)) Serial.println("read failed");
  else { Serial.print(t, 0); Serial.print(" C  "); Serial.print(h, 0); Serial.println(" %RH"); }
  delay(1000);
}
