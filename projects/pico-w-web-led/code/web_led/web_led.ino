// Web page LED switch on a Pico W. The LED is on GP15. Open the Pico's IP address
// in a browser: the ON and OFF links use /on and /off.
#include <WiFi.h>

const char* WIFI_SSID = "your-network";
const char* WIFI_PASS = "your-password";
const int LED_PIN = 15;

WiFiServer server(80);
bool ledOn = false;

void setup() {
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  Serial.begin(115200);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.print("Open http://");
  Serial.print(WiFi.localIP());
  Serial.println("/ in a browser");
  server.begin();
}

void sendPage(WiFiClient& client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!doctype html><html><head><meta name='viewport' content='width=device-width'></head>");
  client.println("<body style='font-family:sans-serif;margin:20px'><h2>Pico W LED</h2>");
  client.print("<p>The LED is <b>");
  client.print(ledOn ? "ON" : "OFF");
  client.println("</b></p>");
  client.println("<p><a href='/on'>ON</a> &nbsp; <a href='/off'>OFF</a></p></body></html>");
}

void loop() {
  WiFiClient client = server.available();
  if (!client) return;

  String request = client.readStringUntil('\r');
  while (client.available()) {
    String h = client.readStringUntil('\n');
    if (h.length() <= 1) break;
  }
  if (request.indexOf("GET /on") >= 0) {
    ledOn = true;
  } else if (request.indexOf("GET /off") >= 0) {
    ledOn = false;
  }
  digitalWrite(LED_PIN, ledOn ? HIGH : LOW);
  sendPage(client);
  delay(5);
  client.stop();
}
