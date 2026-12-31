// Motion alerts: an HC-SR501 on D2 triggers the matrix exclamation mark, a Grove buzzer on D3 chirps,
// and a web page counts the alerts. QUIET_MS stops repeats from one long visit.
#include <WiFiS3.h>
#include <string.h>
#include "Arduino_LED_Matrix.h"

const char WIFI_SSID[] = "YOUR_NETWORK";
const char WIFI_PASS[] = "YOUR_PASSWORD";
const byte PIR_PIN = 2;
const byte BUZZ_PIN = 3;
const unsigned long QUIET_MS = 5000;

ArduinoLEDMatrix matrix;
WiFiServer server(80);
unsigned long alerts = 0;
unsigned long lastAlert = 0;
unsigned long lastMotion = 0;
int lastPir = LOW;
bool alarmShown = false;
uint8_t bang[8][12];

void setBang() {
  memset(bang, 0, sizeof(bang));
  for (byte r = 1; r <= 5; r++) bang[r][5] = 1;   // the bar
  bang[7][5] = 1;                                  // the dot
}

void sendPage(WiFiClient &client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width'>");
  client.println("<meta http-equiv='refresh' content='5'><title>Motion</title></head>");
  client.println("<body style='font-family:sans-serif;text-align:center'><h1>Motion alerts</h1>");
  client.print("<p>Alerts so far: <b>");
  client.print(alerts);
  client.println("</b></p>");
  client.print("<p>Last alert: ");
  if (alerts == 0) {
    client.print("none");
  } else {
    client.print((millis() - lastAlert) / 1000);
    client.print(" s ago");
  }
  client.println("</p></body></html>");
}

void setup() {
  pinMode(PIR_PIN, INPUT);
  pinMode(BUZZ_PIN, OUTPUT);
  matrix.begin();
  setBang();
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  Serial.begin(115200);
  Serial.print("Open http://");
  Serial.println(WiFi.localIP());
  server.begin();
}

void loop() {
  int pir = digitalRead(PIR_PIN);
  if (lastPir == LOW && pir == HIGH) {
    if (lastMotion == 0 || millis() - lastMotion > QUIET_MS) {
      alerts++;
      lastAlert = millis();
      alarmShown = true;
      matrix.renderBitmap(bang, 8, 12);
      tone(BUZZ_PIN, 2300, 150);
    }
    lastMotion = millis();
  }
  lastPir = pir;

  if (alarmShown && millis() - lastAlert > 2000) {
    matrix.clear();          // blank the matrix again after 2 s
    alarmShown = false;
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
