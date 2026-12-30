// Night lamp on a clock: the LED on D9 is on from 22:00 until 06:00.
// Wiring: DS1307 5V -> 5V, GND -> GND_1, SCL -> A5, SDA -> A4 (CR1220 cell in the breakout)
//         LED anode -> D9 through 220 Ohm, cathode -> GND_2
// Libraries: "RTClib"

#include <Wire.h>
#include <RTClib.h>

RTC_DS1307 rtc;
const int LAMP_PIN = 9;
const int LAMP_ON_HOUR = 22;            // 22:00
const int LAMP_OFF_HOUR = 6;            // 06:00

void setup() {
  Serial.begin(9600);
  pinMode(LAMP_PIN, OUTPUT);
  if (!rtc.begin()) {
    Serial.println("DS1307 not found: check wiring");
    while (true) {}
  }
  if (!rtc.isrunning()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  }
}

void loop() {
  DateTime now = rtc.now();
  int h = now.hour();
  // The lamp is on from LAMP_ON_HOUR through midnight, and from midnight until LAMP_OFF_HOUR.
  bool on = (h >= LAMP_ON_HOUR) || (h < LAMP_OFF_HOUR);
  digitalWrite(LAMP_PIN, on ? HIGH : LOW);

  Serial.print(now.timestamp());
  Serial.println(on ? "  lamp ON" : "  lamp off");
  delay(1000);
}
