// Show 1234 on a 7-segment LED backpack with the Adafruit LED Backpack library.
// Wiring: VCC -> 5V, GND -> GND, SDA -> SDA, SCL -> SCL.
// The guide: "Don't forget to call writeDisplay() after drawing to 'save' the memory out."

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

Adafruit_7segment matrix = Adafruit_7segment();

void setup() {
  matrix.begin(0x70);       // the default address; the solder jumpers choose 0x70 to 0x77
  matrix.print(1234);
  matrix.writeDisplay();
}

void loop() {
}
