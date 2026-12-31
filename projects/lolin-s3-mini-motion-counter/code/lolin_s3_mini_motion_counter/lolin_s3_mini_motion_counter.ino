// Motion counter on a LOLIN S3 Mini: Grove PIR on GPIO4, 128x32 OLED on I2C (SDA GPIO8, SCL GPIO9).
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int PIR_PIN = 4;
const int SDA_PIN = 8;
const int SCL_PIN = 9;
const unsigned long SETTLE_MS = 30000;   // the PIR needs time after power-up

Adafruit_SSD1306 display(128, 32, &Wire, -1);
int count = 0;
bool lastState = false;
unsigned long lastMotion = 0;

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  bool motion = digitalRead(PIR_PIN) == HIGH;
  bool ready = millis() > SETTLE_MS;
  if (ready && motion && !lastState) {      // a new movement starts
    count++;
    lastMotion = millis();
    Serial.print("motion #"); Serial.println(count);
  }
  lastState = motion;

  display.clearDisplay();
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.print(count);
  display.setTextSize(1);
  display.setCursor(0, 20);
  if (!ready) {
    display.print("settling...");
  } else if (motion) {
    display.print("MOTION NOW");
  } else {
    display.print("last "); display.print((millis() - lastMotion) / 1000); display.print(" s ago");
  }
  display.display();
  delay(100);
}
