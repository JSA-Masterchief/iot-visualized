// Web LED: the board serves a page on your Wi-Fi network with On, Off and Toggle links.
// The push button on D2 toggles the LED as well. Set WIFI_SSID and WIFI_PASS first.
#include <WiFiS3.h>

const char WIFI_SSID[] = "YOUR_NETWORK";
const char WIFI_PASS[] = "YOUR_PASSWORD";
const byte LED_PIN = 8;
const byte BTN = 2;

WiFiServer server(80);
bool ledOn = false;
int lastBtn = HIGH;

void setLed(bool on) {
  ledOn = on;
  digitalWrite(LED_PIN, on ? HIGH : LOW);
}

void sendPage(WiFiClient &client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width'>");
  client.println("<title>Web LED</title></head><body style='font-family:sans-serif;text-align:center'>");
  client.print("<h1>LED is ");
  client.print(ledOn ? "ON" : "OFF");
  client.println("</h1>");
  client.println("<p><a href='/on'>On</a> &nbsp; <a href='/off'>Off</a> &nbsp; <a href='/toggle'>Toggle</a></p>");
  client.println("</body></html>");
}

void setup() {
  pinMode(LED_PIN, OUTPUT);
  pinMode(BTN, INPUT_PULLUP);
  Serial.begin(115200);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.print("\nOpen http://");
  Serial.println(WiFi.localIP());
  server.begin();
}

void loop() {
  int b = digitalRead(BTN);
  if (lastBtn == HIGH && b == LOW) {
    setLed(!ledOn);
    delay(200);
  }
  lastBtn = b;

  WiFiClient client = server.available();
  if (!client) return;
  String request = client.readStringUntil('\r');   // the first line: GET /path HTTP/1.1
  if (request.indexOf("GET /on") >= 0) setLed(true);
  else if (request.indexOf("GET /off") >= 0) setLed(false);
  else if (request.indexOf("GET /toggle") >= 0) setLed(!ledOn);
  sendPage(client);
  delay(1);
  client.stop();
}
