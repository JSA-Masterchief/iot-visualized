// Water tank level on a web page, Raspberry Pi Pico W.
// Wiring: VL53L0X VIN -> 3V3, GND -> GND_3, SDA -> GP4, SCL -> GP5
//         LED anode through 220 Ohm -> GP15, cathode -> GND_8 (on below LOW_PERCENT)
// Set WIFI_SSID and WIFI_PASS to your network before you upload.

#include <WiFi.h>
#include <Wire.h>
#include <Adafruit_VL53L0X.h>

const char* WIFI_SSID = "YOUR_WIFI_NAME";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";

const int LAMP_PIN = 15;
const int TANK_FULL_MM = 50;      // sensor-to-water distance when the tank is full (measure it)
const int TANK_EMPTY_MM = 300;    // sensor-to-water distance when the tank is empty (measure it)
const int LOW_PERCENT = 20;
const unsigned long READ_EVERY_MS = 1000;

Adafruit_VL53L0X sensor;
WiFiServer server(80);
int distanceMm = -1;              // -1 = no valid reading
int percent = 0;
unsigned long lastRead = 0;

// Turn a distance into a fill percentage, clamped to 0..100.
int percentFromDistance(int mm) {
  long span = TANK_EMPTY_MM - TANK_FULL_MM;
  long filled = TANK_EMPTY_MM - mm;
  long pct = filled * 100 / span;
  if (pct < 0) pct = 0;
  if (pct > 100) pct = 100;
  return (int)pct;
}

void readSensor() {
  VL53L0X_RangingMeasurementData_t measure;
  sensor.rangingTest(&measure, false);
  if (measure.RangeStatus != 4) {       // status 4 means out of range
    distanceMm = measure.RangeMilliMeter;
    percent = percentFromDistance(distanceMm);
  } else {
    distanceMm = -1;
  }
}

void sendPage(WiFiClient &client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>");
  client.println("<meta http-equiv='refresh' content='5'><title>Tank level</title>");
  client.println("<style>body{font-family:sans-serif;margin:16px;background:#f6f8fa;color:#1f2328}");
  client.println(".bar{height:36px;border-radius:8px;background:#d0d7de;overflow:hidden}");
  client.println(".fill{height:100%;background:#2f81f7}.low{background:#cf222e}</style></head><body>");
  client.println("<h2>Water tank</h2>");
  client.print("<p><b>");
  client.print(percent);
  client.println("% full</b></p>");
  client.print("<div class='bar'><div class='fill ");
  client.print(percent < LOW_PERCENT ? "low" : "");
  client.print("' style='width:");
  client.print(percent);
  client.println("%'></div></div>");
  client.print("<p>Distance: ");
  if (distanceMm < 0) {
    client.print("no reading");
  } else {
    client.print(distanceMm);
    client.print(" mm");
  }
  client.println("</p>");
  client.print("<p>Low-level LED: ");
  client.print(percent < LOW_PERCENT ? "on" : "off");
  client.println("</p></body></html>");
}

void serveClients() {
  WiFiClient client = server.available();
  if (!client) {
    return;
  }
  // Read the request headers and ignore them: every path gets the same page.
  while (client.connected() && client.available()) {
    String line = client.readStringUntil('\n');
    if (line.length() <= 1) {
      break;
    }
  }
  sendPage(client);
  client.stop();
}

void setup() {
  pinMode(LAMP_PIN, OUTPUT);
  Serial.begin(115200);
  Wire.begin();
  if (!sensor.begin()) {
    Serial.println("VL53L0X not found: check SDA on GP4 and SCL on GP5");
  }

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  int tries = 0;
  while (WiFi.status() != WL_CONNECTED && tries < 60) {
    delay(500);
    Serial.print(".");
    tries++;
  }
  Serial.println();
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("open http://");
    Serial.print(WiFi.localIP());
    Serial.println("/ in a browser");
    server.begin();
  } else {
    Serial.println("Wi-Fi not connected: check WIFI_SSID and WIFI_PASS, then reset the board");
  }
}

void loop() {
  unsigned long now = millis();
  if (now - lastRead >= READ_EVERY_MS) {
    lastRead = now;
    readSensor();
    digitalWrite(LAMP_PIN, (distanceMm >= 0 && percent < LOW_PERCENT) ? HIGH : LOW);
    Serial.print("distance ");
    Serial.print(distanceMm);
    Serial.print(" mm  level ");
    Serial.print(percent);
    Serial.println("%");
  }
  if (WiFi.status() == WL_CONNECTED) {
    serveClients();
  }
}
