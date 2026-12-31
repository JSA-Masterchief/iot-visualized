// Weather log on an Adafruit Feather RP2040. BME280 and DS3231 on the board's
// SDA and SCL pins, OLED on the same bus. Button on D5 shows the last reading,
// and the log LED on D6 blinks on every logged line.
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <RTClib.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int BUTTON_PIN = D5;
const int LOG_LED = D6;
const unsigned long LOG_MS = 600000UL;   // every 10 minutes

Adafruit_BME280 bme;
RTC_DS3231 rtc;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

float lastT = 0, lastH = 0, lastP = 0;
char lastStamp[24] = "none yet";
bool showLast = false;
bool lastButton = HIGH;
unsigned long lastLog = 0;
bool haveLog = false;

void blink() {
  digitalWrite(LOG_LED, HIGH);
  delay(120);
  digitalWrite(LOG_LED, LOW);
}

void logNow(DateTime now) {
  lastT = bme.readTemperature();
  lastH = bme.readHumidity();
  lastP = bme.readPressure() / 100.0F;
  snprintf(lastStamp, sizeof(lastStamp), "%02d-%02d %02d:%02d", now.month(), now.day(), now.hour(), now.minute());
  Serial.print(now.timestamp());
  Serial.print(",");
  Serial.print(lastT, 2);
  Serial.print(",");
  Serial.print(lastH, 1);
  Serial.print(",");
  Serial.println(lastP, 1);
  haveLog = true;
  blink();
}

void drawScreen() {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  if (!haveLog) {
    display.print("Waiting for first log");
  } else {
    display.print(lastStamp);
    display.setCursor(0, 11);
    display.print(lastT, 1);
    display.print(" C  ");
    display.print(lastH, 0);
    display.print(" %RH");
    display.setCursor(0, 22);
    display.print(lastP, 0);
    display.print(" hPa");
  }
  display.display();
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LOG_LED, OUTPUT);
  digitalWrite(LOG_LED, LOW);
  Serial.begin(115200);
  Wire.begin();

  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);
  }
  if (!bme.begin(0x76) && !bme.begin(0x77)) {
    Serial.println("No BME280 found.");
    while (true) delay(1000);
  }
  if (!rtc.begin()) {
    Serial.println("No DS3231 found.");
    while (true) delay(1000);
  }
  if (rtc.lostPower()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  }
  lastLog = millis() - LOG_MS + 5000;   // first line about 5 seconds after power-up
}

void loop() {
  if (millis() - lastLog >= LOG_MS) {
    lastLog = millis();
    logNow(rtc.now());
  }

  bool b = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && b == LOW) {
    showLast = !showLast;
    delay(30);
  }
  lastButton = b;

  if (showLast) {
    drawScreen();
  } else {
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 8);
    display.print(rtc.now().timestamp(DateTime::TIMESTAMP_TIME));
    display.setCursor(0, 20);
    display.print("press for last log");
    display.display();
  }
  delay(50);
}
