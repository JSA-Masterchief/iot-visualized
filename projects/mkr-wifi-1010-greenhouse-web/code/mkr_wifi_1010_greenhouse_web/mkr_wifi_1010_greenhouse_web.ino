// Greenhouse watering station on the Arduino MKR WiFi 1010.
// An SHT31 reads air temperature and humidity. A capacitive soil probe
// reads moisture on A1. When the soil is drier than the threshold set by
// the pot on A2, the pump LED (standing in for a pump relay) runs for ten
// seconds, then the station waits one minute. A web page shows the
// readings and has a WATER button.
#include <SPI.h>
#include <WiFiNINA.h>
#include <Wire.h>
#include <Adafruit_SHT31.h>

char ssid[] = "YOUR_WIFI_NAME";
char pass[] = "YOUR_WIFI_PASSWORD";

const int SOIL_PIN = A1;
const int LIMIT_PIN = A2;
const int PUMP_PIN = 5;
const int BUZZER_PIN = 4;
const int WATER_BUTTON = 7;

const int SOIL_DRY_RAW = 520;      // calibrate: reading in dry air
const int SOIL_WET_RAW = 260;      // calibrate: reading in a glass of water
const float TEMP_ALARM_C = 30.0;

const unsigned long WATER_MS = 10000;
const unsigned long COOLDOWN_MS = 60000;
const unsigned long SENSE_MS = 2000;

enum WaterState { IDLE, WATERING, COOLDOWN };
WaterState state = IDLE;
unsigned long stateStart = 0;
unsigned long lastSense = 0;
unsigned long lastBeep = 0;
unsigned long lastPrint = 0;

Adafruit_SHT31 sht = Adafruit_SHT31();
WiFiServer server(80);

bool sensorOk = false;
float airTemp = 0;
float airHum = 0;
int soilPct = 0;
int limitPct = 40;
bool webRequest = false;
bool lastButton = HIGH;

int readSoilPercent() {
  long sum = 0;
  for (int i = 0; i < 8; i++) {
    sum += analogRead(SOIL_PIN);
    delay(5);
  }
  int raw = sum / 8;
  return constrain(map(raw, SOIL_DRY_RAW, SOIL_WET_RAW, 0, 100), 0, 100);
}

void senseAll() {
  airTemp = sht.readTemperature();
  airHum = sht.readHumidity();
  sensorOk = !isnan(airTemp) && !isnan(airHum);
  soilPct = readSoilPercent();
  limitPct = map(analogRead(LIMIT_PIN), 0, 1023, 10, 80);
}

const char* stateName() {
  if (state == WATERING) return "WATERING";
  if (state == COOLDOWN) return "WAITING";
  return "IDLE";
}

void startWatering() {
  state = WATERING;
  stateStart = millis();
  digitalWrite(PUMP_PIN, HIGH);
  Serial.println("watering for 10 s");
}

void updateStateMachine() {
  unsigned long now = millis();
  if (state == WATERING && now - stateStart >= WATER_MS) {
    digitalWrite(PUMP_PIN, LOW);
    state = COOLDOWN;
    stateStart = now;
    Serial.println("pump off, waiting 60 s");
  } else if (state == COOLDOWN && now - stateStart >= COOLDOWN_MS) {
    state = IDLE;
  } else if (state == IDLE) {
    bool dry = sensorOk && soilPct < limitPct;
    if (webRequest || dry) {
      startWatering();
    }
  }
  webRequest = false;
}

void checkAlarm() {
  unsigned long now = millis();
  if (sensorOk && airTemp > TEMP_ALARM_C && now - lastBeep >= 5000) {
    lastBeep = now;
    tone(BUZZER_PIN, 2000, 200);
  }
}

void sendPage(WiFiClient &client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><head><meta http-equiv='refresh' content='3'></head>");
  client.println("<body style='font-family:sans-serif'><h2>Greenhouse</h2>");
  if (sensorOk) {
    client.print("<p>Air: "); client.print(airTemp, 1);
    client.print(" C, "); client.print(airHum, 0); client.println(" % RH</p>");
  } else {
    client.println("<p>Air sensor not found</p>");
  }
  client.print("<p>Soil: "); client.print(soilPct);
  client.print(" %, threshold "); client.print(limitPct); client.println(" %</p>");
  client.print("<p>State: "); client.print(stateName()); client.println("</p>");
  client.println("<p><a href='/water'><button>WATER</button></a></p>");
  client.println("</body></html>");
}

void setup() {
  Serial.begin(115200);
  pinMode(PUMP_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(WATER_BUTTON, INPUT_PULLUP);
  Wire.begin();
  sensorOk = sht.begin(0x44);

  while (WiFi.begin(ssid, pass) != WL_CONNECTED) {
    Serial.println("joining Wi-Fi...");
    delay(3000);
  }
  Serial.print("open http://");
  Serial.println(WiFi.localIP());
  server.begin();
}

void loop() {
  bool button = digitalRead(WATER_BUTTON);
  if (button == LOW && lastButton == HIGH) {
    webRequest = true;
    delay(30);
  }
  lastButton = button;

  if (millis() - lastSense >= SENSE_MS) {
    lastSense = millis();
    senseAll();
  }

  updateStateMachine();
  checkAlarm();

  if (millis() - lastPrint >= 5000) {
    lastPrint = millis();
    Serial.print("soil ");
    Serial.print(soilPct);
    Serial.print(" %  limit ");
    Serial.print(limitPct);
    Serial.print(" %  state ");
    Serial.println(stateName());
  }

  WiFiClient client = server.available();
  if (client) {
    String line = "";
    while (client.connected() && client.available()) {
      char c = client.read();
      if (c == '\n') break;
      line += c;
    }
    if (line.indexOf("GET /water") >= 0) {
      webRequest = true;
    }
    sendPage(client);
    delay(1);
    client.stop();
  }
}
