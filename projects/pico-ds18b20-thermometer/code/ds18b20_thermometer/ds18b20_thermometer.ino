// DS18B20 thermometer on GP2. Prints Celsius and Fahrenheit once a second.
// Wiring: VDD to 3V3, DQ to GP2, GND to GND. Needs a 4.7 kOhm pull-up between DQ and 3V3.
#include <OneWire.h>
#include <DallasTemperature.h>

const int ONE_WIRE_PIN = 2;      // GP2
OneWire oneWire(ONE_WIRE_PIN);
DallasTemperature sensors(&oneWire);

void setup() {
  Serial.begin(115200);
  sensors.begin();
  Serial.print("Sensors found: ");
  Serial.println(sensors.getDeviceCount());
}

void loop() {
  sensors.requestTemperatures();          // starts the conversion, up to 750 ms at 12 bit
  float c = sensors.getTempCByIndex(0);

  if (c == DEVICE_DISCONNECTED_C) {
    Serial.println("No reading: check DQ, the pull-up resistor and GND");
  } else {
    Serial.print("Temp: ");
    Serial.print(c, 2);
    Serial.print(" C  ");
    Serial.print(c * 9.0 / 5.0 + 32.0, 2);
    Serial.println(" F");
  }

  delay(1000);
}
