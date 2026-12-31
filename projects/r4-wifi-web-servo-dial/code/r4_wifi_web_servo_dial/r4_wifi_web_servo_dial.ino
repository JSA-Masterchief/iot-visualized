// Servo from a web page or a pot. A slider on the web page (?a=angle) or the pot on A0 sets the angle.
// Whichever moved most recently wins.
#include <WiFiS3.h>
#include <Servo.h>

const char WIFI_SSID[] = "YOUR_NETWORK";
const char WIFI_PASS[] = "YOUR_PASSWORD";
const byte SERVO_PIN = 9;
const byte POT_PIN = A0;

WiFiServer server(80);
Servo dial;
int angle = 90;
int potLast = -1;

int angleFromRequest(const String &req, int fallback) {
  int at = req.indexOf("?a=");
  if (at < 0) return fallback;
  int value = req.substring(at + 3).toInt();
  return constrain(value, 0, 180);
}

void sendPage(WiFiClient &client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width'>");
  client.println("<title>Servo</title></head><body style='font-family:sans-serif;text-align:center'>");
  client.print("<h1>Angle ");
  client.print(angle);
  client.println("</h1>");
  client.println("<form method='get'><input type='range' name='a' min='0' max='180' value='");
  client.print(angle);
  client.println("' style='width:80%'><br><input type='submit' value='Set'></form>");
  client.println("</body></html>");
}

void setup() {
  dial.attach(SERVO_PIN);
  dial.write(angle);
  Serial.begin(115200);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  Serial.print("Open http://");
  Serial.println(WiFi.localIP());
  server.begin();
}

void loop() {
  int potNow = map(analogRead(POT_PIN), 0, 1023, 0, 180);
  if (abs(potNow - potLast) >= 2) {          // the pot moved: it wins
    potLast = potNow;
    angle = potNow;
    dial.write(angle);
  }

  WiFiClient client = server.available();
  if (client) {
    String request = client.readStringUntil('\r');
    int next = angleFromRequest(request, angle);
    if (next != angle) {
      angle = next;
      dial.write(angle);
    }
    sendPage(client);
    delay(1);
    client.stop();
  }
  delay(20);
}
