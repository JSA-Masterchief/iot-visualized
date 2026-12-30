// Read the Grove temperature and humidity sensor (DHT11) on D2 and print the values every 2 seconds.
// The wiki: one reading every 2 seconds. Ranges: 0 to 50 C and 20 to 90 % RH.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
#include <DHT.h>

const int DHT_PIN = 2;
DHT dht(DHT_PIN, DHT11);

void setup() {
  Serial.begin(9600);
  dht.begin();
}

void loop() {
  float h = dht.readHumidity();
  float t = dht.readTemperature();
  if (isnan(h) || isnan(t)) {
    Serial.println("read failed");
  } else {
    Serial.print("temp C ");
    Serial.print(t, 1);
    Serial.print("  RH ");
    Serial.println(h, 1);
  }
  delay(2000);
}
