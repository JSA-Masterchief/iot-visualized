// Door status on a web page, on an ESP32 DevKitC.
// Reed switch on GPIO27 (pull-up, closed = LOW). LED on GPIO14. Button on GPIO17.

#include <WiFi.h>
#include <WebServer.h>

const char *WIFI_SSID = "your-network";
const char *WIFI_PASS = "your-password";
const int REED_PIN = 27;
const int LED_PIN = 14;
const int BTN_PIN = 17;

WebServer server(80);
bool doorOpen = false;
unsigned long openedAt = 0;
unsigned int openings = 0;
bool lastBtn = HIGH;

void handleRoot() {
  String page = "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  page += "<meta http-equiv='refresh' content='3'><title>Door</title></head>";
  page += "<body style='font-family:sans-serif;font-size:22px;padding:16px'>";
  page += "<h2>Front door: ";
  page += doorOpen ? "OPEN" : "CLOSED";
  page += "</h2>";
  if (doorOpen) {
    page += "<p>Open for " + String((millis() - openedAt) / 1000) + " s</p>";
  }
  page += "<p>Openings since reset: " + String(openings) + "</p>";
  page += "</body></html>";
  server.send(200, "text/html", page);
}

void setup() {
  Serial.begin(115200);
  pinMode(REED_PIN, INPUT_PULLUP);
  pinMode(BTN_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 15000) delay(300);
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("Open http://");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("Wi-Fi not connected");
  }
  server.on("/", handleRoot);
  server.begin();
}

void loop() {
  server.handleClient();

  bool open = digitalRead(REED_PIN) == HIGH;    // magnet away from the sensor
  if (open && !doorOpen) {
    openings++;
    openedAt = millis();
    Serial.println("Door opened");
  }
  if (!open && doorOpen) Serial.println("Door closed");
  doorOpen = open;
  digitalWrite(LED_PIN, doorOpen ? HIGH : LOW);

  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) {
    openings = 0;
    Serial.println("Count cleared");
  }
  lastBtn = b;
  delay(20);
}
