// Daily watering timer: a PCF8523 clock runs the relay at 07:00 and 19:00 for 5 seconds each day.
// Wiring: PCF8523 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (coin cell in its holder)
//         relay VCC -> 5V, GND -> GND_2, D -> D7 (load on COM and NO)
//         status LED anode -> D8 through 220 Ohm, cathode -> GND_2
// Libraries: "RTClib"

#include <Wire.h>
#include <RTClib.h>

RTC_PCF8523 rtc;
const int RELAY_PIN = 7;
const int LED_PIN = 8;
const int RUN_HOURS[2] = {7, 19};    // 07:00 and 19:00
const unsigned long RUN_MS = 5000;   // run for 5 seconds
int lastRunHour = -1;

void runRelay() {
  digitalWrite(RELAY_PIN, HIGH);     // assumes HIGH turns the relay on (see the steps)
  digitalWrite(LED_PIN, HIGH);
  delay(RUN_MS);
  digitalWrite(RELAY_PIN, LOW);
  digitalWrite(LED_PIN, LOW);
}

void setup() {
  Serial.begin(9600);
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  if (!rtc.begin()) {
    Serial.println("PCF8523 not found: check wiring");
    while (true) {}
  }
  if (!rtc.initialized() || rtc.lostPower()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  }
}

void loop() {
  DateTime now = rtc.now();
  Serial.println(now.timestamp());

  for (int i = 0; i < 2; i++) {
    if (now.hour() == RUN_HOURS[i] && now.minute() == 0 && now.hour() != lastRunHour) {
      lastRunHour = now.hour();
      runRelay();
    }
  }
  delay(10000);
}
