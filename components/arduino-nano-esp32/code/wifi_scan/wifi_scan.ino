// Nano ESP32: list nearby Wi-Fi networks.

#include <WiFi.h>

void setup() {
  Serial.begin(115200);
  WiFi.mode(WIFI_STA);
}

void loop() {
  int n = WiFi.scanNetworks();
  for (int i = 0; i < n; i++) {
    Serial.print(WiFi.RSSI(i)); Serial.print(" dBm  "); Serial.println(WiFi.SSID(i));
  }
  Serial.println();
  delay(5000);
}
