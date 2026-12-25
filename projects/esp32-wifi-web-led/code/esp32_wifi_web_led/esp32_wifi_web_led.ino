// Wi-Fi web LED: a web page served by the ESP32 switches an LED on GPIO26.
// Wiring: LED anode to GPIO26 through 220 Ohm, cathode to GND.
#include <WiFi.h>
#include <WebServer.h>

const char* WIFI_SSID = "your-wifi";
const char* WIFI_PASS = "your-password";
const int LED_PIN = 26;

WebServer server(80);
bool ledOn = false;

void setLed(bool on) {
  ledOn = on;
  digitalWrite(LED_PIN, on ? HIGH : LOW);
}

String page() {
  String s = "<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  s += "<title>ESP32 LED</title></head>";
  s += "<body style='font-family:sans-serif;text-align:center;margin-top:3em'>";
  s += "<h1>LED is ";
  s += ledOn ? "ON" : "OFF";
  s += "</h1><p>";
  s += "<a href='/on'><button style='font-size:2em;padding:0.4em 1em'>On</button></a> ";
  s += "<a href='/off'><button style='font-size:2em;padding:0.4em 1em'>Off</button></a>";
  s += "</p></body></html>";
  return s;
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  setLed(false);

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("Connecting");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.print("Open http://");
  Serial.println(WiFi.localIP());

  server.on("/", []() { server.send(200, "text/html", page()); });
  server.on("/on", []() {
    setLed(true);
    server.sendHeader("Location", "/");
    server.send(303);
  });
  server.on("/off", []() {
    setLed(false);
    server.sendHeader("Location", "/");
    server.send(303);
  });
  server.begin();
}

void loop() {
  server.handleClient();
}
