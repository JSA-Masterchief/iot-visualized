// Lamp that copies a colour: the TCS34725's red, green and blue are scaled to full brightness on an RGB LED.
// Wiring: TCS34725 VIN -> 5V, GND -> GND_1, SCL -> A5, SDA -> A4 (LED and INT empty)
//         RGB LED common cathode -> GND_1; red -> D9, green -> D10, blue -> D11, each through 220 Ohm
// Libraries: "Adafruit TCS34725"

#include <Wire.h>
#include <Adafruit_TCS34725.h>

Adafruit_TCS34725 tcs = Adafruit_TCS34725(TCS34725_INTEGRATIONTIME_50MS, TCS34725_GAIN_4X);
const int RED_PIN = 9;
const int GREEN_PIN = 10;
const int BLUE_PIN = 11;

void setup() {
  Serial.begin(9600);
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  if (!tcs.begin()) {
    Serial.println("TCS34725 not found: check wiring");
    while (true) {}
  }
}

void loop() {
  uint16_t r, g, b, c;
  tcs.getRawData(&r, &g, &b, &c);

  uint16_t top = max(r, max(g, b));
  if (top == 0) {
    analogWrite(RED_PIN, 0);
    analogWrite(GREEN_PIN, 0);
    analogWrite(BLUE_PIN, 0);
    delay(200);
    return;
  }
  float scale = 255.0 / top;             // the strongest channel becomes full brightness
  analogWrite(RED_PIN, (int)(r * scale));
  analogWrite(GREEN_PIN, (int)(g * scale));
  analogWrite(BLUE_PIN, (int)(b * scale));

  Serial.print("R");
  Serial.print(r);
  Serial.print(" G");
  Serial.print(g);
  Serial.print(" B");
  Serial.print(b);
  Serial.print(" C");
  Serial.println(c);
  delay(200);
}
