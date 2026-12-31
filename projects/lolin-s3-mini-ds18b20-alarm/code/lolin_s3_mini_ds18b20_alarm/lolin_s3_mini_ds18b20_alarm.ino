// Temperature alarm on a LOLIN S3 Mini.
// DS18B20 data on GPIO4 (4.7 kOhm to 3V3), limit pot wiper on GPIO1, OLED on I2C (SDA GPIO8, SCL GPIO9),
// warning LED GPIO5 through 220 Ohm, buzzer GPIO6, save button GPIO7 to GND.
#include <Wire.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <Preferences.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int PROBE_PIN = 4;
const int POT_PIN = 1;
const int LED_PIN = 5;
const int BUZZ_PIN = 6;
const int SAVE_PIN = 7;
const int SDA_PIN = 8;
const int SCL_PIN = 9;

OneWire wire(PROBE_PIN);
DallasTemperature probe(&wire);
Adafruit_SSD1306 display(128, 32, &Wire, -1);
Preferences prefs;
float limitC = 28.0;
float tempC = 0;
bool lastSave = HIGH;
unsigned long saveDownAt = 0;
bool showingLimit = false;
unsigned long lastBeep = 0;

void drawScreen() {
  display.clearDisplay();
  display.setCursor(0, 0);
  if (showingLimit) {
    display.print("limit "); display.print(limitC, 1); display.print(" C");
    display.setCursor(0, 16);
    display.print("hold to save");
  } else {
    display.print("temp "); display.print(tempC, 1); display.print(" C");
    display.setCursor(0, 16);
    display.print("limit "); display.print(limitC, 1);
    display.print(tempC > limitC ? "  HOT" : "");
  }
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(SAVE_PIN, INPUT_PULLUP);
  analogReadResolution(12);
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
  probe.begin();
  prefs.begin("alarm", false);
  limitC = prefs.getFloat("limit", 28.0);
  drawScreen();
}

void loop() {
  // The pot sets the limit from 15 to 40 C.
  int raw = analogRead(POT_PIN);
  limitC = 15.0 + raw * 25.0 / 4095.0;

  bool save = digitalRead(SAVE_PIN);
  if (lastSave == HIGH && save == LOW) saveDownAt = millis();
  if (lastSave == LOW && save == HIGH) {
    if (millis() - saveDownAt > 2000) {          // long press: save the pot's value
      prefs.putFloat("limit", limitC);
      tone(BUZZ_PIN, 1600, 150);
    } else {
      showingLimit = !showingLimit;              // short press: show the saved limit
    }
  }
  lastSave = save;

  probe.requestTemperatures();
  tempC = probe.getTempCByIndex(0);
  bool hot = tempC > limitC && tempC > -100;

  digitalWrite(LED_PIN, hot ? HIGH : LOW);
  if (hot && millis() - lastBeep > 1000) {
    tone(BUZZ_PIN, 2000, 200);
    lastBeep = millis();
  }
  if (!hot) noTone(BUZZ_PIN);

  drawScreen();
  Serial.print("temp "); Serial.print(tempC, 2);
  Serial.print(" limit "); Serial.println(limitC, 1);
  delay(300);
}
