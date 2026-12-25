// Light the 24-bar bargraph red from left to right, then turn the bars off.
// Wiring: VCC -> 5V, G -> GND, SDA -> SDA, SCL -> SCL.
// The guide: "bar.setBar(lednumber, ledcolor)" with lednumber 0 to 23 and LED_RED, LED_YELLOW, LED_GREEN or LED_OFF.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

Adafruit_24bargraph bar = Adafruit_24bargraph();

void setup() {
  bar.begin(0x70);          // any address from 0x70 to 0x77 with the matching solder jumpers
  bar.writeDisplay();
}

void loop() {
  for (uint8_t i = 0; i < 24; i++) {
    bar.setBar(i, LED_RED);
    bar.writeDisplay();
    delay(80);
  }
  for (uint8_t i = 0; i < 24; i++) {
    bar.setBar(i, LED_OFF);
    bar.writeDisplay();
    delay(80);
  }
}
