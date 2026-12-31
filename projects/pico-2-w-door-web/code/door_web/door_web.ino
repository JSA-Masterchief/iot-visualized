// Door and motion status on a Pico 2 W. The web page lives on the Pico's Wi-Fi.
// Door reed on GP14 (LOW = closed), PIR on GP15, BME280 on I2C0 (GP4, GP5),
// siren on GP16, status LED on GP17. /arm and /disarm change the alarm.
#include <WiFi.h>
#include <Wire.h>
#include <Adafruit_BME280.h>

const char* WIFI_SSID = "your-network";
const char* WIFI_PASS = "your-password";

const int DOOR_PIN = 14;
const int PIR_PIN = 15;
const int SIREN_PIN = 16;
const int STATUS_LED = 17;

Adafruit_BME280 bme;
WiFiServer server(80);
bool armed = false;
bool alarmOn = false;
unsigned long openCount = 0;
bool lastDoorOpen = false;
bool bmeOK = false;

void setup() {
  pinMode(DOOR_PIN, INPUT_PULLUP);
  pinMode(PIR_PIN, INPUT);
  pinMode(SIREN_PIN, OUTPUT);
  pinMode(STATUS_LED, OUTPUT);
  digitalWrite(SIREN_PIN, LOW);
  digitalWrite(STATUS_LED, LOW);
  Serial.begin(115200);

  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  bmeOK = bme.begin(0x76) || bme.begin(0x77);
  if (!bmeOK) Serial.println("No BME280: the page will show no climate.");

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

void sendPage(WiFiClient& client, const char* path) {
  bool doorOpen = digitalRead(DOOR_PIN) == HIGH;
  bool motion = digitalRead(PIR_PIN) == HIGH;
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!doctype html><html><head><meta name='viewport' content='width=device-width'>");
  client.println("<title>Shed status</title></head><body style='font-family:sans-serif;margin:16px'>");
  client.println("<h2>Shed status</h2>");
  client.print("<p>Door: <b>"); client.print(doorOpen ? "OPEN" : "closed"); client.println("</b></p>");
  client.print("<p>Motion: <b>"); client.print(motion ? "yes" : "none"); client.println("</b></p>");
  client.print("<p>Alarm: <b>"); client.print(alarmOn ? "ALARM" : (armed ? "armed" : "off")); client.println("</b></p>");
  client.print("<p>Door openings: "); client.print(openCount); client.println("</p>");
  if (bmeOK) {
    client.print("<p>Temperature: "); client.print(bme.readTemperature(), 1); client.println(" C</p>");
    client.print("<p>Humidity: "); client.print(bme.readHumidity(), 0); client.println(" %</p>");
  }
  client.println("<p><a href='/arm'>Arm</a> &middot; <a href='/disarm'>Disarm</a> &middot; <a href='/'>Refresh</a></p>");
  client.println("</body></html>");
  (void)path;
}

void handleClient() {
  WiFiClient client = server.available();
  if (!client) return;
  String line = client.readStringUntil('\n');
  while (client.available()) {
    String h = client.readStringUntil('\n');
    if (h == "\r" || h.length() <= 1) break;
  }
  if (line.indexOf("/arm") >= 0) { armed = true; alarmOn = false; }
  if (line.indexOf("/disarm") >= 0) { armed = false; alarmOn = false; }
  sendPage(client, line.c_str());
  delay(5);
  client.stop();
}

void loop() {
  bool doorOpen = digitalRead(DOOR_PIN) == HIGH;
  if (doorOpen && !lastDoorOpen) openCount++;
  lastDoorOpen = doorOpen;

  if (armed && doorOpen) alarmOn = true;
  digitalWrite(SIREN_PIN, alarmOn ? HIGH : LOW);
  digitalWrite(STATUS_LED, armed ? HIGH : LOW);

  handleClient();
  delay(20);
}
