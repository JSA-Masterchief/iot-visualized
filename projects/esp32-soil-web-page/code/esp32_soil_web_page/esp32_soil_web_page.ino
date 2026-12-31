// Soil moisture web page on an ESP32 DevKitM-1.
// Capacitive soil sensor SIG on GPIO36 (input only). LED on GPIO25.
// Higher raw values mean drier soil for this kind of sensor.

#include <WiFi.h>
#include <WebServer.h>

const char *WIFI_SSID = "your-network";
const char *WIFI_PASS = "your-password";

const int SOIL_PIN = 36;
const int LED_PIN = 25;
const int DRY_RAW = 2600;        // raw reading in air (calibrate)
const int WET_RAW = 1300;        // raw reading in water (calibrate)
const int DRY_PERCENT = 30;

WebServer server(80);
int percent = 0;
int raw = 0;
unsigned long lastRead = 0;

int readPercent() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(SOIL_PIN);
  raw = sum / 16;
  return constrain(map(raw, DRY_RAW, WET_RAW, 0, 100), 0, 100);
}

void handleRoot() {
  String page = "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  page += "<meta http-equiv='refresh' content='5'><title>Soil</title></head>";
  page += "<body style='font-family:sans-serif;font-size:24px;padding:16px'>";
  page += "<h2>Plant soil</h2>";
  page += "<p>Moisture: " + String(percent) + " %</p>";
  page += "<p>";
  page += percent < DRY_PERCENT ? "Water me" : "Fine for now";
  page += "</p><p style='color:#777;font-size:16px'>raw " + String(raw) + "</p>";
  page += "</body></html>";
  server.send(200, "text/html", page);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  analogReadResolution(12);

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
  if (millis() - lastRead > 1000) {
    lastRead = millis();
    percent = readPercent();
    digitalWrite(LED_PIN, percent < DRY_PERCENT ? HIGH : LOW);
    Serial.printf("raw=%d moisture=%d%%\n", raw, percent);
  }
  delay(10);
}
