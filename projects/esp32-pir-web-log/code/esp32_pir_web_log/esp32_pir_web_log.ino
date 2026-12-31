// Motion log on a web page, on an ESP32 DevKitC.
// Grove PIR on GPIO25 (rising edges are events). LED on GPIO26 for two seconds.

#include <WiFi.h>
#include <WebServer.h>

const char *WIFI_SSID = "your-network";
const char *WIFI_PASS = "your-password";

const int PIR_PIN = 25;
const int LED_PIN = 26;
const unsigned long QUIET_MS = 4000;   // a new event needs this much quiet first
const int LOG_SIZE = 10;

WebServer server(80);
unsigned long eventTimes[LOG_SIZE];
int logHead = 0;                       // next slot to write
unsigned int totalEvents = 0;
unsigned long lastEvent = 0;
unsigned long lampUntil = 0;
bool lastPir = LOW;

void recordEvent() {
  unsigned long now = millis();
  eventTimes[logHead] = now;
  logHead = (logHead + 1) % LOG_SIZE;
  totalEvents++;
  lastEvent = now;
  lampUntil = now + 2000;
  Serial.printf("motion event %u at %lu ms\n", totalEvents, now);
}

void handleRoot() {
  String page = "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  page += "<meta http-equiv='refresh' content='5'><title>Motion log</title></head>";
  page += "<body style='font-family:sans-serif;font-size:20px;padding:16px'>";
  page += "<h2>Motion events: " + String(totalEvents) + "</h2><ol>";
  for (int i = 0; i < LOG_SIZE && i < (int)totalEvents; i++) {
    int idx = (logHead - 1 - i + LOG_SIZE) % LOG_SIZE;
    page += "<li>" + String(eventTimes[idx] / 1000) + " s after boot</li>";
  }
  page += "</ol></body></html>";
  server.send(200, "text/html", page);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 15000) delay(300);
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("Open http://");
    Serial.println(WiFi.localIP());
  }
  server.on("/", handleRoot);
  server.begin();
}

void loop() {
  server.handleClient();

  bool pir = digitalRead(PIR_PIN);
  if (pir == HIGH && lastPir == LOW && millis() - lastEvent > QUIET_MS) {
    recordEvent();
  }
  lastPir = pir;

  digitalWrite(LED_PIN, millis() < lampUntil ? HIGH : LOW);
  delay(20);
}
