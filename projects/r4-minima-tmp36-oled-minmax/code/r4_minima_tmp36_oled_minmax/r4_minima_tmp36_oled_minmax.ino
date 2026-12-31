// Temperature with min and max on a 128x32 OLED. The TMP36 on A0 gives the reading,
// and the button on D2 (to GND) clears the minimum and maximum.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const byte TEMP_PIN = A0;
const byte BTN = 2;
const byte OLED_ADDR = 0x3C;

Adafruit_SSD1306 display(128, 32, &Wire, -1);
float tMin = 999, tMax = -999;
int lastBtn = HIGH;

float readCelsius() {
  long sum = 0;
  for (byte i = 0; i < 16; i++) {
    sum += analogRead(TEMP_PIN);
    delay(2);
  }
  float volts = (sum / 16.0) * 5.0 / 1023.0;    // UNO R4 Minima's ADC reference: 5 V
  return (volts - 0.5) * 100.0;                  // TMP36: 0.5 V at 0 C, 10 mV per degree
}

void setup() {
  pinMode(BTN, INPUT_PULLUP);
  analogReadResolution(10);
  display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR);
}

void loop() {
  float t = readCelsius();
  if (t < tMin) tMin = t;
  if (t > tMax) tMax = t;

  int b = digitalRead(BTN);
  if (lastBtn == HIGH && b == LOW) {
    tMin = t;
    tMax = t;
    delay(200);
  }
  lastBtn = b;

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.print(t, 1);
  display.print(" C");
  display.setTextSize(1);
  display.setCursor(0, 22);
  display.print("Min ");
  display.print(tMin, 1);
  display.print("  Max ");
  display.print(tMax, 1);
  display.display();
  delay(500);
}
