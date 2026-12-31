// Read a DS18B20 wired to the Chainable DS18B20 Extender with the OneWire and DallasTemperature libraries.
// Wiring: V+ -> 5V, Signal -> D2, GND -> GND, on the terminal block or the JST PH port. The board has a 4.7K pullup on the signal line.

#include <OneWire.h>
#include <DallasTemperature.h>

const int PIN_ONEWIRE = 2;
OneWire oneWire(PIN_ONEWIRE);
DallasTemperature sensors(&oneWire);

void setup() {
  Serial.begin(9600);
  sensors.begin();
}

void loop() {
  sensors.requestTemperatures();
  float c = sensors.getTempCByIndex(0);
  if (c == DEVICE_DISCONNECTED_C) Serial.println("no DS18B20 found");
  else Serial.println(c);
  delay(1000);
}
