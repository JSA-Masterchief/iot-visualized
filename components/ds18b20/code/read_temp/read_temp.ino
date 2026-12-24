// DS18B20 on pin 2.
// Wiring: VDD -> 5V, GND -> GND, DQ -> D2, and a 4.7 kOhm resistor from DQ to 5V
// Libraries: OneWire, DallasTemperature

#include <OneWire.h>
#include <DallasTemperature.h>

OneWire bus(2);
DallasTemperature sensors(&bus);

void setup() {
  Serial.begin(9600);
  sensors.begin();
  Serial.print("sensors found: ");
  Serial.println(sensors.getDeviceCount());
}

void loop() {
  sensors.requestTemperatures();          // up to 750 ms at 12 bit
  float c = sensors.getTempCByIndex(0);
  if (c == DEVICE_DISCONNECTED_C) {
    Serial.println("no reading: check the 4.7 kOhm pull-up");
  } else {
    Serial.print(c, 2);
    Serial.println(" C");
  }
  delay(1000);
}
