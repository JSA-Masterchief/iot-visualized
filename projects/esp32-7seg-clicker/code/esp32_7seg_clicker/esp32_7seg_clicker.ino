// Click counter on a 7-segment backpack, on a SparkFun Thing Plus ESP32.
// Backpack at I2C 0x70 on SDA / SCL. Button on GPIO27 (to GND).

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

const int BTN_PIN = 27;
const unsigned long LONG_MS = 2000;
const unsigned long DIM_MS = 60000;

Adafruit_7segment seg;
int count = 0;
bool lastBtn = HIGH;
unsigned long pressedAt = 0;
unsigned long lastActivity = 0;
bool dimmed = false;

void show() {
  seg.print(count);
  seg.writeDisplay();
}

void setBright(bool dim) {
  seg.setBrightness(dim ? 0 : 10);
  dimmed = dim;
}

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  Wire.begin();
  seg.begin(0x70);
  setBright(false);
  lastActivity = millis();
  show();
}

void loop() {
  bool b = digitalRead(BTN_PIN);

  if (lastBtn == HIGH && b == LOW) {       // press
    pressedAt = millis();
    lastActivity = millis();
    if (dimmed) setBright(false);
  }
  if (lastBtn == LOW && b == HIGH) {       // release
    unsigned long held = millis() - pressedAt;
    if (held >= LONG_MS) {
      count = 0;
      Serial.println("cleared");
    } else {
      count = (count + 1) % 10000;
      Serial.println(count);
    }
    show();
  }
  lastBtn = b;

  if (!dimmed && millis() - lastActivity > DIM_MS) setBright(true);
  delay(20);
}
