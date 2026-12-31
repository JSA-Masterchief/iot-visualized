// RGB LED colour from a web colour picker. The form sends ?c=%23RRGGBB; the sketch sets three PWM pins.
// The RGB LED is common cathode: high PWM means that colour is on.
#include <WiFiS3.h>

const char WIFI_SSID[] = "YOUR_NETWORK";
const char WIFI_PASS[] = "YOUR_PASSWORD";
const byte R_PIN = 9;
const byte G_PIN = 10;
const byte B_PIN = 11;
const float RED_SCALE = 1.0;      // lower if red looks too strong

WiFiServer server(80);
byte r = 255, g = 136, b = 0;

int hexValue(char c) {
  if (c >= '0' && c <= '9') return c - '0';
  if (c >= 'a' && c <= 'f') return c - 'a' + 10;
  if (c >= 'A' && c <= 'F') return c - 'A' + 10;
  return 0;
}

void setColour(byte rr, byte gg, byte bb) {
  r = rr; g = gg; b = bb;
  analogWrite(R_PIN, (int)(r * RED_SCALE));
  analogWrite(G_PIN, g);
  analogWrite(B_PIN, b);
}

void sendPage(WiFiClient &client) {
  char hex[8];
  sprintf(hex, "#%02x%02x%02x", r, g, b);
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width'>");
  client.println("<title>RGB</title></head><body style='font-family:sans-serif;text-align:center'>");
  client.println("<h1>RGB LED</h1><form method='get'>");
  client.print("<input type='color' name='c' value='");
  client.print(hex);
  client.println("' style='width:140px;height:70px'><br><br>");
  client.println("<input type='submit' value='Set colour'></form></body></html>");
}

void setup() {
  pinMode(R_PIN, OUTPUT);
  pinMode(G_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  setColour(r, g, b);
  Serial.begin(115200);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  Serial.print("Open http://");
  Serial.println(WiFi.localIP());
  server.begin();
}

void loop() {
  WiFiClient client = server.available();
  if (!client) return;
  String req = client.readStringUntil('\r');
  int at = req.indexOf("c=%23");
  if (at >= 0 && req.length() >= (unsigned)(at + 11)) {
    String h = req.substring(at + 5, at + 11);
    setColour(hexValue(h[0]) * 16 + hexValue(h[1]),
              hexValue(h[2]) * 16 + hexValue(h[3]),
              hexValue(h[4]) * 16 + hexValue(h[5]));
  }
  sendPage(client);
  delay(1);
  client.stop();
}
