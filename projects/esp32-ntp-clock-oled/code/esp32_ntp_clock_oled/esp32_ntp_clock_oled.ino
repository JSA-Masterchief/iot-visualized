// Internet clock: the ESP32 gets the time from an NTP server over Wi-Fi and shows it on a 128 x 32 OLED.
// Wiring: OLED VIN to 3V3, GND to GND, SCL to GPIO22, SDA to GPIO21. RST is left open.
#include <WiFi.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <time.h>

const char* WIFI_SSID = "your-wifi";
const char* WIFI_PASS = "your-password";
const char* NTP_SERVER = "pool.ntp.org";
const long GMT_OFFSET_SEC = 0;        // your offset from UTC in seconds
const int DAYLIGHT_OFFSET_SEC = 0;    // 3600 while daylight saving time is on

Adafruit_SSD1306 display(128, 32, &Wire, -1);

void showMessage(const char* text) {
  display.clearDisplay();
  display.setTextSize(1);
  display.setCursor(0, 12);
  display.print(text);
  display.display();
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("No OLED at 0x3C. Check SDA 21, SCL 22, 3V3 and GND.");
    while (true) delay(1000);
  }
  display.setTextColor(SSD1306_WHITE);
  showMessage("Wi-Fi...");

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  configTime(GMT_OFFSET_SEC, DAYLIGHT_OFFSET_SEC, NTP_SERVER);
}

void loop() {
  struct tm t;
  if (!getLocalTime(&t, 1000)) {
    showMessage("Waiting for NTP");
    delay(500);
    return;
  }
  char hms[9];
  char ymd[11];
  strftime(hms, sizeof(hms), "%H:%M:%S", &t);
  strftime(ymd, sizeof(ymd), "%Y-%m-%d", &t);

  display.clearDisplay();
  display.setTextSize(2);          // 12 x 16 px per character, 8 characters = 96 px
  display.setCursor(16, 2);
  display.print(hms);
  display.setTextSize(1);
  display.setCursor(32, 22);
  display.print(ymd);
  display.display();

  delay(200);
}
