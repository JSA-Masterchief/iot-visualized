// Network-in-range LED on an ESP32-C6: scan for Wi-Fi networks and light the LED on GPIO19
// while a network named TARGET_SSID is in range.
// Wiring: LED anode to GPIO19 through 220 Ohm, cathode to GND.
#include <WiFi.h>

const char* TARGET_SSID = "your-wifi";
const int LED_PIN = 19;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
}

void loop() {
  int found = WiFi.scanNetworks();
  if (found < 0) found = 0;

  bool inRange = false;
  int bestRssi = -127;
  for (int i = 0; i < found; i++) {
    if (WiFi.SSID(i) == TARGET_SSID) {
      inRange = true;
      if (WiFi.RSSI(i) > bestRssi) bestRssi = WiFi.RSSI(i);
    }
  }
  WiFi.scanDelete();

  digitalWrite(LED_PIN, inRange ? HIGH : LOW);
  Serial.print("Networks found: ");
  Serial.print(found);
  if (inRange) {
    Serial.print(", ");
    Serial.print(TARGET_SSID);
    Serial.print(" at ");
    Serial.print(bestRssi);
    Serial.println(" dBm");
  } else {
    Serial.println(", target not in range");
  }
  delay(5000);
}
