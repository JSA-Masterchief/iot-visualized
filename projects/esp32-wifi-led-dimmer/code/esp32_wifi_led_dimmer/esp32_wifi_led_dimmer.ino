// Wi-Fi LED dimmer: a slider on the ESP32's web page sets the PWM duty of an LED on GPIO26.
// Wiring: LED anode to GPIO26 through 220 Ohm, cathode to GND.
#include <WiFi.h>
#include <WebServer.h>

const char* WIFI_SSID = "your-wifi";
const char* WIFI_PASS = "your-password";
const int LED_PIN = 26;
const int PWM_HZ = 5000;

WebServer server(80);
int level = 128;   // 0 to 255

String page() {
  String s = "<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  s += "<title>LED dimmer</title></head>";
  s += "<body style='font-family:sans-serif;text-align:center;margin-top:2em'>";
  s += "<h1 id='v'>Brightness: " + String(level) + "</h1>";
  s += "<input type='range' min='0' max='255' value='" + String(level) + "' style='width:90%' ";
  s += "oninput='document.getElementById(\"v\").innerText=\"Brightness: \"+this.value;";
  s += "fetch(\"/set?level=\"+this.value)'>";
  s += "</body></html>";
  return s;
}

void setup() {
  Serial.begin(115200);
  ledcAttach(LED_PIN, PWM_HZ, 8);   // 8-bit duty, 0 to 255
  ledcWrite(LED_PIN, level);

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
  server.on("/set", []() {
    level = constrain(server.arg("level").toInt(), 0, 255);
    ledcWrite(LED_PIN, level);
    Serial.print("Duty ");
    Serial.println(level);
    server.send(200, "text/plain", "ok");
  });
  server.begin();
}

void loop() {
  server.handleClient();
}
