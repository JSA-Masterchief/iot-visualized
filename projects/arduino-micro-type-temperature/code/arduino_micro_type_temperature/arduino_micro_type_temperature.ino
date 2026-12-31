// Type the temperature on the Arduino Micro.
// A DS18B20 on D2 reads the temperature. Pressing the button on D4 types
// the reading into the window that has focus on the PC.
#include <OneWire.h>
#include <DallasTemperature.h>
#include <Keyboard.h>

const int PROBE_PIN = 2;
const int TYPE_BUTTON = 4;

OneWire bus(PROBE_PIN);
DallasTemperature sensors(&bus);
bool lastButton = HIGH;

void setup() {
  pinMode(TYPE_BUTTON, INPUT_PULLUP);
  sensors.begin();
  Keyboard.begin();
}

void loop() {
  bool button = digitalRead(TYPE_BUTTON);
  if (button == LOW && lastButton == HIGH) {
    sensors.requestTemperatures();
    float tempC = sensors.getTempCByIndex(0);
    if (tempC != DEVICE_DISCONNECTED_C) {
      Keyboard.print("Temperature: ");
      Keyboard.print(tempC, 1);
      Keyboard.println(" C");
    }
    delay(50);
  }
  lastButton = button;
}
