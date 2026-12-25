// DS18B20 thermometer on D2, printed once a second.
// Wiring: VDD -> 5V, GND -> GND_1, DQ -> D2, and a 4.7 kOhm resistor from DQ to 5V
// Libraries: OneWire, DallasTemperature

#include <OneWire.h>
#include <DallasTemperature.h>

const int DQ_PIN = 2;

OneWire bus(DQ_PIN);
DallasTemperature sensors(&bus);

void setup() {
  Serial.begin(9600);
  sensors.begin();
  Serial.print("sensors found: ");
  Serial.println(sensors.getDeviceCount());
}

void loop() {
  sensors.requestTemperatures();          // up to 750 ms at 12-bit resolution
  float c = sensors.getTempCByIndex(0);   // first sensor on the wire
  if (c == DEVICE_DISCONNECTED_C) {
    Serial.println("no reading: check the 4.7 kOhm pull-up");
  } else {
    Serial.print(c, 2);
    Serial.println(" C");
  }
  delay(1000);
}
