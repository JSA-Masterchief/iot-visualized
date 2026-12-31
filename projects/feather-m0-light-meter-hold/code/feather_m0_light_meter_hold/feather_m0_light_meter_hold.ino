// Light meter with a hold button on the Adafruit Feather M0.
// A BH1750 reads lux over I2C and a 128 x 32 OLED shows the value.
#include <Wire.h>
#include <BH1750.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int HOLD_PIN = 6;
const unsigned long UPDATE_MS = 500;

BH1750 lightMeter;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

bool holding = false;
bool lastButton = HIGH;
float frozenLux = 0;
unsigned long lastUpdate = 0;

void showLux(float lux) {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(holding ? "HOLD" : "LIVE");
  display.setTextSize(2);
  display.setCursor(0, 12);
  display.print(lux, 0);
  display.print(" lx");
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(HOLD_PIN, INPUT_PULLUP);

  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  Wire.begin();
  lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
}

void loop() {
  bool button = digitalRead(HOLD_PIN);
  if (button == LOW && lastButton == HIGH) {   // a press, not a hold
    holding = !holding;
    delay(30);                                 // simple debounce
  }
  lastButton = button;

  if (millis() - lastUpdate >= UPDATE_MS) {
    lastUpdate = millis();
    if (!holding) {
      frozenLux = lightMeter.readLightLevel();
    }
    showLux(frozenLux);
    Serial.println(frozenLux);
  }
}
