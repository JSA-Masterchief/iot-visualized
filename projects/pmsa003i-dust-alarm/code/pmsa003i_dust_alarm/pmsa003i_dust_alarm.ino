// Dust alarm: a PMSA003I reports PM2.5 each second; the buzzer and LED sound above PM25_LIMIT.
// Wiring: PMSA003I VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (RST and SET empty)
//         buzzer VCC -> 5V, GND -> GND_1, SIG -> D6
//         LED anode -> D8 through 220 Ohm, cathode -> GND_2
// Libraries: "Adafruit PM25 AQI Sensor"

#include <Wire.h>
#include <Adafruit_PM25AQI.h>

Adafruit_PM25AQI aqi;
PM25_AQI_Data data;
const int BUZZER_PIN = 6;
const int LED_PIN = 8;
const int PM25_LIMIT = 35;              // micrograms per cubic metre; a starting value

void setup() {
  Serial.begin(9600);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  if (!aqi.begin_I2C()) {
    Serial.println("PMSA003I not found: check wiring");
    while (true) {}
  }
  Serial.println("warming up...");
}

void loop() {
  if (!aqi.read(&data)) {               // the sensor sends a new frame about once a second
    delay(1000);
    return;
  }
  int pm25 = data.pm25_standard;
  bool alarm = pm25 > PM25_LIMIT;
  digitalWrite(BUZZER_PIN, alarm ? HIGH : LOW);
  digitalWrite(LED_PIN, alarm ? HIGH : LOW);

  Serial.print("PM2.5 ");
  Serial.print(pm25);
  Serial.println(alarm ? " ug/m3  ALARM" : " ug/m3");
  delay(1000);
}
