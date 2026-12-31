// RGB light set from a web page on a Pico W. Common-cathode RGB LED on PWM pins
// GP10 (red), GP11 (green), GP12 (blue). Requests look like /set?r=255&g=0&b=80.
#include <WiFi.h>

const char* WIFI_SSID = "your-network";
const char* WIFI_PASS = "your-password";
const int RED_PIN = 10, GREEN_PIN = 11, BLUE_PIN = 12;

WiFiServer server(80);
int red = 0, green = 0, blue = 0;

int valueAfter(const String& req, const char* key) {
  int at = req.indexOf(key);
  if (at < 0) return -1;
  int v = req.substring(at + strlen(key)).toInt();
  return constrain(v, 0, 255);
}

void sendPage(WiFiClient& client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!doctype html><html><head><meta name='viewport' content='width=device-width'></head>");
  client.println("<body style='font-family:sans-serif;margin:20px'><h2>Pico W colour</h2>");
  client.println("<form method='get' action='/set'>");
  client.print("<p>Red <input type='range' name='r' min='0' max='255' value='"); client.print(red); client.println("'></p>");
  client.print("<p>Green <input type='range' name='g' min='0' max='255' value='"); client.print(green); client.println("'></p>");
  client.print("<p>Blue <input type='range' name='b' min='0' max='255' value='"); client.print(blue); client.println("'></p>");
  client.println("<p><button type='submit'>Set colour</button></p></form></body></html>");
}

void setup() {
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  analogWriteRange(255);
  Serial.begin(115200);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.print("Open http://");
  Serial.print(WiFi.localIP());
  Serial.println("/");
  server.begin();
}

void loop() {
  WiFiClient client = server.available();
  if (!client) return;

  String request = client.readStringUntil('\r');
  while (client.available()) {
    String h = client.readStringUntil('\n');
    if (h.length() <= 1) break;
  }

  if (request.indexOf("/set") >= 0) {
    int r = valueAfter(request, "r="), g = valueAfter(request, "g="), b = valueAfter(request, "b=");
    if (r >= 0) red = r;
    if (g >= 0) green = g;
    if (b >= 0) blue = b;
    analogWrite(RED_PIN, red);
    analogWrite(GREEN_PIN, green);
    analogWrite(BLUE_PIN, blue);
  }
  sendPage(client);
  delay(5);
  client.stop();
}
