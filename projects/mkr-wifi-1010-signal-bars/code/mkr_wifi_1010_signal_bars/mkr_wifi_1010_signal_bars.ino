// Wi-Fi signal bars on the Arduino MKR WiFi 1010.
// Three LEDs on D2, D3 and D4 light like a phone's signal bars,
// from the RSSI of the network the board has joined.
#include <SPI.h>
#include <WiFiNINA.h>

char ssid[] = "YOUR_WIFI_NAME";
char pass[] = "YOUR_WIFI_PASSWORD";

const int BARS[3] = {2, 3, 4};
unsigned long lastRead = 0;

void showBars(int count) {
  for (int i = 0; i < 3; i++) {
    digitalWrite(BARS[i], i < count ? HIGH : LOW);
  }
}

void connectWifi() {
  while (WiFi.status() != WL_CONNECTED) {
    showBars(0);
    digitalWrite(BARS[0], HIGH);     // first LED blinks while joining
    delay(250);
    digitalWrite(BARS[0], LOW);
    delay(250);
    Serial.println("joining Wi-Fi...");
    WiFi.begin(ssid, pass);
  }
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 3; i++) {
    pinMode(BARS[i], OUTPUT);
  }
  connectWifi();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    connectWifi();
  }

  if (millis() - lastRead >= 2000) {
    lastRead = millis();
    long rssi = WiFi.RSSI();

    int count = 0;
    if (rssi >= -55) count = 3;
    else if (rssi >= -67) count = 2;
    else if (rssi >= -75) count = 1;

    showBars(count);
    Serial.print("RSSI ");
    Serial.print(rssi);
    Serial.print(" dBm, bars ");
    Serial.println(count);
  }
}
