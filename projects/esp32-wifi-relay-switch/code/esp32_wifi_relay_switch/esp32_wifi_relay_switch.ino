// Wi-Fi relay switch on an ESP32 DevKitC.
// Relay input on GPIO25 (module VCC on 5 V). Status LED on GPIO26.
// Pages: /on, /off, /toggle, and / for the status page.

#include <WiFi.h>
#include <WebServer.h>

const char *WIFI_SSID = "your-network";
const char *WIFI_PASS = "your-password";

const int RELAY_PIN = 25;
const int LED_PIN = 26;
const int RELAY_ON = HIGH;        // check with your module, see the steps
const int RELAY_OFF = (RELAY_ON == HIGH) ? LOW : HIGH;

WebServer server(80);
bool relayOn = false;

void setRelay(bool on) {
  relayOn = on;
  digitalWrite(RELAY_PIN, on ? RELAY_ON : RELAY_OFF);
  digitalWrite(LED_PIN, on ? HIGH : LOW);
  Serial.println(on ? "Relay ON" : "Relay OFF");
}

void sendPage() {
  String page = "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  page += "<title>Relay</title></head><body style='font-family:sans-serif;font-size:24px;padding:16px'>";
  page += "<h2>Relay is ";
  page += relayOn ? "ON" : "OFF";
  page += "</h2><p><a href='/on'>[ ON ]</a> &nbsp; <a href='/off'>[ OFF ]</a> &nbsp; <a href='/toggle'>[ TOGGLE ]</a></p>";
  page += "</body></html>";
  server.send(200, "text/html", page);
}

void handleOn() { setRelay(true); sendPage(); }
void handleOff() { setRelay(false); sendPage(); }
void handleToggle() { setRelay(!relayOn); sendPage(); }

void setup() {
  Serial.begin(115200);
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  setRelay(false);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 15000) delay(300);
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("Open http://");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("Wi-Fi not connected");
  }
  server.on("/", sendPage);
  server.on("/on", handleOn);
  server.on("/off", handleOff);
  server.on("/toggle", handleToggle);
  server.begin();
}

void loop() {
  server.handleClient();
  delay(10);
}
