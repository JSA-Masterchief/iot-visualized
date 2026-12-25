// BME280 web dashboard: the ESP32 reads a BME280 every two seconds and serves the latest readings
// as a web page that reloads every five seconds.
// Wiring: BME280 VIN to 3V3, GND to GND, SCK to GPIO22, SDI to GPIO21. SDO left open (address 0x77).
#include <Wire.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Adafruit_BME280.h>

const char* WIFI_SSID = "your-wifi";
const char* WIFI_PASS = "your-password";
const float SEA_LEVEL_HPA = 1013.25;   // replace with today's local sea-level pressure

Adafruit_BME280 bme;
WebServer server(80);
float tempC = 0, humidity = 0, pressureHpa = 0;
unsigned long lastRead = 0;

void readSensor() {
  tempC = bme.readTemperature();
  humidity = bme.readHumidity();
  pressureHpa = bme.readPressure() / 100.0F;
}

String page() {
  String s = "<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  s += "<meta http-equiv='refresh' content='5'><title>Weather</title></head>";
  s += "<body style='font-family:sans-serif;text-align:center;margin-top:2em'>";
  s += "<h1>Weather</h1>";
  s += "<p style='font-size:1.6em'>Temperature: " + String(tempC, 1) + " C</p>";
  s += "<p style='font-size:1.6em'>Humidity: " + String(humidity, 0) + " %</p>";
  s += "<p style='font-size:1.6em'>Pressure: " + String(pressureHpa, 1) + " hPa</p>";
  s += "<p style='font-size:1.1em'>Altitude: " + String(bme.readAltitude(SEA_LEVEL_HPA), 0) + " m</p>";
  s += "</body></html>";
  return s;
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!bme.begin(0x77)) {
    Serial.println("No BME280 found. Check SDA 21, SCL 22, 3V3 and GND.");
    while (true) delay(1000);
  }
  readSensor();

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
  server.begin();
}

void loop() {
  server.handleClient();
  if (millis() - lastRead >= 2000) {
    lastRead = millis();
    readSensor();
  }
}
