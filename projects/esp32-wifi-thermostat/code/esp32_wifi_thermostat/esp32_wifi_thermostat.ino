// Wi-Fi thermostat on a DFRobot FireBeetle ESP32.
// DS18B20 on D2 (GPIO25) with a 4.7 kOhm pull-up to 3V3.
// Relay input on D7 (GPIO13). UP button on DI (GPIO16), DOWN on LRCK (GPIO17).
// Status LED on DO (GPIO4). OLED on SDA GPIO21 / SCL GPIO22.

#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <Wire.h>
#include <Adafruit_SSD1306.h>

const char *WIFI_SSID = "your-network";
const char *WIFI_PASS = "your-password";

const int PROBE_PIN = 25;
const int RELAY_PIN = 13;
const int UP_PIN = 16;
const int DOWN_PIN = 17;
const int LED_PIN = 4;
const int RELAY_ON = HIGH;        // check with your module, see the steps
const float HYST = 0.5;           // degrees either side of the set point

OneWire oneWire(PROBE_PIN);
DallasTemperature sensors(&oneWire);
WebServer server(80);
Preferences prefs;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

float setpoint = 21.0;
float tempC = 0;
bool heating = false;
bool probeOk = false;
bool lastUp = HIGH, lastDown = HIGH;
unsigned long lastRead = 0;

void setHeat(bool on) {
  heating = on;
  digitalWrite(RELAY_PIN, on ? RELAY_ON : (RELAY_ON == HIGH ? LOW : HIGH));
  digitalWrite(LED_PIN, on ? HIGH : LOW);
}

void changeSetpoint(float delta) {
  setpoint = constrain(setpoint + delta, 10.0, 30.0);
  prefs.putFloat("setpoint", setpoint);
}

void handleRoot() {
  String page = "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  page += "<meta http-equiv='refresh' content='5'><title>Thermostat</title></head>";
  page += "<body style='font-family:sans-serif;font-size:22px;padding:16px'>";
  page += "<h2>Room thermostat</h2>";
  page += "<p>Room: " + String(tempC, 1) + " C</p>";
  page += "<p>Set point: " + String(setpoint, 1) + " C</p>";
  page += "<p>Heater: " + String(heating ? "ON" : "off") + "</p>";
  page += "<p><a href='/down'>[ - 0.5 ]</a> &nbsp; <a href='/up'>[ + 0.5 ]</a></p>";
  page += "</body></html>";
  server.send(200, "text/html", page);
}

void handleUp() { changeSetpoint(0.5); handleRoot(); }
void handleDown() { changeSetpoint(-0.5); handleRoot(); }

void readTemp() {
  sensors.requestTemperatures();
  float t = sensors.getTempCByIndex(0);
  if (t == DEVICE_DISCONNECTED_C) {
    probeOk = false;
    return;
  }
  probeOk = true;
  tempC = t;
  if (tempC < setpoint - HYST) setHeat(true);
  if (tempC > setpoint + HYST) setHeat(false);
}

void drawScreen() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("Room ");
  display.print(probeOk ? String(tempC, 1) : String("--"));
  display.print(" C");
  display.setCursor(0, 11);
  display.print("Set  ");
  display.print(setpoint, 1);
  display.print(" C");
  display.setCursor(0, 22);
  display.print(WiFi.status() == WL_CONNECTED ? WiFi.localIP().toString() : String("no Wi-Fi"));
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  pinMode(UP_PIN, INPUT_PULLUP);
  pinMode(DOWN_PIN, INPUT_PULLUP);
  setHeat(false);

  prefs.begin("thermo", false);
  setpoint = prefs.getFloat("setpoint", 21.0);

  sensors.begin();
  Wire.begin(21, 22);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);

  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("Joining Wi-Fi");
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 15000) {
    delay(300);
    Serial.print(".");
  }
  Serial.println();
  if (WiFi.status() == WL_CONNECTED) {
    Serial.print("Open http://");
    Serial.println(WiFi.localIP());
  }
  server.on("/", handleRoot);
  server.on("/up", handleUp);
  server.on("/down", handleDown);
  server.begin();
}

void loop() {
  server.handleClient();

  bool u = digitalRead(UP_PIN);
  bool d = digitalRead(DOWN_PIN);
  if (lastUp == HIGH && u == LOW) changeSetpoint(0.5);
  if (lastDown == HIGH && d == LOW) changeSetpoint(-0.5);
  lastUp = u;
  lastDown = d;

  if (millis() - lastRead > 2000) {
    lastRead = millis();
    readTemp();
    drawScreen();
    Serial.printf("room=%.1f set=%.1f heater=%s\n", tempC, setpoint, heating ? "on" : "off");
  }
  delay(20);
}
