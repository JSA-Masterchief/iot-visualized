// Servo slider page: a browser slider on the ESP32 sets the angle of an SG90 servo.
// Wiring: servo signal to GPIO25, servo VCC to 5V, servo GND to GND.
#include <WiFi.h>
#include <WebServer.h>

const char* WIFI_SSID = "your-wifi";
const char* WIFI_PASS = "your-password";
const int SERVO_PIN = 25;
const int SERVO_MIN_US = 500;    // pulse width at 0 degrees
const int SERVO_MAX_US = 2400;   // pulse width at 180 degrees

WebServer server(80);
int angle = 90;

void writeAngle(int a) {
  angle = constrain(a, 0, 180);
  long us = SERVO_MIN_US + (long)(SERVO_MAX_US - SERVO_MIN_US) * angle / 180;
  // 50 Hz means a 20000 us frame. With 16-bit resolution, duty = pulse / 20000 * 65535.
  ledcWrite(SERVO_PIN, us * 65535L / 20000L);
}

String page() {
  String s = "<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  s += "<title>Servo</title></head>";
  s += "<body style='font-family:sans-serif;text-align:center;margin-top:2em'>";
  s += "<h1 id='v'>Angle: " + String(angle) + "</h1>";
  s += "<input type='range' min='0' max='180' value='" + String(angle) + "' style='width:90%' ";
  s += "oninput='document.getElementById(\"v\").innerText=\"Angle: \"+this.value;";
  s += "fetch(\"/set?angle=\"+this.value)'>";
  s += "</body></html>";
  return s;
}

void setup() {
  Serial.begin(115200);
  ledcAttach(SERVO_PIN, 50, 16);   // 50 Hz, 16-bit
  writeAngle(90);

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
    writeAngle(server.arg("angle").toInt());
    Serial.print("Angle ");
    Serial.println(angle);
    server.send(200, "text/plain", "ok");
  });
  server.begin();
}

void loop() {
  server.handleClient();
}
