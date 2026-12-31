// Pot bar on the LED matrix: the pot on A0 fills columns from the left. A web page shows the percent.
#include <WiFiS3.h>
#include <string.h>
#include "Arduino_LED_Matrix.h"

const char WIFI_SSID[] = "YOUR_NETWORK";
const char WIFI_PASS[] = "YOUR_PASSWORD";
const byte POT_PIN = A0;

ArduinoLEDMatrix matrix;
WiFiServer server(80);
uint8_t frame[8][12];
int percent = 0;

void drawBar(int columnsLit) {
  memset(frame, 0, sizeof(frame));
  for (byte r = 0; r < 8; r++) {
    for (byte c = 0; c < columnsLit; c++) frame[r][c] = 1;
  }
  matrix.renderBitmap(frame, 8, 12);
}

void sendPage(WiFiClient &client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width'>");
  client.println("<title>Pot</title></head><body style='font-family:sans-serif;text-align:center'>");
  client.print("<h1>Pot is at ");
  client.print(percent);
  client.println("%</h1><p>Reload the page for a new reading.</p></body></html>");
}

void setup() {
  Serial.begin(115200);
  matrix.begin();
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  Serial.print("Open http://");
  Serial.println(WiFi.localIP());
  server.begin();
}

void loop() {
  percent = map(analogRead(POT_PIN), 0, 1023, 0, 100);
  drawBar(map(percent, 0, 100, 0, 12));

  WiFiClient client = server.available();
  if (client) {
    client.readStringUntil('\r');
    sendPage(client);
    delay(1);
    client.stop();
  }
  delay(50);
}
