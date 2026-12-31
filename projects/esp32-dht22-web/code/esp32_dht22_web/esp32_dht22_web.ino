// DHT22 humidity page on a DFRobot FireBeetle ESP32.
// DHT22 DATA on D2 (GPIO25) with a 10 kOhm pull-up to 3V3. LED on D3 (GPIO26).

#include <WiFi.h>
#include <WebServer.h>
#include <DHT.h>

const char *WIFI_SSID = "your-network";
const char *WIFI_PASS = "your-password";
const int DHT_PIN = 25;
const int LED_PIN = 26;
const float DAMP_RH = 70.0;

DHT dht(DHT_PIN, DHT22);
WebServer server(80);
float tempC = NAN;
float humidity = NAN;
unsigned long lastRead = 0;

void handleRoot() {
  String page = "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  page += "<meta http-equiv='refresh' content='10'><title>DHT22</title></head>";
  page += "<body style='font-family:sans-serif;font-size:22px;padding:16px'>";
  page += "<h2>Room air</h2>";
  page += "<p>Temperature: " + String(tempC, 1) + " C</p>";
  page += "<p>Humidity: " + String(humidity, 0) + " %</p>";
  page += "</body></html>";
  server.send(200, "text/html", page);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  dht.begin();

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 15000) delay(300);
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("Open http://");
    Serial.println(WiFi.localIP());
  }
  server.on("/", handleRoot);
  server.begin();
}

void loop() {
  server.handleClient();

  if (millis() - lastRead >= 5000) {
    lastRead = millis();
    float h = dht.readHumidity();
    float t = dht.readTemperature();
    if (!isnan(h) && !isnan(t)) {
      humidity = h;
      tempC = t;
    } else {
      Serial.println("DHT22 read failed");
    }
    digitalWrite(LED_PIN, humidity > DAMP_RH ? HIGH : LOW);
    Serial.printf("%.1f C  %.0f %%\n", tempC, humidity);
  }
  delay(10);
}
