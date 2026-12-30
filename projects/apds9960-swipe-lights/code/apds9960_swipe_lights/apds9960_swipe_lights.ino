// Swipe to move the light: a left or right hand swipe moves the lit LED along three LEDs.
// Wiring: APDS-9960 VIN -> 5V, Gnd -> GND_1, SCL -> SCL, SDA -> SDA (Int empty)
//         LEDs on D8, D9, D10, each through 220 Ohm to the anode; cathodes to GND_2
// Libraries: "Adafruit APDS9960 Library"

#include <Wire.h>
#include <Adafruit_APDS9960.h>

Adafruit_APDS9960 apds;
const int LEDS[3] = {8, 9, 10};
int position = 0;                     // which LED is lit: 0, 1 or 2

void showPosition() {
  for (int i = 0; i < 3; i++) {
    digitalWrite(LEDS[i], i == position ? HIGH : LOW);
  }
}

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(LEDS[i], OUTPUT);
  if (!apds.begin()) {
    Serial.println("APDS-9960 not found: check wiring");
    while (true) {}
  }
  apds.enableGesture(true);
  showPosition();
}

void loop() {
  uint8_t gesture = apds.readGesture();
  if (gesture == APDS9960_RIGHT && position < 2) {
    position++;
    Serial.println("swipe right");
  } else if (gesture == APDS9960_LEFT && position > 0) {
    position--;
    Serial.println("swipe left");
  }
  showPosition();
  delay(20);
}
