// Read the KY-015 DHT11 temperature and humidity module on digital pin 2 (single-wire data).
// The DHT11 gives a new reading only every two seconds (datasheet), so the loop waits 2 seconds.
#include <DHT11.h>

DHT11 dht11(2);

void setup() {
  Serial.begin(9600);
}

void loop() {
  int temperature = 0;
  int humidity = 0;
  int result = dht11.readTemperatureHumidity(temperature, humidity);
  if (result == 0) {
    Serial.print("Temperature ");
    Serial.print(temperature);
    Serial.print(" C, humidity ");
    Serial.print(humidity);
    Serial.println(" %");
  } else {
    Serial.println(DHT11::getErrorString(result));
  }
  delay(2000);
}
