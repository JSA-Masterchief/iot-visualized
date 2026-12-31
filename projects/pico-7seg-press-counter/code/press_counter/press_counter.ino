// Press counter on a 4-digit 7-segment backpack (HT16K33, address 0x70) on I2C0
// (SDA GP4, SCL GP5). The button on GP14 counts one press per touch.
#include <Wire.h>
#include <Adafruit_LEDBackpack.h>
#include <Adafruit_GFX.h>

const int BUTTON_PIN = 14;
Adafruit_7segment seg = Adafruit_7segment();
int count = 0;
bool lastButton = HIGH;

void show() {
  seg.print(count, DEC);
  seg.writeDisplay();
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  seg.begin(0x70);
  seg.setBrightness(8);
  show();
}

void loop() {
  bool b = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && b == LOW) {
    count = (count + 1) % 10000;
    show();
    Serial.println(count);
    delay(30);
  }
  lastButton = b;
  delay(5);
}
