// Distance on an OLED: HC-SR04 on D2 (TRIG) and D3 (ECHO). The bar fills as the object gets closer.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const byte TRIG_PIN = 2;
const byte ECHO_PIN = 3;
const byte OLED_ADDR = 0x3C;
const float MAX_CM = 100.0;      // the bar is empty at this distance
const unsigned long TIMEOUT_US = 30000UL;   // about 5 m

Adafruit_SSD1306 display(128, 32, &Wire, -1);

float readCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  unsigned long us = pulseIn(ECHO_PIN, HIGH, TIMEOUT_US);
  if (us == 0) return -1;
  return us / 58.0;
}

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR);
}

void loop() {
  float cm = readCm();
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(2);
  display.setCursor(0, 0);
  if (cm < 0) {
    display.print("no echo");
  } else {
    display.print(cm, 0);
    display.print(" cm");
    int bar = constrain((int)((MAX_CM - cm) / MAX_CM * 120), 0, 120);
    display.drawRect(0, 26, 124, 6, SSD1306_WHITE);
    display.fillRect(2, 28, bar, 2, SSD1306_WHITE);
  }
  display.display();
  delay(150);
}
