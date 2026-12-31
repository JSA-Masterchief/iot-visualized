// Wi-Fi mailbox alert on an ESP32 DevKitC.
// Reed switch on GPIO27 (pull-up, closed = LOW), lamp on GPIO14, chirp buzzer on GPIO13,
// reset button on GPIO17, OLED on SDA GPIO21 / SCL GPIO22.

#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include <Wire.h>
#include <Adafruit_SSD1306.h>

const char *WIFI_SSID = "your-network";
const char *WIFI_PASS = "your-password";

const int REED_PIN = 27;
const int LAMP_PIN = 14;
const int CHIRP_PIN = 13;
const int BTN_PIN = 17;
const unsigned long LAMP_MS = 8000;

WebServer server(80);
Preferences prefs;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

unsigned int count = 0;
unsigned long lastDelivery = 0;     // millis() of the last delivery, 0 = none yet
unsigned long lampUntil = 0;
bool lastReed = HIGH;
bool lastBtn = HIGH;

void chirp() {
  ledcWriteTone(CHIRP_PIN, 2400);
  delay(120);
  ledcWriteTone(CHIRP_PIN, 0);
  delay(80);
  ledcWriteTone(CHIRP_PIN, 2400);
  delay(120);
  ledcWriteTone(CHIRP_PIN, 0);
}

void recordDelivery() {
  count++;
  lastDelivery = millis();
  lampUntil = millis() + LAMP_MS;
  prefs.putUInt("count", count);
  chirp();
  Serial.printf("Delivery #%u\n", count);
}

void resetCount() {
  count = 0;
  lastDelivery = 0;
  prefs.putUInt("count", 0);
  Serial.println("Count reset");
}

String agoText() {
  if (lastDelivery == 0) return "none yet";
  unsigned long s = (millis() - lastDelivery) / 1000;
  if (s < 120) return String(s) + " s ago";
  if (s < 7200) return String(s / 60) + " min ago";
  return String(s / 3600) + " h ago";
}

void handleRoot() {
  String page = "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  page += "<meta http-equiv='refresh' content='10'><title>Mailbox</title></head>";
  page += "<body style='font-family:sans-serif;font-size:22px;padding:16px'>";
  page += "<h2>Mailbox</h2>";
  page += "<p>Deliveries: " + String(count) + "</p>";
  page += "<p>Last delivery: " + agoText() + "</p>";
  page += "<p><a href='/reset'>Reset the count</a></p>";
  page += "</body></html>";
  server.send(200, "text/html", page);
}

void handleReset() {
  resetCount();
  server.sendHeader("Location", "/");
  server.send(303);
}

void drawScreen() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("Deliveries: ");
  display.print(count);
  display.setCursor(0, 11);
  display.print("Last: ");
  display.print(agoText());
  display.setCursor(0, 22);
  display.print(WiFi.status() == WL_CONNECTED ? WiFi.localIP().toString() : String("no Wi-Fi"));
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(REED_PIN, INPUT_PULLUP);
  pinMode(BTN_PIN, INPUT_PULLUP);
  pinMode(LAMP_PIN, OUTPUT);
  ledcAttach(CHIRP_PIN, 2400, 8);
  ledcWriteTone(CHIRP_PIN, 0);

  prefs.begin("mailbox", false);
  count = prefs.getUInt("count", 0);

  Wire.begin(21, 22);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 15000) delay(300);
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("Open http://");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("Wi-Fi not connected, the alert still works on the OLED");
  }
  server.on("/", handleRoot);
  server.on("/reset", handleReset);
  server.begin();
}

void loop() {
  server.handleClient();

  bool r = digitalRead(REED_PIN);
  if (lastReed == LOW && r == HIGH) {      // the flap has been opened: magnet moved away
    delay(50);
    recordDelivery();
  }
  lastReed = r;

  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) {
    delay(30);
    resetCount();
  }
  lastBtn = b;

  digitalWrite(LAMP_PIN, millis() < lampUntil ? HIGH : LOW);
  drawScreen();
  delay(100);
}
