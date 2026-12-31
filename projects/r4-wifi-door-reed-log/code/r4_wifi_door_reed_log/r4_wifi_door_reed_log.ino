// Door log: a reed switch on D2 records each opening. The web page lists the last ten events
// (seconds since boot). The buzzer on D3 chirps if the door stays open past OPEN_ALARM_MS.
#include <WiFiS3.h>

const char WIFI_SSID[] = "YOUR_NETWORK";
const char WIFI_PASS[] = "YOUR_PASSWORD";
const byte REED_PIN = 2;
const byte BUZZ_PIN = 3;
const byte LED_PIN = 4;
const int MAGNET_NEAR = LOW;               // the level with the magnet close
const unsigned long OPEN_ALARM_MS = 30000UL;

WiFiServer server(80);
const int LOG_SIZE = 10;
unsigned long logTimes[LOG_SIZE];
int logCount = 0;
int logNext = 0;
unsigned long openedAt = 0;
bool isOpen = false;
unsigned long lastChirp = 0;

void sendPage(WiFiClient &client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width'>");
  client.println("<meta http-equiv='refresh' content='5'><title>Door</title></head>");
  client.println("<body style='font-family:sans-serif;margin:24px'><h1>Door log</h1>");
  client.print("<p>Door is <b>");
  client.print(isOpen ? "OPEN" : "closed");
  client.println("</b></p><ol>");
  for (int i = 0; i < logCount; i++) {
    int idx = (logNext - 1 - i + LOG_SIZE) % LOG_SIZE;
    client.print("<li>opened at ");
    client.print(logTimes[idx] / 1000);
    client.println(" s after start</li>");
  }
  client.println("</ol></body></html>");
}

void setup() {
  pinMode(REED_PIN, INPUT_PULLUP);
  pinMode(BUZZ_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(115200);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  Serial.print("Open http://");
  Serial.println(WiFi.localIP());
  server.begin();
}

void loop() {
  bool nowOpen = digitalRead(REED_PIN) != MAGNET_NEAR;
  if (nowOpen && !isOpen) {
    isOpen = true;
    openedAt = millis();
    logTimes[logNext] = millis();
    logNext = (logNext + 1) % LOG_SIZE;
    if (logCount < LOG_SIZE) logCount++;
  } else if (!nowOpen && isOpen) {
    isOpen = false;
  }
  digitalWrite(LED_PIN, isOpen ? HIGH : LOW);

  if (isOpen && millis() - openedAt > OPEN_ALARM_MS && millis() - lastChirp > 3000) {
    tone(BUZZ_PIN, 2000, 200);
    lastChirp = millis();
  }

  WiFiClient client = server.available();
  if (client) {
    client.readStringUntil('\r');
    sendPage(client);
    delay(1);
    client.stop();
  }
  delay(20);
}
