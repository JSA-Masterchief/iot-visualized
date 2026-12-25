// Wi-Fi signal bar on an ESP32-C3: one to three LEDs light as the RSSI rises.
// Wiring: LED anodes to GPIO4, GPIO5 and GPIO7 through 220 Ohm; cathodes to GND.
#include <WiFi.h>

const char* WIFI_SSID = "your-wifi";
const char* WIFI_PASS = "your-password";
const int BAR_PINS[3] = {4, 5, 7};

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 3; i++) {
    pinMode(BAR_PINS[i], OUTPUT);
    digitalWrite(BAR_PINS[i], LOW);
  }
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
}

void loop() {
  int rssi = (WiFi.status() == WL_CONNECTED) ? WiFi.RSSI() : -100;

  // Thresholds are a choice: stronger than -60 dBm lights all three bars.
  int bars = 0;
  if (rssi > -80) bars = 1;
  if (rssi > -70) bars = 2;
  if (rssi > -60) bars = 3;

  for (int i = 0; i < 3; i++) {
    digitalWrite(BAR_PINS[i], i < bars ? HIGH : LOW);
  }

  Serial.print("RSSI ");
  Serial.print(rssi);
  Serial.print(" dBm, bars ");
  Serial.println(bars);
  delay(1000);
}
