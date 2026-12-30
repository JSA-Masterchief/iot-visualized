// Four-LED compass: the LIS3MDL heading lights the LED nearest N, E, S or W.
// Wiring: LIS3MDL VIN -> 5V, GND -> GND_1, SCL -> A5, SDA -> A4 (address 0x1C)
//         N LED D8, E LED D9, S LED D10, W LED D11, each through 220 Ohm; cathodes to GND_2
// Libraries: "Adafruit LIS3MDL", "Adafruit Unified Sensor"

#include <Wire.h>
#include <Adafruit_LIS3MDL.h>
#include <Adafruit_Sensor.h>

Adafruit_LIS3MDL mag;
const int LEDS[4] = {8, 9, 10, 11};     // N, E, S, W

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(LEDS[i], OUTPUT);
  if (!mag.begin_I2C()) {
    Serial.println("LIS3MDL not found: check wiring");
    while (true) {}
  }
}

void loop() {
  sensors_event_t event;
  mag.getEvent(&event);
  float h = atan2(event.magnetic.y, event.magnetic.x) * 180.0 / PI;
  if (h < 0) h += 360.0;

  int nearest = ((int)((h + 45.0) / 90.0)) % 4;   // 0 = N, 1 = E, 2 = S, 3 = W
  for (int i = 0; i < 4; i++) {
    digitalWrite(LEDS[i], i == nearest ? HIGH : LOW);
  }

  Serial.print("heading ");
  Serial.println(h, 0);
  delay(200);
}
